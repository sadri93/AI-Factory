import json
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
BUDGET = runpy.run_path(
    str(ROOT / "docs/poc/shared-expertise/execution/budget.py"),
    run_name="budget",
)
GEMINI = "google/gemini-3.8-flash"


def test_unsettled_request_remains_reserved(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.json"
    target = 850_000_000
    identifier = BUDGET["admit"](ledger, GEMINI, "one", target)
    BUDGET["meter"](ledger, identifier, "", 3.0)
    with pytest.raises(RuntimeError, match="budget exhausted"):
        BUDGET["admit"](ledger, GEMINI, "two", target)


def test_confirmed_usage_releases_unused_reservation(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.json"
    target = 850_000_000
    identifier = BUDGET["admit"](ledger, GEMINI, "one", target)
    response = json.dumps({"id": "test-generation", "usage": {"cost": 0.001}})
    BUDGET["meter"](ledger, identifier, response, 3.0)
    BUDGET["admit"](ledger, GEMINI, "two", target)
    entries = json.loads(ledger.read_text())
    assert entries[0]["booked"] == 1_000_000
    assert sum(entry["booked"] for entry in entries) <= target
