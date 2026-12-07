import asyncio
import logging
import subprocess
import sys
from collections.abc import Mapping
from graphlib import CycleError
from uuid import uuid4

import pytest
from task_engine import TaskContext, TaskSpec, TaskStatus, TaskTransition, run_graph


@pytest.mark.asyncio
async def test_ready_successor_can_run_while_an_independent_task_is_active() -> None:
    slow_started = asyncio.Event()
    release_slow = asyncio.Event()
    fast_branch_done = asyncio.Event()
    events: list[TaskTransition] = []
    run_id = uuid4()

    async def slow(context: TaskContext, inputs: Mapping[str, object]) -> str:
        assert context.run_id == run_id
        assert context.task_id == "slow"
        assert context.deadline is None
        assert not inputs
        slow_started.set()
        await release_slow.wait()
        return "slow output"

    async def fast(_context: TaskContext, _inputs: Mapping[str, object]) -> str:
        await slow_started.wait()
        return "fast output"

    async def follow(_context: TaskContext, inputs: Mapping[str, object]) -> object:
        assert dict(inputs) == {"fast": "fast output"}
        fast_branch_done.set()
        return inputs["fast"]

    async def join(_context: TaskContext, inputs: Mapping[str, object]) -> object:
        assert release_slow.is_set()
        return inputs["slow"], inputs["follow"]

    async with asyncio.timeout(2), asyncio.TaskGroup() as group:
        graph = group.create_task(
            run_graph(
                [
                    TaskSpec("slow", slow),
                    TaskSpec("fast", fast),
                    TaskSpec("follow", follow, ("fast",)),
                    TaskSpec("join", join, ("slow", "follow")),
                ],
                max_concurrency=2,
                run_id=run_id,
                on_transition=events.append,
            )
        )
        await fast_branch_done.wait()
        assert not any(
            event.task_id == "join" and event.status == TaskStatus.RUNNING
            for event in events
        )
        release_slow.set()

    assert graph.result()["join"].value == ("slow output", "fast output")
    assert all(event.run_id == run_id and event.occurred_at.tzinfo for event in events)
    for task_id in graph.result():
        assert [event.status for event in events if event.task_id == task_id] == [
            TaskStatus.PENDING,
            TaskStatus.RUNNING,
            TaskStatus.SUCCEEDED,
        ]


@pytest.mark.asyncio
async def test_concurrency_limit_and_failure_isolation() -> None:
    started = asyncio.Event()
    release = asyncio.Event()
    calls: list[str] = []

    async def fail(context: TaskContext, _inputs: Mapping[str, object]) -> None:
        calls.append(context.task_id)
        started.set()
        await release.wait()
        raise RuntimeError("sensitive exception details")

    async def independent(context: TaskContext, _inputs: Mapping[str, object]) -> str:
        calls.append(context.task_id)
        return "kept"

    async with asyncio.timeout(2), asyncio.TaskGroup() as group:
        graph = group.create_task(
            run_graph(
                [
                    TaskSpec("failure", fail),
                    TaskSpec("independent", independent),
                    TaskSpec("blocked", independent, ("failure",)),
                    TaskSpec("downstream", independent, ("blocked", "independent")),
                ],
                max_concurrency=1,
            )
        )
        await started.wait()
        assert calls == ["failure"]
        release.set()

    results = graph.result()
    assert calls == ["failure", "independent"]
    assert results["failure"].status == TaskStatus.FAILED
    assert results["failure"].error_type == "RuntimeError"
    assert results["independent"].value == "kept"
    assert (
        results["blocked"].status == results["downstream"].status == TaskStatus.BLOCKED
    )
    assert results["blocked"].blocked_by == ("failure",)
    assert results["downstream"].blocked_by == ("blocked",)


@pytest.mark.asyncio
async def test_task_timeout_waits_for_cleanup_and_blocks_dependants() -> None:
    cleaned = asyncio.Event()

    async def wait(context: TaskContext, _inputs: Mapping[str, object]) -> None:
        assert context.deadline is not None
        try:
            await asyncio.Event().wait()
        finally:
            cleaned.set()

    async with asyncio.timeout(2):
        results = await run_graph(
            [
                TaskSpec("timeout", wait, timeout_seconds=0.01),
                TaskSpec("blocked", wait, ("timeout",)),
            ],
            max_concurrency=1,
        )

    assert cleaned.is_set()
    assert results["timeout"].status == TaskStatus.TIMED_OUT
    assert results["blocked"].status == TaskStatus.BLOCKED


@pytest.mark.asyncio
async def test_cancellation_drains_active_tasks_and_notifies_pending_tasks() -> None:
    started = asyncio.Event()
    cleaned = asyncio.Event()
    events: list[TaskTransition] = []

    async def wait(_context: TaskContext, _inputs: Mapping[str, object]) -> None:
        started.set()
        try:
            await asyncio.Event().wait()
        finally:
            await asyncio.sleep(0)
            cleaned.set()

    async with asyncio.timeout(2), asyncio.TaskGroup() as group:
        graph = group.create_task(
            run_graph(
                [TaskSpec("active", wait), TaskSpec("queued", wait)],
                max_concurrency=1,
                on_transition=events.append,
            )
        )
        await started.wait()
        graph.cancel()
        with pytest.raises(asyncio.CancelledError):
            await graph

    assert cleaned.is_set()
    assert [(event.task_id, event.status) for event in events] == [
        ("active", TaskStatus.PENDING),
        ("queued", TaskStatus.PENDING),
        ("active", TaskStatus.RUNNING),
        ("active", TaskStatus.CANCELLED),
        ("queued", TaskStatus.CANCELLED),
    ]


@pytest.mark.parametrize(
    ("graph", "limit", "error"),
    [
        ([("a", ("missing",))], 1, ValueError),
        ([("a", ("b",)), ("b", ("a",))], 1, CycleError),
        ([("a", ()), ("a", ())], 1, ValueError),
        ([("a", ())], 0, ValueError),
    ],
)
@pytest.mark.asyncio
async def test_invalid_graph_has_no_transitions_or_task_calls(
    graph: list[tuple[str, tuple[str, ...]]], limit: int, error: type[ValueError]
) -> None:
    async def unexpected(_context: TaskContext, _inputs: Mapping[str, object]) -> None:
        pytest.fail("Invalid graph executed a task.")

    events: list[TaskTransition] = []
    tasks = [TaskSpec(task_id, unexpected, deps) for task_id, deps in graph]
    with pytest.raises(error):
        await run_graph(tasks, max_concurrency=limit, on_transition=events.append)
    assert not events


@pytest.mark.asyncio
async def test_observer_failure_does_not_change_results(
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def execute(_context: TaskContext, _inputs: Mapping[str, object]) -> int:
        return 42

    def broken_observer(_event: TaskTransition) -> None:
        raise RuntimeError("private observer details")

    with caplog.at_level(logging.WARNING):
        results = await run_graph(
            [TaskSpec("work", execute)],
            max_concurrency=1,
            on_transition=broken_observer,
        )

    assert results["work"].value == 42
    assert "Task transition observer raised RuntimeError." in caplog.text
    assert "private observer details" not in caplog.text


def test_task_engine_runs_with_only_the_standard_library() -> None:
    source = sys.modules["task_engine"].__file__
    assert source is not None
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-c",
            """
import asyncio
import sys
from collections.abc import Mapping
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve().parents[1]))
from task_engine import TaskContext, TaskSpec, run_graph

async def execute(context: TaskContext, inputs: Mapping[str, object]) -> str:
    return context.task_id

result = asyncio.run(run_graph([TaskSpec("standalone", execute)], max_concurrency=1))
assert result["standalone"].value == "standalone"
""",
            source,
        ],
        check=True,
        timeout=10,
    )
