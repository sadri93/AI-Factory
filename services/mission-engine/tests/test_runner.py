from pathlib import Path
from uuid import UUID

import pytest
from mission_engine.contracts import (
    AgentResult,
    Mission,
    MissionResult,
    MissionStatus,
    Source,
    Termination,
)
from mission_engine.reporting import project_report, save_result
from mission_engine.runner import Outcome, run_mission
from mission_engine_demos.research import assess_research
from pydantic import HttpUrl, ValidationError

SOURCE = Source(
    requested_url="https://integration.example/erp",
    resolved_url=HttpUrl("https://integration.example/erp"),
    text="Nous intégrons des ERP en Tunisie.",
    truncated=True,
)
MISSION = Mission(
    name="Competitor research", objective="Find Tunisian ERP integrators."
)


class StubAgent:
    name = "stub"

    def __init__(self, result: AgentResult | Exception) -> None:
        self.result = result

    async def execute(self, mission: Mission) -> AgentResult:
        assert mission == MISSION
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.mark.parametrize(
    "values",
    [
        {"objective": " "},
        {"timeout_seconds": 0},
        {"max_turns": 13},
        {"max_output_tokens": "1024"},
        {"reference_urls": ["file:///etc/hosts"]},
        {"unexpected": True},
    ],
)
def test_mission_rejects_invalid_input(values: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Mission.model_validate({**MISSION.model_dump(), **values})


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("agent_result", "expected_status", "usable", "failed"),
    [
        (
            AgentResult(
                termination=Termination.COMPLETED, report="Rapport", sources=[SOURCE]
            ),
            MissionStatus.SUCCEEDED,
            1,
            0,
        ),
        (
            AgentResult(
                termination=Termination.COMPLETED,
                report="Rapport",
                sources=[
                    SOURCE,
                    Source(
                        requested_url="https://example.invalid/", error="Unavailable"
                    ),
                ],
            ),
            MissionStatus.PARTIAL,
            1,
            1,
        ),
        (
            AgentResult(termination=Termination.COMPLETED, report="Unverified claims"),
            MissionStatus.FAILED,
            0,
            0,
        ),
        (
            AgentResult(termination=Termination.FAILED, sources=[SOURCE]),
            MissionStatus.PARTIAL,
            1,
            0,
        ),
        (
            AgentResult(termination=Termination.TIMED_OUT, sources=[SOURCE]),
            MissionStatus.TIMED_OUT,
            1,
            0,
        ),
        (TimeoutError(), MissionStatus.TIMED_OUT, 0, 0),
        (RuntimeError("private runtime detail"), MissionStatus.FAILED, 0, 0),
    ],
)
async def test_runner_persists_structured_outcomes(
    tmp_path: Path,
    agent_result: AgentResult | Exception,
    expected_status: MissionStatus,
    usable: int,
    failed: int,
) -> None:
    agent = StubAgent(agent_result)

    async def execute(_run_id: UUID) -> Outcome[AgentResult]:
        return assess_research(await agent.execute(MISSION))

    run = await run_mission(agent.name, execute)
    result = project_report(
        MISSION,
        run,
        run.outcome.value or AgentResult(termination=run.outcome.termination),
    )
    destination = save_result(result, tmp_path / "results")
    saved = MissionResult.model_validate_json(destination.read_bytes())
    assert saved == result
    assert saved.runtime == "stub"
    assert saved.status == expected_status
    assert saved.metrics.sources_usable == usable
    assert saved.metrics.sources_failed == failed
    assert saved.metrics.sources_truncated == usable
    assert saved.finished_at >= saved.started_at
    assert saved.metrics.duration_seconds >= 0
    assert destination.stat().st_mode & 0o077 == 0
    assert list(destination.parent.iterdir()) == [destination]
    assert "private runtime detail" not in destination.read_text()


@pytest.mark.asyncio
async def test_runner_accepts_a_typed_result_without_web_sources_or_report() -> None:
    async def execute(run_id: UUID) -> Outcome[tuple[UUID, int]]:
        return Outcome(Termination.COMPLETED, MissionStatus.SUCCEEDED, (run_id, 3))

    run = await run_mission("counter", execute)
    assert run.status == MissionStatus.SUCCEEDED
    assert run.outcome.value == (run.id, 3)
