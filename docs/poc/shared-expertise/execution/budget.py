"""Run native Hermes with a network-bound OpenRouter spend cap for this experiment."""

import argparse
import fcntl
import json
import os
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

MODELS = {
    "deepseek/deepseek-v4.1-flash-1017": ("deepinfra/fp8", 98, 294),
    "google/gemini-3.8-flash": ("google-vertex/global", 750, 3750),
}
# Billing units are billionths of a dollar. Reserve the entire provider context
# and a separate completion allowance, including a second allowance for metered reasoning.
CONTEXT_LIMIT = 1_048_576
OUTPUT_LIMIT = 4096
HARD_CAP = 5_000_000_000


@contextmanager
def ledger(path: Path) -> Iterator[list[dict[str, object]]]:
    with path.with_suffix(".lock").open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        entries = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        yield entries
        temporary = path.with_suffix(".tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(entries, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)


def admit(path: Path, model: str, run: str, target: int) -> str:
    route, prompt_price, result_price = MODELS[model]
    upper = CONTEXT_LIMIT * prompt_price + 2 * OUTPUT_LIMIT * result_price
    identifier = uuid4().hex
    with ledger(path) as entries:
        spent = sum(int(str(row["booked"])) for row in entries)
        if spent + upper > min(target, HARD_CAP):
            raise RuntimeError("Experiment budget exhausted before model request")
        entries.append(
            {
                "id": identifier,
                "model": model,
                "route": route,
                "booked": upper,
                "run": run,
            }
        )
    return identifier


def meter(path: Path, identifier: str, content: str, elapsed: float) -> None:
    def chunks() -> Iterator[dict[str, object]]:
        if content.startswith("{"):
            yield json.loads(content)
        else:
            for line in content.splitlines():
                if line.startswith("data: {"):
                    yield json.loads(line.removeprefix("data: "))

    usage = None
    remote_id = None
    for chunk in chunks():
        if isinstance(chunk.get("id"), str):
            remote_id = chunk["id"]
        if (
            isinstance(chunk.get("usage"), dict)
            and chunk["usage"].get("cost") is not None
        ):
            usage = chunk["usage"]
    with ledger(path) as entries:
        event = next(row for row in entries if row["id"] == identifier)
        event.update({"generation_id": remote_id, "seconds": round(elapsed, 2)})
        if usage is not None:
            from decimal import ROUND_CEILING, Decimal

            billed = int(
                (Decimal(str(usage["cost"])) * 1_000_000_000).to_integral_value(
                    rounding=ROUND_CEILING
                )
            )
            if billed < 0 or billed > int(str(event["booked"])):
                raise RuntimeError("Provider usage exceeds the request reservation")
            event.update({"booked": billed, "usage": usage})


def run_hermes(runtime: Path, path: Path, run: str, target: int) -> int:
    os.environ["HERMES_SINGLE_QUERY_SESSION"] = "1"
    sys.path.insert(0, str(runtime))
    import hermes_bootstrap  # noqa: F401
    import httpx

    original = httpx.Client.send

    def send(
        client: httpx.Client, request: httpx.Request, **kwargs: object
    ) -> httpx.Response:
        if request.method != "POST":
            return original(client, request, **kwargs)
        if (
            request.url.host != "openrouter.ai"
            or request.url.path != "/api/v1/chat/completions"
        ):
            raise RuntimeError(
                f"Experiment POST to {request.url.host} is outside the authorized provider"
            )
        body = json.loads(request.read())
        model = body.get("model")
        if model not in MODELS or any(
            tool.get("type") != "function" for tool in body.get("tools", [])
        ):
            raise RuntimeError(
                "Experiment request uses an unapproved model or a provider tool"
            )
        route, prompt_price, result_price = MODELS[model]
        if body.get("plugins") or body.get("modalities", ["text"]) != ["text"]:
            raise RuntimeError("Experiment request includes optional billable features")
        body["max_tokens"] = min(body.get("max_tokens") or OUTPUT_LIMIT, OUTPUT_LIMIT)
        body["usage"] = {"include": True}
        body["provider"] = {
            "only": [route],
            "allow_fallbacks": False,
            "require_parameters": True,
            "zdr": True,
            "data_collection": "deny",
            "max_price": {
                "prompt": prompt_price / 1000,
                "completion": result_price / 1000,
                "request": 0,
            },
        }
        headers = dict(request.headers)
        headers.pop("content-length", None)
        replacement = httpx.Request(
            request.method,
            request.url,
            json=body,
            headers=headers,
            extensions=request.extensions,
        )
        identifier = admit(path, model, run, target)
        start = time.monotonic()
        kwargs["follow_redirects"] = False
        response = original(client, replacement, **kwargs)
        if response.is_success:
            response.read()
            meter(path, identifier, response.text, time.monotonic() - start)
        else:
            meter(path, identifier, "", time.monotonic() - start)
        return response

    async_original = httpx.AsyncClient.send

    async def send_async(
        client: httpx.AsyncClient, request: httpx.Request, **kwargs: object
    ) -> httpx.Response:
        if request.method == "POST":
            raise RuntimeError(
                "Asynchronous POST is outside the experiment budget instrumentation"
            )
        return await async_original(client, request, **kwargs)

    httpx.Client.send = send
    httpx.AsyncClient.send = send_async
    from run_agent import AIAgent

    home = Path(os.environ["HERMES_HOME"])
    config = json.loads((home / "config.yaml").read_text(encoding="utf-8"))
    tools = config["platform_toolsets"]["cli"]
    if "mcp-evidence" in tools:
        from tools.mcp.discovery import discover_mcp_tools

        discover_mcp_tools(allowed_mcp_names=["evidence"])
    log = (home / "tools.jsonl").open("a", encoding="utf-8")

    def save_tool(
        call_id: str, name: str, arguments: dict[str, object], output: str
    ) -> None:
        log.write(
            json.dumps(
                {"id": call_id, "tool": name, "arguments": arguments, "output": output}
            )
            + "\n"
        )
        log.flush()

    agent = AIAgent(
        model=config["model"]["default"],
        provider="openrouter",
        enabled_toolsets=tools,
        quiet_mode=True,
        platform="oneshot",
        skip_memory=True,
        skip_background_review=True,
        cwd=str(home),
        max_iterations=config["agent"]["max_turns"],
        max_tokens=OUTPUT_LIMIT,
        run_budget_seconds=config["agent"]["run_budget_seconds"],
        reasoning_config={
            "enabled": config["agent"]["reasoning_effort"] != "none",
            "effort": config["agent"]["reasoning_effort"],
        },
        tool_complete_callback=save_tool,
    )
    try:
        began = time.monotonic()
        result = agent.run_conversation(user_message=sys.stdin.read())
        (home / "result.json").write_text(
            json.dumps(
                {
                    key: result.get(key)
                    for key in (
                        "final_response",
                        "completed",
                        "partial",
                        "turn_exit_reason",
                        "session_id",
                    )
                }
                | {"seconds": round(time.monotonic() - began, 2)}
            ),
            encoding="utf-8",
        )
        return 0 if result.get("completed") else 1
    finally:
        agent.close()
        log.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--run", required=True)
    parser.add_argument("--target-usd", type=int, default=3, choices=range(1, 6))
    args = parser.parse_args()
    if not os.environ.get("HERMES_HOME"):
        parser.error("Set an isolated HERMES_HOME")
    if Path(os.environ["HERMES_HOME"]).resolve().parent != args.ledger.resolve().parent:
        parser.error("Use a profile directly inside the experiment directory")
    return run_hermes(
        args.runtime, args.ledger, args.run, args.target_usd * 1_000_000_000
    )


if __name__ == "__main__":
    sys.exit(main())
