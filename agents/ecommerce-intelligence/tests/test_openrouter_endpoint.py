"""Model allowlist, concurrent spend admission and conservative receipt handling."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from pydantic import ValidationError

SPEC = spec_from_file_location(
    "openrouter_endpoint", Path(__file__).parents[1] / "openrouter_endpoint.py"
)
assert SPEC is not None and SPEC.loader is not None
guard = module_from_spec(SPEC)
SPEC.loader.exec_module(guard)
MODEL = "deepseek/deepseek-v4.1-flash-1017"


def test_clamp_and_pin_supported_chat() -> None:
    chat = guard.ChatRequest(
        model=MODEL, messages=[{"role": "user", "content": "check"}], max_tokens=12000
    )
    body, hold, route = chat.upstream()
    assert body["max_tokens"] == guard.OUTPUT_LIMIT
    assert body["provider"]["only"] == [route]
    assert body["provider"]["allow_fallbacks"] is False
    assert body["provider"]["max_price"]["request"] == 0
    assert hold >= guard.CONTEXT_LIMIT * 98


def test_reject_paid_plugins_and_non_text() -> None:
    args = {"model": MODEL, "messages": [{"role": "user", "content": "check"}]}
    with pytest.raises(ValidationError, match="plugins"):
        guard.ChatRequest.model_validate({**args, "plugins": [{"id": "web"}]})
    with pytest.raises(ValueError, match="Only text"):
        guard.ChatRequest(
            model=MODEL,
            messages=[
                {"role": "user", "content": [{"type": "image_url", "image_url": {}}]}
            ],
        ).upstream()


def test_admission_reserves_before_parallel_requests(tmp_path: Path) -> None:
    path = tmp_path / "ledger.json"
    path.write_text('[{"booked": 100}]')

    def attempt(n: int) -> bool:
        try:
            guard.reserve(path, n, 240, MODEL, "deepinfra/fp8")
        except web.HTTPPaymentRequired:
            return False
        return True

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(attempt, [70] * 8)) == 2
    assert sum(row["booked"] for row in json.loads(path.read_text())) == 240


def test_hold_survives_absent_or_duplicate_receipt(tmp_path: Path) -> None:
    path = tmp_path / "ledger.json"
    path.write_text('[{"booked": 100}]')
    one = guard.reserve(path, 100, 400, MODEL, "deepinfra/fp8")
    two = guard.reserve(path, 100, 400, MODEL, "deepinfra/fp8")
    receipt = b'data: {"id":"generation","usage":{"cost":0.000000001}}\n\n'
    guard.settle(path, one, b"")
    assert [row["booked"] for row in json.loads(path.read_text())] == [100, 100, 100]
    guard.settle(path, one, receipt)
    guard.settle(path, two, receipt)
    assert [row["booked"] for row in json.loads(path.read_text())] == [100, 1, 100]


def test_settle_accepts_keepalive_padded_json_receipt(tmp_path: Path) -> None:
    path = tmp_path / "ledger.json"
    path.write_text('[{"booked": 0}]')
    one = guard.reserve(path, 100, 400, MODEL, "deepinfra/fp8")
    body = b'\n         \n{"id":"generation","usage":{"cost":0.000000001}}'
    guard.settle(path, one, body)
    assert [row["booked"] for row in json.loads(path.read_text())] == [0, 1]


def test_missing_ledger_does_not_reset_budget(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        guard.reserve(tmp_path / "absent.json", 10, 100, MODEL, "deepinfra/fp8")


def test_pilot_stops_new_admission_at_eight_dollars(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.json"
    initial = json.dumps([{"booked": 8 * guard.NANODOLLARS}])
    ledger.write_text(initial)
    with pytest.raises(web.HTTPPaymentRequired):
        guard.reserve(ledger, 1, 10 * guard.NANODOLLARS, MODEL, "deepinfra/fp8")
    assert ledger.read_text() == initial


@pytest.mark.asyncio
@pytest.mark.parametrize("expired", [False, True])
async def test_reject_exhausted_or_expired_admission_over_http(
    tmp_path: Path, expired: bool
) -> None:
    ledger = tmp_path / "ledger.json"
    initial = '[{"booked": 100}]'
    ledger.write_text(initial)
    ends_at = datetime.now(UTC) - timedelta(seconds=1) if expired else None
    app = guard.application(ledger, 100, "local", "unused", ends_at)
    async with TestClient(TestServer(app)) as client:
        response = await client.post(
            "/v1/chat/completions",
            headers={"Authorization": "Bearer local"},
            json={"model": MODEL, "messages": [{"role": "user", "content": "check"}]},
        )
        assert response.status == 402
    assert ledger.read_text() == initial
