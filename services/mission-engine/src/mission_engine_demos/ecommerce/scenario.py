import asyncio
from dataclasses import replace
from uuid import UUID

from mission_engine.acquisition import PageFetcher
from mission_engine.artifacts import LocalArtifactStore
from mission_engine.contracts import AgentResult, MissionStatus
from mission_engine.redaction import redact_text
from mission_engine.reporting import (
    artifact_directory,
    bind_artifacts,
    project_report,
    save_result,
)
from mission_engine.runner import Outcome, run_mission

from mission_engine_demos.context import DemoContext
from mission_engine_demos.ecommerce.models import (
    EcommerceMission,
    EcommerceMissionResult,
)
from mission_engine_demos.ecommerce.report import save_html, terminal_summary
from mission_engine_demos.ecommerce.workflow import (
    EcommerceExecution,
    EcommerceWorkflow,
)


async def run_ecommerce(
    mission: EcommerceMission, context: DemoContext, fetcher: PageFetcher | None = None
) -> MissionStatus:
    async def execute(run_id: UUID) -> Outcome[EcommerceExecution]:
        store = LocalArtifactStore(artifact_directory(context.output, run_id))
        workflow = EcommerceWorkflow(
            replace(context.hermes, store=store), store, fetcher
        )
        return await workflow.execute(mission)

    run = await run_mission(EcommerceWorkflow.name, execute)
    value = run.outcome.value
    discovery = (
        value.discovery if value else AgentResult(termination=run.outcome.termination)
    )
    collection = value.collection if value else None
    await asyncio.to_thread(
        bind_artifacts,
        artifact_directory(context.output, run.id),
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
    destination = await asyncio.to_thread(save_result, result, context.output)
    html = await asyncio.to_thread(save_html, result, context.output)
    print(redact_text(terminal_summary(result)))
    print(f"\nJSON · {destination}\nHTML · {html}")
    return run.status
