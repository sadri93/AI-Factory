import json
import subprocess
from pathlib import Path

import pytest
from mission_engine.contracts import MissionResult, MissionStatus

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FAKE_SDK = """
import json
import os
import re
import time
from pathlib import Path


class AIAgent:
    def __init__(self, **options: object) -> None:
        assert options["enabled_toolsets"] == ["web"]
        assert options["skip_memory"] and options["skip_context_files"]
        assert options["max_iterations"] == 6 and options["max_tokens"] == 2048
        assert Path(os.environ["HERMES_HOME"]) == Path.cwd()
        self.emit = options["tool_complete_callback"]

    def run_conversation(self, *, user_message: str) -> dict[str, object]:
        assert "Tunisie" in user_message
        references = json.loads(re.search(r"^Reference URLs: (.+)$", user_message, re.MULTILINE)[1])
        first = "https://tunis.example/solutions"
        second = "https://sfax.example/erp"
        assert first not in user_message and second not in user_message
        self.emit("search", "web_search", {"query": "intégrateurs ERP Tunisie"}, json.dumps({
            "success": True,
            "data": {"web": [{"url": first, "title": "Tunis"}, {"url": second, "title": "Sfax"}]},
        }))
        pages = [
            {"url": first + "#erp", "title": "Solutions", "content": "Intégration ERP à Tunis."},
            {"url": second, "title": "ERP", "content": "Solutions ERP à Sfax."},
        ]
        if references:
            pages.append({
                "url": references[0],
                "error": "Source unavailable: " + os.environ["OPENROUTER_API_KEY"],
            })
        self.emit("extract", "web_extract", {"urls": [first, second, *references]},
                  json.dumps({"results": pages}))
        if "simulate a timeout" in user_message:
            time.sleep(20)
        if "simulate a runtime error" in user_message:
            raise RuntimeError(os.environ["OPENROUTER_API_KEY"])
        return {
            "completed": True,
            "final_response": f"Deux intégrateurs ERP en Tunisie. [Tunis]({first}#erp) [Sfax]({second})",
            "api_calls": 3,
            "input_tokens": 1800,
            "output_tokens": 600,
            "reasoning_tokens": 50,
            "estimated_cost_usd": 0.0,
            "cost_status": "estimated",
        }

    def close(self) -> None:
        pass
"""


@pytest.fixture
def hermes_checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-credential")
    checkout = tmp_path / "hermes"
    launcher = checkout / "scripts/run-in-hermes-env"
    launcher.parent.mkdir(parents=True)
    launcher.write_text('#!/bin/sh\ncat >/dev/null\nexec "$@"\n', encoding="utf-8")
    launcher.chmod(0o700)
    (checkout / "run_agent.py").write_text(FAKE_SDK, encoding="utf-8")
    return checkout


@pytest.mark.parametrize(
    ("example", "suffix", "exit_code", "status"),
    [
        ("concurrents-tunisie.json", "", 0, MissionStatus.SUCCEEDED),
        ("concurrents-tunisie-echec-partiel.json", "", 3, MissionStatus.PARTIAL),
        (
            "concurrents-tunisie.json",
            "simulate a timeout",
            124,
            MissionStatus.TIMED_OUT,
        ),
        (
            "concurrents-tunisie.json",
            "simulate a runtime error",
            3,
            MissionStatus.PARTIAL,
        ),
    ],
)
def test_cli_runs_research_and_saves_evidence(
    tmp_path: Path,
    hermes_checkout: Path,
    example: str,
    suffix: str,
    exit_code: int,
    status: MissionStatus,
) -> None:
    request = json.loads((EXAMPLES / example).read_bytes())
    request["objective"] += f" {suffix}"
    if exit_code == 124:
        request["timeout_seconds"] = 2
    mission = tmp_path / "mission.json"
    mission.write_text(json.dumps(request), encoding="utf-8")
    output = tmp_path / "output"
    execution = subprocess.run(
        [
            "mission-engine",
            str(mission),
            "--output-dir",
            str(output),
            "--hermes-checkout",
            str(hermes_checkout),
        ],
        capture_output=True,
        timeout=10,
        text=True,
    )
    assert execution.returncode == exit_code, execution.stderr
    label, _, filename = execution.stdout.strip().partition("\t")
    assert label == status
    artifact = Path(filename)
    assert artifact.parent == output
    assert "fake-test-credential" not in artifact.read_text()
    result = MissionResult.model_validate_json(artifact.read_bytes())
    assert result.status == status
    assert result.metrics.search_calls == result.metrics.extraction_calls == 1
    assert result.metrics.sources_usable == result.metrics.candidates == 2
    assert result.sources[0].requested_url == str(result.candidates[0].url)
    assert str(result.sources[0].resolved_url).endswith("#erp")
    if request.get("reference_urls"):
        assert result.metrics.sources_failed == 1
        assert result.sources[2].error == "Source unavailable: [REDACTED]"
    if suffix:
        assert result.issues[0].stage == "runtime"
        assert result.report is None
        assert result.metrics.usage.input_tokens is None
    else:
        assert "intégrateurs" in (result.report or "")
        assert result.metrics.usage.llm_calls == 3
        assert result.metrics.usage.estimated_cost_usd == 0.0
    if exit_code == 124:
        assert result.metrics.duration_seconds < 5


def test_cli_persists_missing_credentials(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    output = tmp_path / "output"
    execution = subprocess.run(
        [
            "mission-engine",
            str(EXAMPLES / "concurrents-tunisie.json"),
            "--output-dir",
            str(output),
        ],
        capture_output=True,
        timeout=10,
        text=True,
    )
    assert execution.returncode == 1
    result = MissionResult.model_validate_json(next(output.glob("*.json")).read_bytes())
    assert result.status == MissionStatus.FAILED
    assert "OPENROUTER_API_KEY" in result.issues[0].message
