import asyncio
import logging
from collections import deque
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from graphlib import TopologicalSorter
from math import isfinite
from types import MappingProxyType
from uuid import UUID, uuid4

_LOGGER = logging.getLogger(__name__)


class TaskStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class TaskContext:
    run_id: UUID
    task_id: str
    deadline: float | None


type TaskAction = Callable[[TaskContext, Mapping[str, object]], Awaitable[object]]


@dataclass(frozen=True)
class TaskSpec:
    id: str
    action: TaskAction
    dependencies: tuple[str, ...] = ()
    timeout_seconds: float | None = None


@dataclass(frozen=True)
class TaskResult:
    status: TaskStatus
    value: object = None
    error_type: str | None = None
    blocked_by: tuple[str, ...] = ()


@dataclass(frozen=True)
class TaskTransition:
    run_id: UUID
    task_id: str
    status: TaskStatus
    occurred_at: datetime


def _prepare(
    tasks: Sequence[TaskSpec], max_concurrency: int
) -> tuple[dict[str, TaskSpec], TopologicalSorter[str]]:
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be positive.")
    specs: dict[str, TaskSpec] = {}
    for spec in tasks:
        if not spec.id.strip() or spec.id in specs:
            raise ValueError(f"Invalid or duplicate task identifier: {spec.id!r}.")
        timeout = spec.timeout_seconds
        if timeout is not None and (not isfinite(timeout) or timeout <= 0):
            raise ValueError(f"Invalid timeout for task {spec.id!r}.")
        specs[spec.id] = spec
    for spec in specs.values():
        missing = tuple(dep for dep in spec.dependencies if dep not in specs)
        if missing:
            raise ValueError(f"Unknown dependencies for task {spec.id!r}: {missing!r}.")
    sorter = TopologicalSorter({spec.id: spec.dependencies for spec in specs.values()})
    sorter.prepare()
    return specs, sorter


async def run_graph(
    tasks: Sequence[TaskSpec],
    *,
    max_concurrency: int,
    run_id: UUID | None = None,
    on_transition: Callable[[TaskTransition], None] | None = None,
) -> dict[str, TaskResult]:
    """Run a validated graph and return terminal results in declaration order."""
    specs, sorter = _prepare(tasks, max_concurrency)
    graph_id = run_id if run_id is not None else uuid4()
    results: dict[str, TaskResult] = {}

    def notify(task_id: str, status: TaskStatus) -> None:
        if on_transition is None:
            return
        try:
            on_transition(TaskTransition(graph_id, task_id, status, datetime.now(UTC)))
        except Exception as error:
            _LOGGER.warning("Task transition observer raised %s.", type(error).__name__)

    async def execute(spec: TaskSpec, inputs: Mapping[str, object]) -> str:
        notify(spec.id, TaskStatus.RUNNING)
        deadline = (
            asyncio.get_running_loop().time() + spec.timeout_seconds
            if spec.timeout_seconds is not None
            else None
        )
        try:
            async with asyncio.timeout_at(deadline):
                value = await spec.action(
                    TaskContext(graph_id, spec.id, deadline), inputs
                )
        except TimeoutError as error:
            result = TaskResult(TaskStatus.TIMED_OUT, error_type=type(error).__name__)
        except Exception as error:
            result = TaskResult(TaskStatus.FAILED, error_type=type(error).__name__)
        else:
            result = TaskResult(TaskStatus.SUCCEEDED, value=value)
        results[spec.id] = result
        notify(spec.id, result.status)
        return spec.id

    for task_id in specs:
        notify(task_id, TaskStatus.PENDING)
    ready = deque(sorter.get_ready())
    active: set[asyncio.Task[str]] = set()
    try:
        async with asyncio.TaskGroup() as group:
            while ready or active:
                while ready and len(active) < max_concurrency:
                    task_id = ready.popleft()
                    spec = specs[task_id]
                    blocked_by = tuple(
                        dep
                        for dep in spec.dependencies
                        if results[dep].status != TaskStatus.SUCCEEDED
                    )
                    if blocked_by:
                        results[task_id] = TaskResult(
                            TaskStatus.BLOCKED, blocked_by=blocked_by
                        )
                        notify(task_id, TaskStatus.BLOCKED)
                        sorter.done(task_id)
                        ready.extend(sorter.get_ready())
                    else:
                        inputs = MappingProxyType(
                            {dep: results[dep].value for dep in spec.dependencies}
                        )
                        active.add(group.create_task(execute(spec, inputs)))
                if active:
                    finished, active = await asyncio.wait(
                        active, return_when=asyncio.FIRST_COMPLETED
                    )
                    sorter.done(*(task.result() for task in finished))
                    ready.extend(sorter.get_ready())
    except asyncio.CancelledError:
        for task_id in specs:
            if task_id not in results:
                notify(task_id, TaskStatus.CANCELLED)
        raise
    return {task_id: results[task_id] for task_id in specs}
