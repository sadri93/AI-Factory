import json
import subprocess
import sys
from pathlib import Path

import pytest

EXPERTISE = Path(__file__).resolve().parents[1]
OBSERVATION = {
    "id": "A-1",
    "scope_id": "A",
    "locator": "record:1",
    "final_url": None,
    "observed_on": "2026-12-10",
    "state": "observed",
    "excerpt": "Mission React. Le client final est confidentiel.",
    "reason": "Closed source inspected",
}
SCOPE = {"id": "A", "status": "complete", "reason": "One record examined"}
CLAIM = {"id": "D1", "statement": "A React mission is listed", "evidence_ids": ["A-1"]}


def check(
    directory: Path,
    *,
    report_observation: dict[str, str | None] | None = OBSERVATION,
    status: str = "verified",
    verdict: str = "supported",
    reviewed_statement: str = CLAIM["statement"],
    expected_scope: str = "A",
    source: str = "Mission React. Le client final est confidentiel.",
) -> subprocess.CompletedProcess[str]:
    documents = {
        "report": {
            "scopes": [SCOPE],
            "observations": [report_observation] if report_observation else [],
            "decisions": [{**CLAIM, "status": status}],
        },
        "packet": {"scope": SCOPE, "observations": [OBSERVATION]},
        "review": {
            "checks": [
                {
                    **CLAIM,
                    "statement": reviewed_statement,
                    "verdict": verdict,
                    "reason": "Source checked",
                }
            ],
            "gaps": [],
        },
        "sources": {"record:1": source},
    }
    for name, value in documents.items():
        (directory / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
    return subprocess.run(
        [
            sys.executable,
            str(EXPERTISE / "evidence.py"),
            "check",
            str(directory / "report.json"),
            "--scope",
            expected_scope,
            "--packet",
            str(directory / "packet.json"),
            "--review",
            str(directory / "review.json"),
            "--sources",
            str(directory / "sources.json"),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )


def test_reviewed_evidence_survives_the_handoff(tmp_path: Path) -> None:
    result = check(tmp_path)
    assert result.returncode == 0, result.stderr
    assert "Independent review binding checked." in result.stdout


@pytest.mark.parametrize(
    "observation", [None, {**OBSERVATION, "excerpt": "Client final confirmé."}]
)
def test_detects_omitted_and_altered_evidence(
    tmp_path: Path, observation: dict[str, str | None] | None
) -> None:
    result = check(
        tmp_path,
        report_observation=observation,
        source="Mission React. Le client final est confidentiel. Révision: Client final confirmé.",
    )
    assert result.returncode == 1
    assert "A-1: observation lost or changed" in result.stderr


def test_rejects_missing_scope(tmp_path: Path) -> None:
    result = check(tmp_path, expected_scope="B")
    assert result.returncode == 1
    assert "Scope mismatch: missing ['B']" in result.stderr


def test_rejects_excerpt_invented_before_handoff(tmp_path: Path) -> None:
    result = check(tmp_path, source="Le client final est confidentiel.")
    assert result.returncode == 1
    assert "A-1: excerpt missing from the original source bundle" in result.stderr


@pytest.mark.parametrize(
    ("verdict", "statement"),
    [
        ("unsupported", "A React mission is listed"),
        ("supported", "A different assertion"),
    ],
)
def test_verified_statement_requires_exact_supported_review(
    tmp_path: Path, verdict: str, statement: str
) -> None:
    result = check(tmp_path, verdict=verdict, reviewed_statement=statement)
    assert result.returncode == 1
    assert "D1: exact verified claim lacks" in result.stderr


def test_unavailable_review_can_remain_pending(tmp_path: Path) -> None:
    result = check(tmp_path, status="pending", verdict="unavailable")
    assert result.returncode == 0, result.stderr


def test_generated_skill_contracts_match_validator(tmp_path: Path) -> None:
    script = tmp_path / "evidence.py"
    script.write_bytes((EXPERTISE / "evidence.py").read_bytes())
    relative = Path("skills/ai-factory-supervision/references")
    (tmp_path / relative).mkdir(parents=True)
    subprocess.run(
        [sys.executable, str(script), "export-schemas"], check=True, timeout=10
    )
    for name in ("packet.schema.json", "review.schema.json", "report.schema.json"):
        assert (EXPERTISE / relative / name).read_bytes() == (
            tmp_path / relative / name
        ).read_bytes()
