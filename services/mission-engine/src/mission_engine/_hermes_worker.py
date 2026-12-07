"""Run inside Hermes' Python environment and publish bounded JSON events."""

import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from threading import Lock

JOURNAL_LIMIT = 1024 * 1024


class ToolJournal:
    def __init__(self, redact: Callable[[str], str]) -> None:
        self.redact = redact
        self.size = 0
        self.full = False
        self.lock = Lock()

    def record(
        self, _call_id: str, name: str, arguments: dict[str, object], output: str
    ) -> None:
        if name not in ("web_search", "web_extract"):
            return
        record = (
            self.redact(
                json.dumps(
                    {
                        "name": name,
                        "arguments": arguments,
                        "output": self.redact(output),
                    },
                    ensure_ascii=False,
                )
            ).encode("utf-8", errors="replace")
            + b"\n"
        )
        with self.lock:
            if self.size + len(record) > JOURNAL_LIMIT:
                self.full = True
                return
            with Path("tools.jsonl").open("ab") as journal:
                journal.write(record)
            self.size += len(record)


def execute(request: dict[str, object], journal: ToolJournal) -> dict[str, object]:
    # Hermes resolves configuration and credentials at import time.
    queries = request.get("queries")
    if queries and isinstance(queries, list):
        from tools.calls import handle_function_call  # type: ignore[import-not-found]

        for index, query in enumerate(queries):
            args = {"query": query, "limit": 12}
            output = handle_function_call(
                "web_search", args, enabled_toolsets=["search"]
            )
            journal.record(str(index), "web_search", args, output)
        return {"completed": True, "journal_full": journal.full}

    from run_agent import AIAgent  # type: ignore[import-not-found]

    agent = AIAgent(
        model=request["model"],
        provider="openrouter",
        providers_allowed=request["providers_allowed"],
        provider_require_parameters=True,
        enabled_toolsets=["search" if request.get("search_only") else "web"],
        quiet_mode=True,
        skip_context_files=True,
        skip_memory=True,
        skip_background_review=True,
        max_iterations=request["max_turns"],
        max_tokens=request["max_output_tokens"],
        run_budget_seconds=request["timeout_seconds"],
        reasoning_config={"enabled": True, "effort": "low"},
        tool_complete_callback=journal.record,
    )
    try:
        result = agent.run_conversation(user_message=request["prompt"])
        completed = result.get("completed") is True and not any(
            result.get(flag) for flag in ("failed", "partial", "interrupted")
        )
        report = result.get("final_response") if completed else None
        return {
            "completed": completed,
            "error": (
                None
                if completed
                else str(
                    result.get("error")
                    or result.get("turn_exit_reason")
                    or "Hermes did not complete the conversation."
                )[:2000]
            ),
            "report": report[:100_000] if isinstance(report, str) else None,
            "journal_full": journal.full,
            "usage": {
                "model": result.get("served_model")
                or result.get("model")
                or request["model"],
                "llm_calls": result.get("api_calls"),
                "input_tokens": result.get("input_tokens"),
                "output_tokens": result.get("output_tokens"),
                "reasoning_tokens": result.get("reasoning_tokens"),
                "estimated_cost_usd": (
                    result.get("estimated_cost_usd")
                    if result.get("cost_status") not in (None, "unknown")
                    else None
                ),
            },
        }
    finally:
        agent.close()


def main() -> None:
    os.environ["HERMES_HOME"] = str(Path.cwd())
    sys.path.insert(0, sys.argv[1])
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from mission_engine.redaction import redact_text

    try:
        summary = execute(
            json.loads(Path("request.json").read_bytes()), ToolJournal(redact_text)
        )
    except Exception as error:
        summary = {
            "completed": False,
            "error": f"{type(error).__name__}: {error}"[:2000],
        }
    outcome = Path("outcome.tmp")
    for field in ("report", "error"):
        if isinstance(value := summary.get(field), str):
            summary[field] = redact_text(value)
    outcome.write_bytes(
        redact_text(json.dumps(summary, ensure_ascii=False)).encode(
            "utf-8", errors="replace"
        )
    )
    outcome.replace("outcome.json")


if __name__ == "__main__":
    main()
