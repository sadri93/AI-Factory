import asyncio
import json
from dataclasses import replace
from pathlib import Path
from uuid import UUID

from mission_engine.acquisition import PageFetcher
from mission_engine.artifacts import LocalArtifactStore
from mission_engine.contracts import (
    AgentResult,
    Issue,
    Mission,
    MissionStatus,
    Termination,
)
from mission_engine.ecommerce import EcommerceExecution, EcommerceWorkflow
from mission_engine.ecommerce_models import EcommerceMission, EcommerceMissionResult
from mission_engine.ecommerce_report import save_html, terminal_summary
from mission_engine.hermes import HermesAgent
from mission_engine.local_files import publish_text
from mission_engine.redaction import redact_text
from mission_engine.reporting import project_report, save_result
from mission_engine.runner import Outcome, run_mission


def load_mission(raw: bytes) -> Mission:
    try:
        payload = json.loads(raw)
    except (ValueError, RecursionError):
        return Mission.model_validate_json(raw)
    if isinstance(payload, dict) and "ecommerce" in payload:
        if payload["ecommerce"] is not None:
            return EcommerceMission.model_validate_json(raw)
        # Older JSON allowed an explicit null to select the research scenario.
        del payload["ecommerce"]
        return Mission.model_validate(payload)
    return Mission.model_validate_json(raw)


def assess_research(result: AgentResult) -> Outcome[AgentResult]:
    available = sum(source.usable for source in result.sources)
    issues = list(result.issues)
    if result.termination == Termination.COMPLETED:
        if not available:
            issues.append(
                Issue(stage="extraction", message="The run returned no usable sources.")
            )
        elif not result.report:
            issues.append(Issue(stage="report", message="The run returned no report."))

    if not available:
        status = MissionStatus.FAILED
    elif (
        result.termination == Termination.FAILED
        or issues
        or not result.report
        or available < len(result.sources)
    ):
        status = MissionStatus.PARTIAL
    else:
        status = MissionStatus.SUCCEEDED
    return Outcome(result.termination, status, result, issues)


def _artifact_directory(output: Path, run_id: UUID) -> Path:
    return output / f"{run_id}.artifacts"


def _bind_artifacts(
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


async def run_research(
    mission: Mission, hermes: HermesAgent, output: Path
) -> MissionStatus:
    async def execute(run_id: UUID) -> Outcome[AgentResult]:
        store = LocalArtifactStore(_artifact_directory(output, run_id))
        return assess_research(await replace(hermes, store=store).execute(mission))

    run = await run_mission(hermes.name, execute)
    result = run.outcome.value or AgentResult(termination=run.outcome.termination)
    await asyncio.to_thread(
        _bind_artifacts,
        _artifact_directory(output, run.id),
        result.trace_artifact_id,
        "sources",
        [source.artifact_id for source in result.sources],
    )
    destination = await asyncio.to_thread(
        save_result, project_report(mission, run, result), output
    )
    print(f"{run.status.value}\t{destination}")
    return run.status


async def run_ecommerce(
    mission: EcommerceMission,
    hermes: HermesAgent,
    output: Path,
    fetcher: PageFetcher | None = None,
) -> MissionStatus:
    async def execute(run_id: UUID) -> Outcome[EcommerceExecution]:
        store = LocalArtifactStore(_artifact_directory(output, run_id))
        workflow = EcommerceWorkflow(replace(hermes, store=store), store, fetcher)
        return await workflow.execute(mission)

    run = await run_mission(EcommerceWorkflow.name, execute)
    value = run.outcome.value
    discovery = (
        value.discovery if value else AgentResult(termination=run.outcome.termination)
    )
    collection = value.collection if value else None
    await asyncio.to_thread(
        _bind_artifacts,
        _artifact_directory(output, run.id),
        discovery.trace_artifact_id,
        "ecommerce/sites",
        [site.artifact_id for site in collection.sites] if collection else [],
    )
    common = project_report(mission, run, discovery)
    result = EcommerceMissionResult(
        **common.model_dump(exclude={"mission", "report"}),
        mission=mission,
        report=None,
        ecommerce=collection,
    )
    destination = await asyncio.to_thread(save_result, result, output)
    html = await asyncio.to_thread(save_html, result, output)
    print(redact_text(terminal_summary(result)))
    print(f"\nJSON · {destination}\nHTML · {html}")
    return run.status


async def run_scenario(
    mission: Mission, hermes: HermesAgent, output: Path
) -> MissionStatus:
    if isinstance(mission, EcommerceMission):
        return await run_ecommerce(mission, hermes, output)
    return await run_research(mission, hermes, output)
