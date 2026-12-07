import os
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic
from typing import Protocol
from uuid import uuid4

from mission_engine.contracts import (
    AgentResult,
    Issue,
    Metrics,
    Mission,
    MissionResult,
    MissionStatus,
    Termination,
)
from mission_engine.ecommerce_models import MIN_SITES


class Agent(Protocol):
    @property
    def name(self) -> str: ...

    async def execute(self, mission: Mission) -> AgentResult:
        """Bound execution by the mission deadline and return any available evidence."""
        ...


def _status(result: AgentResult, usable_count: int) -> MissionStatus:
    if result.termination == Termination.TIMED_OUT:
        return MissionStatus.TIMED_OUT
    if result.ecommerce is not None:
        metrics = result.ecommerce.metrics
        if not metrics.sites_collected:
            return MissionStatus.FAILED
        if (
            result.termination == Termination.FAILED
            or result.issues
            or metrics.sites_collected < MIN_SITES
            or metrics.sites_collected < metrics.sites_selected
            or metrics.sites_truncated
        ):
            return MissionStatus.PARTIAL
        return MissionStatus.SUCCEEDED
    if not usable_count:
        return MissionStatus.FAILED
    if (
        result.termination == Termination.FAILED
        or result.issues
        or not result.report
        or usable_count < len(result.sources)
    ):
        return MissionStatus.PARTIAL
    return MissionStatus.SUCCEEDED


async def run_mission(mission: Mission, agent: Agent) -> MissionResult:
    run_id = uuid4()
    started_at = datetime.now(UTC)
    start = monotonic()
    try:
        result = await agent.execute(mission)
    except TimeoutError:
        result = AgentResult(
            termination=Termination.TIMED_OUT,
            issues=[
                Issue(stage="runtime", message="The mission deadline was exceeded.")
            ],
        )
    except Exception as error:
        result = AgentResult(
            termination=Termination.FAILED,
            issues=[
                Issue(
                    stage="runtime",
                    message=f"Agent execution failed ({type(error).__name__}).",
                )
            ],
        )
    duration = monotonic() - start
    available = [source for source in result.sources if source.usable]
    issues = list(result.issues)
    if result.termination == Termination.COMPLETED and result.ecommerce is None:
        if not available:
            issues.append(
                Issue(stage="extraction", message="The run returned no usable sources.")
            )
        elif not result.report:
            issues.append(Issue(stage="report", message="The run returned no report."))
    return MissionResult(
        run_id=run_id,
        mission=mission,
        runtime=agent.name,
        status=_status(result, len(available)),
        started_at=started_at,
        finished_at=datetime.now(UTC),
        report=result.report,
        candidates=result.candidates,
        sources=result.sources,
        issues=issues,
        ecommerce=result.ecommerce,
        metrics=Metrics(
            duration_seconds=round(duration, 3),
            search_calls=result.search_calls,
            extraction_calls=result.extraction_calls,
            candidates=len(result.candidates),
            sources_requested=len(result.sources),
            sources_usable=len(available),
            sources_failed=len(result.sources) - len(available),
            sources_truncated=sum(source.truncated for source in available),
            usage=result.usage,
        ),
    )


def publish_text(destination: Path, text: str) -> Path:
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        pending = Path(temporary.name)
        try:
            temporary.write(text.encode())
            temporary.close()
            os.replace(pending, destination)
        finally:
            pending.unlink(missing_ok=True)
    return destination


def save_result(result: MissionResult, directory: Path) -> Path:
    exclude = (
        None
        if result.mission.ecommerce
        else {"ecommerce": True, "mission": {"ecommerce"}}
    )
    return publish_text(
        directory / f"{result.run_id}.json",
        result.model_dump_json(indent=2, exclude=exclude) + "\n",
    )
