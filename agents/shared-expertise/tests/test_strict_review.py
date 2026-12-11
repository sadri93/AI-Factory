import json
import runpy
from pathlib import Path

import pytest

MODULE = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "evidence.py"), run_name="evidence"
)
OBSERVATION = {
    "id": "A-1",
    "scope_id": "A",
    "locator": "record:1",
    "final_url": None,
    "observed_on": "2026-12-10",
    "state": "observed",
    "excerpt": "Edition française",
    "reason": "Original supplied",
}
SCOPE = {"id": "A", "status": "complete", "reason": "All records read"}
CLAIM = {"id": "D1", "statement": "French edition", "evidence_ids": ["A-1"]}


def validate(
    *,
    packets: list[dict] | None = None,
    report_observations: list[dict] | None = None,
    statement: str = "French edition",
    verdict: str = "supported",
    expected_locator: str = "record:1",
) -> None:
    report = {
        "scopes": [SCOPE],
        "observations": report_observations
        if report_observations is not None
        else [OBSERVATION],
        "decisions": [{**CLAIM, "statement": statement, "status": "verified"}],
    }
    packet_data = (
        packets
        if packets is not None
        else [{"scope": SCOPE, "observations": [OBSERVATION]}]
    )
    plan = {"packets": [{"id": "A", "locators": [expected_locator]}]}
    review = {
        "checks": [{**CLAIM, "verdict": verdict, "reason": "Original checked"}],
        "gaps": [],
    }

    def parse(model: str, value: dict) -> object:
        return MODULE[model].model_validate_json(json.dumps(value))

    MODULE["reconcile_strict"](
        parse("Report", report),
        parse("ReviewPlan", plan),
        [parse("Packet", packet) for packet in packet_data],
        parse("Review", review),
        {"record:1": "Edition française", "record:2": "Edition française"},
    )


def test_valid_review_package() -> None:
    validate()


@pytest.mark.parametrize(
    ("kwargs", "pattern"),
    [
        ({"packets": []}, "Packet scopes mismatch"),
        (
            {
                "report_observations": [
                    OBSERVATION,
                    {**OBSERVATION, "id": "A-2", "locator": "record:2"},
                ]
            },
            "Observations without worker packets",
        ),
        ({"report_observations": []}, "observation lost or changed"),
        ({"statement": "Bilingual edition"}, "decision changed after review"),
        ({"verdict": "unavailable"}, "lacks an independent supported verdict"),
        ({"expected_locator": "record:2"}, "expected source locators"),
        (
            {
                "packets": [
                    {
                        "scope": {**SCOPE, "status": "partial"},
                        "observations": [OBSERVATION],
                    }
                ]
            },
            "incomplete worker scope was promoted",
        ),
    ],
)
def test_strict_verification_rejects_incomplete_handoffs(
    kwargs: dict, pattern: str
) -> None:
    with pytest.raises(ValueError, match=pattern):
        validate(**kwargs)
