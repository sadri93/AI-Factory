"""Bound the paid inference shared by this profile's Hermes clients."""

import argparse
import asyncio
import fcntl
import hmac
import json
import os
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from datetime import UTC, datetime
from decimal import ROUND_CEILING, Decimal
from pathlib import Path
from uuid import uuid4

import aiohttp
from aiohttp import web
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
MODELS = {
    "deepseek/deepseek-v4.1-flash-1017": ("deepinfra/fp8", 98, 294),
    "google/gemini-3.8-flash": ("google-vertex/global", 750, 3750),
}
NANODOLLARS = 1_000_000_000
PILOT_CAP = 10 * NANODOLLARS
PILOT_ADMISSION_LIMIT = 8 * NANODOLLARS
CONTEXT_LIMIT = 1_048_576
OUTPUT_LIMIT = 4096
MAX_REPLY_BYTES = 2_000_000


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str
    messages: list[dict[str, JsonValue]]
    tools: list[dict[str, JsonValue]] | None = None
    tool_choice: str | dict[str, JsonValue] | None = None
    parallel_tool_calls: bool | None = None
    max_tokens: int | None = Field(default=None, gt=0)
    max_completion_tokens: int | None = Field(default=None, gt=0)
    temperature: float | None = None
    top_p: float | None = None
    frequency_penalty: float | None = None
    presence_penalty: float | None = None
    stream: bool = False
    stream_options: dict[str, JsonValue] | None = None
    response_format: dict[str, JsonValue] | None = None
    reasoning: dict[str, JsonValue] | None = None
    reasoning_effort: str | None = None
    stop: str | list[str] | None = None
    seed: int | None = None
    user: str | None = None

    def upstream(self) -> tuple[dict[str, JsonValue], int, str]:
        route, input_price, output_price = MODELS[self.model]
        data = self.model_dump(
            exclude_none=True,
            exclude={"user", "reasoning", "reasoning_effort", "max_completion_tokens"},
        )
        for message in self.messages:
            content = message.get("content")
            if content is None or isinstance(content, str):
                continue
            if not isinstance(content, list) or not all(
                isinstance(part, dict)
                and part.get("type") == "text"
                and set(part) <= {"type", "text"}
                and isinstance(part.get("text"), str)
                for part in content
            ):
                raise ValueError("Only text message content is supported")
        if self.tools and any(tool.get("type") != "function" for tool in self.tools):
            raise ValueError("Only local function tools are supported")
        limit = min(
            self.max_tokens or OUTPUT_LIMIT,
            self.max_completion_tokens or OUTPUT_LIMIT,
            OUTPUT_LIMIT,
        )
        data["max_tokens"] = limit
        data["usage"] = {"include": True}
        data["reasoning"] = (
            {"enabled": False} if self.reasoning_effort == "none" else {"effort": "low"}
        )
        if self.stream:
            data["stream_options"] = {"include_usage": True}
        data["provider"] = {
            "only": [route],
            "allow_fallbacks": False,
            "require_parameters": True,
            "zdr": True,
            "data_collection": "deny",
            "max_price": {
                "prompt": input_price / 1000,
                "completion": output_price / 1000,
                "request": 0,
            },
        }
        # Reserve a full provider input window and separate completion and reasoning allowances.
        return data, CONTEXT_LIMIT * input_price + 2 * limit * output_price, route


@contextmanager
def locked_ledger(path: Path) -> Iterator[list[dict[str, JsonValue]]]:
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        entries = json.loads(path.read_text())
        if (
            not isinstance(entries, list)
            or not entries
            or any(
                not isinstance(row, dict)
                or type(row.get("booked")) is not int
                or row["booked"] < 0
                for row in entries
            )
        ):
            raise ValueError("Invalid budget ledger")
        yield entries
        temp = path.with_suffix(".tmp")
        with temp.open("w") as out:
            json.dump(entries, out, indent=2)
            out.flush()
            os.fsync(out.fileno())
        temp.replace(path)
        directory = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def reserve(path: Path, amount: int, cap: int, model: str, route: str) -> str:
    identifier = uuid4().hex
    with locked_ledger(path) as entries:
        spent = sum(int(str(row["booked"])) for row in entries)
        admission_limit = PILOT_ADMISSION_LIMIT if cap == PILOT_CAP else cap
        if spent >= admission_limit or spent + amount > cap:
            raise web.HTTPPaymentRequired(
                text="AI Factory budget exhausted before inference"
            )
        entries.append(
            {"id": identifier, "model": model, "route": route, "booked": amount}
        )
    return identifier


def settle(path: Path, identifier: str, body: bytes) -> None:
    receipts: list[dict[str, JsonValue]] = []
    # OpenRouter pads slow non-streamed replies with leading whitespace.
    lines = (
        [body.lstrip()]
        if body.lstrip().startswith(b"{")
        else [line[6:] for line in body.splitlines() if line.startswith(b"data: {")]
    )
    for line in lines:
        with suppress(ValueError):
            event = json.loads(line, parse_float=Decimal)
            if isinstance(event, dict) and isinstance(event.get("usage"), dict):
                if event["usage"].get("cost") is not None:
                    receipts.append(event)
    if not receipts:
        return
    receipt = receipts[-1]
    usage = receipt["usage"]
    assert isinstance(usage, dict)
    cost = Decimal(str(usage["cost"]))
    if not cost.is_finite() or cost < 0:
        return
    billed = int((cost * NANODOLLARS).to_integral_value(rounding=ROUND_CEILING))
    with locked_ledger(path) as entries:
        entry = next(row for row in entries if row.get("id") == identifier)
        generation = receipt.get("id")
        if (
            not isinstance(generation, str)
            or not generation
            or any(row.get("generation_id") == generation for row in entries)
        ):
            return
        entry.update(booked=billed, billed=billed, generation_id=generation)
        entry["usage"] = {"cost": str(cost)}


def application(
    ledger: Path,
    cap: int,
    local_key: str,
    upstream_key: str,
    ends_at: datetime | None = None,
) -> web.Application:
    def authenticate(req: web.Request) -> None:
        if not hmac.compare_digest(
            req.headers.get("Authorization", ""), f"Bearer {local_key}"
        ):
            raise web.HTTPUnauthorized()

    async def models(req: web.Request) -> web.Response:
        authenticate(req)
        return web.json_response(
            {
                "object": "list",
                "data": [
                    {"id": model, "object": "model", "owned_by": "openrouter"}
                    for model in MODELS
                ],
            }
        )

    async def complete(req: web.Request) -> web.StreamResponse:
        authenticate(req)
        if ends_at is not None and datetime.now(UTC) >= ends_at:
            raise web.HTTPPaymentRequired(text="The approved pilot window has ended")
        try:
            chat = ChatRequest.model_validate_json(await req.read())
            data, upper, route = chat.upstream()
        except ValidationError as exc:
            fields = ", ".join(
                str(item["loc"][0]) for item in exc.errors() if item["loc"]
            )
            raise web.HTTPBadRequest(
                text=f"Unsupported chat request fields: {fields[:256]}"
            ) from exc
        except (ValueError, KeyError) as exc:
            raise web.HTTPBadRequest(text="Unsupported chat request") from exc
        identifier = await asyncio.to_thread(
            reserve, ledger, upper, cap, chat.model, route
        )
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=160)
            ) as client:
                async with client.post(
                    OPENROUTER,
                    json=data,
                    headers={
                        "Authorization": f"Bearer {upstream_key}",
                    },
                    allow_redirects=False,
                ) as response:
                    if response.status >= 300:
                        # Keep the reservation whenever there is no provider receipt.
                        return web.json_response(
                            {"error": {"message": "OpenRouter request failed"}},
                            status=response.status if response.status >= 400 else 502,
                        )
                    archive = bytearray()
                    if not chat.stream:
                        async for part in response.content.iter_any():
                            archive.extend(part)
                            if len(archive) > MAX_REPLY_BYTES:
                                raise web.HTTPBadGateway(
                                    text="Provider response too large"
                                )
                        await asyncio.to_thread(
                            settle, ledger, identifier, bytes(archive)
                        )
                        return web.Response(
                            body=archive, content_type="application/json"
                        )
                    downstream = web.StreamResponse(
                        headers={"Content-Type": "text/event-stream"}
                    )
                    connected = True
                    try:
                        await downstream.prepare(req)
                    except ConnectionError:
                        connected = False
                    async for part in response.content.iter_any():
                        archive.extend(part)
                        if len(archive) > MAX_REPLY_BYTES:
                            break
                        if connected:
                            try:
                                await downstream.write(part)
                            except ConnectionError:
                                connected = False
                    await asyncio.to_thread(settle, ledger, identifier, bytes(archive))
                    if connected:
                        with suppress(ConnectionError):
                            await downstream.write_eof()
                    return downstream
        except (aiohttp.ClientError, TimeoutError) as exc:
            raise web.HTTPBadGateway(text="OpenRouter unavailable") from exc

    app = web.Application(client_max_size=512_000)
    app.add_routes(
        [web.get("/v1/models", models), web.post("/v1/chat/completions", complete)]
    )
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--cap", required=True, type=int, choices=(5, 10))
    parser.add_argument("--ends-at", type=datetime.fromisoformat)
    parser.add_argument("--port", type=int, default=19124)
    args = parser.parse_args()
    if not args.ledger.is_file():
        parser.error(
            "Initialize the qualification or approved pilot ledger before serving"
        )
    if args.cap == 10 and args.ends_at is None:
        parser.error("The approved pilot needs an explicit end time")
    if args.ends_at is not None and args.ends_at.tzinfo is None:
        parser.error("The end time needs an explicit timezone")
    web.run_app(
        application(
            args.ledger,
            args.cap * NANODOLLARS,
            os.environ["AI_FACTORY_INFERENCE_TOKEN"],
            os.environ["OPENROUTER_API_KEY"],
            args.ends_at,
        ),
        host="127.0.0.1",
        port=args.port,
        access_log=None,
        handler_cancellation=False,
    )


if __name__ == "__main__":
    main()
