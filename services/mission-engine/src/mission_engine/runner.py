from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from time import monotonic
from uuid import UUID, uuid4

from mission_engine.contracts import Issue, MissionStatus, Termination


@dataclass(frozen=True)
class Outcome[T]:
    termination: Termination
    status: MissionStatus
    value: T | None = None
    issues: list[Issue] = field(default_factory=list)


@dataclass(frozen=True)
class Run[T]:
    id: UUID
    runtime: str
    started_at: datetime
    finished_at: datetime
    duration_seconds: float
    outcome: Outcome[T]

    @property
    def status(self) -> MissionStatus:
        if self.outcome.termination == Termination.TIMED_OUT:
            return MissionStatus.TIMED_OUT
        return self.outcome.status


async def run_mission[T](
    runtime: str, execute: Callable[[UUID], Awaitable[Outcome[T]]]
) -> Run[T]:
    run_id = uuid4()
    started_at = datetime.now(UTC)
    start = monotonic()
    try:
        outcome = await execute(run_id)
    except TimeoutError:
        outcome = Outcome(
            Termination.TIMED_OUT,
            MissionStatus.TIMED_OUT,
            issues=[
                Issue(stage="runtime", message="The mission deadline was exceeded.")
            ],
        )
    except Exception as error:
        outcome = Outcome(
            Termination.FAILED,
            MissionStatus.FAILED,
            issues=[
                Issue(
                    stage="runtime",
                    message=f"Agent execution failed ({type(error).__name__}).",
                )
            ],
        )
    return Run(
        id=run_id,
        runtime=runtime,
        started_at=started_at,
        finished_at=datetime.now(UTC),
        duration_seconds=round(monotonic() - start, 3),
        outcome=outcome,
    )
