from collections.abc import Mapping
from dataclasses import dataclass, replace
from uuid import UUID

from mission_engine.artifacts import LocalArtifactStore
from mission_engine.contracts import (
    AgentResult,
    Issue,
    Mission,
    MissionStatus,
    Termination,
)
from mission_engine.reporting import artifact_directory
from mission_engine.runner import Outcome, run_mission
from task_engine import TaskContext, TaskSpec, TaskStatus, run_graph

from mission_engine_demos.context import DemoContext
from mission_engine_demos.research import (
    assess_research,
    publish_research_run,
    research_prompt,
)


@dataclass(frozen=True)
class _SourceEvidence:
    url: str
    artifact_id: UUID | None
    usable: bool
    truncated: bool


@dataclass(frozen=True)
class _ResearchEvidence:
    draft: str | None
    sources: tuple[_SourceEvidence, ...]


def _read_input[T](inputs: Mapping[str, object], name: str, expected: type[T]) -> T:
    value = inputs[name]
    if not isinstance(value, expected):
        raise TypeError(f"Unexpected output from task {name!r}.")
    return value


async def run_task_graph(mission: Mission, context: DemoContext) -> MissionStatus:
    french = mission.language.lower().split("-")[0] == "fr"

    async def execute(run_id: UUID) -> Outcome[AgentResult]:
        store = LocalArtifactStore(artifact_directory(context.output, run_id))
        agent_result = AgentResult(termination=Termination.FAILED)

        async def research(
            _task: TaskContext, _inputs: Mapping[str, object]
        ) -> _ResearchEvidence:
            nonlocal agent_result
            agent_result = await replace(context.hermes, store=store).execute(
                mission, prompt=research_prompt(mission)
            )
            if agent_result.termination == Termination.TIMED_OUT:
                raise TimeoutError("Hermes exceeded its deadline.")
            if agent_result.termination == Termination.FAILED:
                raise RuntimeError("The Hermes worker failed.")
            return _ResearchEvidence(
                agent_result.report,
                tuple(
                    _SourceEvidence(
                        str(source.resolved_url or source.requested_url),
                        source.artifact_id,
                        source.usable,
                        source.truncated,
                    )
                    for source in agent_result.sources
                ),
            )

        async def references(_task: TaskContext, inputs: Mapping[str, object]) -> str:
            evidence = _read_input(inputs, "research", _ResearchEvidence)
            lines = []
            for source in evidence.sources:
                if source.usable:
                    suffix = f" (`{source.artifact_id}`)" if source.artifact_id else ""
                    lines.append(f"- {source.url}{suffix}")
            return "\n".join(lines)

        async def limitations(_task: TaskContext, inputs: Mapping[str, object]) -> str:
            evidence = _read_input(inputs, "research", _ResearchEvidence)
            unavailable = "Source inexploitable" if french else "Unusable source"
            truncated = "Source tronquée" if french else "Truncated source"
            lines = []
            for source in evidence.sources:
                if not source.usable:
                    lines.append(f"- {unavailable} — {source.url}")
                elif source.truncated:
                    lines.append(f"- {truncated} — {source.url}")
            return "\n".join(lines)

        async def aggregate(
            _task: TaskContext, inputs: Mapping[str, object]
        ) -> str | None:
            evidence = _read_input(inputs, "research", _ResearchEvidence)
            sources = _read_input(inputs, "references", str)
            gaps = _read_input(inputs, "limitations", str)
            if not sources:
                return None
            heading = "Limites" if french else "Limitations"
            sections = [evidence.draft, f"## Sources\n\n{sources}"]
            if gaps:
                sections.append(f"## {heading}\n\n{gaps}")
            return "\n\n".join(section for section in sections if section)

        results = await run_graph(
            [
                TaskSpec("research", research),
                TaskSpec("references", references, ("research",)),
                TaskSpec("limitations", limitations, ("research",)),
                TaskSpec(
                    "aggregate", aggregate, ("research", "references", "limitations")
                ),
            ],
            run_id=run_id,
            max_concurrency=2,
        )
        assessed = assess_research(agent_result)
        report = results["aggregate"].value
        published = agent_result.model_copy(
            update={"report": report if isinstance(report, str) else None}
        )
        if results["aggregate"].status == TaskStatus.SUCCEEDED:
            if assessed.status == MissionStatus.SUCCEEDED and any(
                source.truncated for source in published.sources
            ):
                return replace(assessed, status=MissionStatus.PARTIAL, value=published)
            return replace(assessed, value=published)

        issues = list(assessed.issues)
        termination = Termination.FAILED
        for task_id, result in results.items():
            if result.status == TaskStatus.TIMED_OUT:
                termination = Termination.TIMED_OUT
            if result.status in (TaskStatus.TIMED_OUT, TaskStatus.FAILED):
                issues.append(
                    Issue(
                        stage="runtime",
                        message=f"Task {task_id!r} ended with status {result.status.value}.",
                    )
                )
        status = (
            MissionStatus.PARTIAL
            if any(source.usable for source in published.sources)
            else MissionStatus.FAILED
        )
        return Outcome(termination, status, published, issues)

    run = await run_mission(context.hermes.name, execute)
    return await publish_research_run(mission, run, context.output)
