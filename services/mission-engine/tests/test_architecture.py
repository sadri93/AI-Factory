import subprocess
import sys
from textwrap import dedent


def test_engine_imports_and_runs_with_demonstrations_unavailable() -> None:
    probe = dedent(
        """
        import asyncio
        import importlib
        import pkgutil
        import sys
        from importlib.abc import MetaPathFinder
        from importlib.machinery import ModuleSpec
        from collections.abc import Sequence
        from uuid import UUID

        class NoDemonstrations(MetaPathFinder):
            def find_spec(
                self, fullname: str, path: Sequence[str] | None = None,
                target: object | None = None,
            ) -> ModuleSpec | None:
                if (
                    fullname.partition(".")[0] in {"mission_engine_demos", "lxml"}
                    or fullname.startswith(("mission_engine.ecommerce", "mission_engine.product_data"))
                ):
                    raise AssertionError(f"Core imported an integration dependency: {fullname}")
                return None

        sys.meta_path.insert(0, NoDemonstrations())

        import mission_engine
        from mission_engine.contracts import MissionStatus, Termination
        from mission_engine.runner import Outcome, run_mission
        from mission_engine.scenarios import ScenarioRegistry
        from pydantic import BaseModel

        for module in pkgutil.walk_packages(mission_engine.__path__, "mission_engine."):
            importlib.import_module(module.name)

        class Survey(BaseModel, extra="forbid"):
            answers: list[str]

        async def summarize(mission: Survey, output: list[int]) -> MissionStatus:
            async def execute(_run_id: UUID) -> Outcome[int]:
                return Outcome(Termination.COMPLETED, MissionStatus.SUCCEEDED, len(mission.answers))
            result = await run_mission("survey", execute)
            assert result.outcome.value is not None
            output.append(result.outcome.value)
            return result.status

        registry = ScenarioRegistry[list[int]]()
        registry.register("survey", Survey, summarize)
        handle = registry.resolve(b'{"scenario":"survey","answers":["first","second"]}')
        summary = []
        assert asyncio.run(handle(summary)) == MissionStatus.SUCCEEDED
        assert summary == [2]
        """
    )
    subprocess.run([sys.executable, "-c", probe], check=True, timeout=10)
