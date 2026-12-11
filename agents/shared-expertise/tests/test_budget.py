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
JOBICY = "https://jobicy.com/api/v2/remote-jobs?geo=france&tag=react&count=3"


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


@pytest.mark.parametrize(
    "url",
    [
        JOBICY.replace("count=3", "count=30"),
        JOBICY.replace("jobicy.com", "example.org"),
    ],
)
def test_public_job_extraction_is_limited_to_the_planned_sources(url: str) -> None:
    with pytest.raises(ValueError, match="authorized API"):
        BUDGET["public_job_source"]({"url": url, "formats": ["markdown"]})


def test_public_job_extract_projects_only_explicit_public_fields() -> None:
    _, fields = BUDGET["public_job_source"]({"url": JOBICY, "formats": ["markdown"]})
    page = {
        "data": {
            "metadata": {"sourceURL": JOBICY},
            "markdown": json.dumps(
                {
                    "jobs": [
                        {
                            "jobTitle": "React Engineer",
                            "description": "Unneeded text",
                            "jobGeo": {"contact": "Nested contact"},
                            "jobType": ["Full-Time"],
                        }
                    ]
                }
            ),
        }
    }
    result = BUDGET["project_public_jobs"](page, JOBICY, fields)
    assert json.loads(result) == {
        "jobs": [{"jobTitle": "React Engineer", "jobType": ["Full-Time"]}]
    }
    with pytest.raises(ValueError, match="different source URL"):
        BUDGET["project_public_jobs"](page, JOBICY.replace("france", "canada"), fields)
