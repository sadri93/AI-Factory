import asyncio
import json
import subprocess
from pathlib import Path
from uuid import UUID

import pytest
from mission_engine.artifacts import CaptureStatus, LocalArtifactStore
from mission_engine.contracts import MissionResult, MissionStatus
from mission_engine.public_web import PublicPage
from mission_engine_demos import cli
from mission_engine_demos.context import DemoContext
from mission_engine_demos.ecommerce.models import (
    EcommerceMission,
    EcommerceMissionResult,
    SiteStatus,
)
from mission_engine_demos.ecommerce.scenario import run_ecommerce
from pydantic import BaseModel, HttpUrl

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
        assert "Tunisie" in user_message or "Python 3.12" in user_message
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
        if "simulate a truncated source" in user_message:
            pages[0]["content"] += "\\n──────── [TRUNCATED] ────────"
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
    if exit_code == 0:
        request["ecommerce"] = None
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
    assert "ecommerce" not in json.loads(artifact.read_bytes())
    assert result.status == status
    assert result.metrics.search_calls == result.metrics.extraction_calls == 1
    assert result.metrics.sources_usable == result.metrics.candidates == 2
    assert result.sources[0].requested_url == str(result.candidates[0].url)
    assert str(result.sources[0].resolved_url).endswith("#erp")
    evidence_directory = artifact.with_suffix(".artifacts")
    bindings = json.loads((evidence_directory / "bindings.json").read_bytes())
    store = LocalArtifactStore(evidence_directory)
    trace_id = UUID(bindings["journal"])
    trace = store.read(trace_id)
    assert b"web_extract" in trace and b"fake-test-credential" not in trace
    for index, source in enumerate(result.sources[:2]):
        captured_id = UUID(bindings["sources"][f"/sources/{index}"])
        assert store.get(captured_id).parent_id == trace_id
        assert store.read(captured_id).decode() == source.text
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


@pytest.mark.parametrize(
    ("mode", "exit_code", "status", "aggregated"),
    [
        ("complete", 0, MissionStatus.SUCCEEDED, True),
        ("missing source", 3, MissionStatus.PARTIAL, True),
        ("simulate a truncated source", 3, MissionStatus.PARTIAL, True),
        ("simulate a runtime error", 3, MissionStatus.PARTIAL, False),
        ("simulate a timeout", 124, MissionStatus.TIMED_OUT, False),
    ],
)
def test_task_graph_cli_preserves_outcomes_and_artifact_references(
    tmp_path: Path,
    hermes_checkout: Path,
    capsys: pytest.CaptureFixture[str],
    mode: str,
    exit_code: int,
    status: MissionStatus,
    aggregated: bool,
) -> None:
    request = json.loads((EXAMPLES / "task-graph-demo.json").read_bytes())
    request["objective"] += f" {mode}"
    if mode == "missing source":
        request["reference_urls"] = ["https://unavailable.invalid/reference"]
    if mode == "simulate a timeout":
        request["timeout_seconds"] = 2
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(json.dumps(request), encoding="utf-8")
    output = tmp_path / "output"

    assert (
        cli.main(
            [
                str(mission_file),
                "--output-dir",
                str(output),
                "--hermes-checkout",
                str(hermes_checkout),
            ]
        )
        == exit_code
    )
    label, _, filename = capsys.readouterr().out.strip().partition("\t")
    result_path = Path(filename)
    result = MissionResult.model_validate_json(result_path.read_bytes())
    assert result.status == label == status
    assert result.metrics.sources_usable == 2
    artifact_dir = result_path.with_suffix(".artifacts")
    bindings = json.loads((artifact_dir / "bindings.json").read_bytes())
    capture_id = UUID(bindings["sources"]["/sources/0"])
    content = LocalArtifactStore(artifact_dir).read(capture_id)
    assert content.decode() == result.sources[0].text
    if aggregated:
        assert result.report is not None
        assert (
            f"## Sources\n\n- https://tunis.example/solutions#erp (`{capture_id}`)"
            in result.report
        )
        assert "Intégration ERP à Tunis." not in result.report
        if mode == "missing source":
            assert (
                "Source inexploitable — https://unavailable.invalid/reference"
                in result.report
            )
        if mode == "simulate a truncated source":
            assert (
                "Source tronquée — https://tunis.example/solutions#erp" in result.report
            )
            assert result.metrics.sources_truncated == 1
    else:
        assert result.report is None
        assert any("Task 'research'" in issue.message for issue in result.issues)


@pytest.mark.parametrize(("scenario", "expected_code"), [("survey", 0), ("unknown", 2)])
def test_cli_accepts_an_explicitly_registered_scenario(
    tmp_path: Path, scenario: str, expected_code: int
) -> None:
    class Survey(BaseModel, extra="forbid"):
        answers: list[str]

    calls: list[list[str]] = []

    async def summarize(mission: Survey, context: DemoContext) -> MissionStatus:
        assert context.output.is_dir()
        calls.append(mission.answers)
        return MissionStatus.SUCCEEDED

    scenarios = cli.demonstration_scenarios()
    scenarios.register("survey", Survey, summarize)
    mission = tmp_path / "mission.json"
    mission.write_text(
        json.dumps({"scenario": scenario, "answers": ["first"]}), encoding="utf-8"
    )
    output = tmp_path / "output"
    arguments = [str(mission), "--output-dir", str(output)]
    if expected_code == 0:
        assert cli.main(arguments, scenarios=scenarios) == expected_code
        assert calls == [["first"]]
    else:
        with pytest.raises(SystemExit) as error:
            cli.main(arguments, scenarios=scenarios)
        assert error.value.code == expected_code
        assert not calls and not output.exists()


class ParallelPages:
    def __init__(self) -> None:
        self.release = asyncio.Event()
        self.active = 0

    async def fetch(self, candidate: HttpUrl) -> PublicPage:
        self.active += 1
        try:
            if self.active == 3:
                self.release.set()
            await asyncio.wait_for(self.release.wait(), 1)
            host = candidate.host
            if host == "shop6.tn":
                return PublicPage(
                    candidate, blocked=True, error="robots.txt disallows this URL."
                )
            if host == "shop7.tn":
                return PublicPage(candidate, 200, b"<h1>Catalogue unavailable</h1>")
            if host == "shop8.tn":
                return PublicPage(
                    candidate, 200, b"<h1>Partial content", truncated=True
                )
            return PublicPage(
                candidate,
                200,
                b"""
                <article class="product-miniature">
                <h2 class="product-title"><a href="/detail/smartphone">Phone &lt;script&gt;</a></h2>
                <span class="regular-price">649,000 DT</span><span class="price">599,000 DT</span>
                </article>
                """,
            )
        finally:
            self.active -= 1


FAKE_TOOLS = """
import json


def handle_function_call(name: str, args: dict[str, object], *, enabled_toolsets: list[str]) -> str:
    assert name == "web_search" and enabled_toolsets == ["search"]
    assert "Tunisie" in args["query"]
    return json.dumps({"data": {"web": [
        {"url": f"https://shop{i}.tn/catalogue", "title": f"Shop {i} Tunisie"}
        for i in range(1, 9)
    ] + [
        {"url": "https://www.shop1.tn/duplicate"},
        {"url": "https://external.example/catalogue"},
    ]}})
"""


@pytest.mark.parametrize("explicit", [False, True])
def test_ecommerce_cli_creates_aligned_terminal_json_and_html_outputs(
    tmp_path: Path,
    hermes_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    explicit: bool,
) -> None:
    tools = hermes_checkout / "tools"
    tools.mkdir()
    (tools / "__init__.py").touch()
    (tools / "calls.py").write_text(FAKE_TOOLS, encoding="utf-8")
    monkeypatch.delenv("OPENROUTER_API_KEY")
    settings = json.loads((EXAMPLES / "legacy" / "ecommerce-tunisie.json").read_bytes())
    settings["ecommerce"]["concurrency"] = 3
    if explicit:
        settings["scenario"] = "ecommerce"
    mission = tmp_path / "mission.json"
    mission.write_text(json.dumps(settings), encoding="utf-8")
    output = tmp_path / "output"
    pages = ParallelPages()

    async def run_with_pages(
        mission: EcommerceMission, context: DemoContext
    ) -> MissionStatus:
        return await run_ecommerce(mission, context, pages)

    monkeypatch.setattr(cli, "run_ecommerce", run_with_pages)
    exit_code = cli.main(
        [
            str(mission),
            "--output-dir",
            str(output),
            "--hermes-checkout",
            str(hermes_checkout),
        ]
    )
    assert exit_code == 3
    artifact = next(output.glob("*.json"))
    result = EcommerceMissionResult.model_validate_json(artifact.read_bytes())
    assert result.status == MissionStatus.PARTIAL
    assert result.ecommerce is not None
    metrics = result.ecommerce.metrics
    assert metrics.domains_discovered == metrics.sites_attempted == 8
    assert (
        metrics.sites_collected
        == metrics.promotions_observed
        == metrics.prices_observed
        == 5
    )
    assert metrics.peak_concurrency == 3
    assert metrics.sites_blocked == metrics.sites_truncated == 1
    assert metrics.sites_without_products == 2
    assert result.metrics.search_calls == len(settings["ecommerce"]["search_queries"])
    assert result.metrics.usage.estimated_cost_usd == 0.0
    assert result.metrics.usage.llm_calls == 0
    assert metrics.web_search_cost_usd is None
    assert result.ecommerce.sites[5].status == SiteStatus.BLOCKED
    assert result.ecommerce.sites[0].observed_at
    evidence_directory = artifact.with_suffix(".artifacts")
    bindings = json.loads((evidence_directory / "bindings.json").read_bytes())
    store = LocalArtifactStore(evidence_directory)
    assert len(bindings["sources"]) == 8
    observed_id = UUID(bindings["sources"]["/ecommerce/sites/0"])
    assert b"599,000 DT" in store.read(observed_id)
    assert (
        store.get(UUID(bindings["sources"]["/ecommerce/sites/5"])).content_ref is None
    )
    no_product = store.get(UUID(bindings["sources"]["/ecommerce/sites/6"]))
    assert no_product.status == CaptureStatus.CAPTURED
    assert b"Catalogue unavailable" in store.read(no_product.id)
    html = artifact.with_suffix(".html").read_text(encoding="utf-8")
    assert "Phone &lt;script&gt;" in html and "<script>" not in html
    assert "599.000 TND" in html and "https://shop1.tn/catalogue" in html
    terminal = capsys.readouterr().out
    assert (
        "Phone <script> · 599.000 TND" in terminal
        and "Sites avec des produits · 5" in terminal
    )
