import json
from pathlib import Path
from uuid import UUID

from mission_engine.contracts import (
    AgentResult,
    Metrics,
    Mission,
    MissionResult,
)
from mission_engine.local_files import publish_text
from mission_engine.runner import Run


def project_report[T](
    mission: Mission, run: Run[T], result: AgentResult
) -> MissionResult:
    available = [source for source in result.sources if source.usable]
    return MissionResult(
        run_id=run.id,
        mission=mission,
        runtime=run.runtime,
        status=run.status,
        started_at=run.started_at,
        finished_at=run.finished_at,
        report=result.report,
        candidates=result.candidates,
        sources=result.sources,
        issues=run.outcome.issues,
        metrics=Metrics(
            duration_seconds=run.duration_seconds,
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


def save_result(result: MissionResult, directory: Path) -> Path:
    return publish_text(
        directory / f"{result.run_id}.json", result.model_dump_json(indent=2) + "\n"
    )


def artifact_directory(output: Path, run_id: UUID) -> Path:
    return output / f"{run_id}.artifacts"


def bind_artifacts(
    directory: Path, trace: UUID | None, section: str, identifiers: list[UUID | None]
) -> None:
    bindings = {
        f"/{section}/{index}": str(identifier)
        for index, identifier in enumerate(identifiers)
        if identifier is not None
    }
    if bindings or trace is not None:
        publish_text(
            directory / "bindings.json",
            json.dumps(
                {
                    "journal": str(trace) if trace is not None else None,
                    "sources": bindings,
                },
                indent=2,
            )
            + "\n",
        )
