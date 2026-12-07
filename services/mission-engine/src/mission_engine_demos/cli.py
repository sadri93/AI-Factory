import argparse
import asyncio
import sys
from pathlib import Path

from mission_engine.contracts import Mission, MissionStatus
from mission_engine.hermes import DEFAULT_MODEL, HermesAgent
from mission_engine.scenarios import ScenarioRegistry, ScenarioResolutionError
from pydantic import ValidationError

from mission_engine_demos.context import DemoContext
from mission_engine_demos.ecommerce.models import EcommerceMission
from mission_engine_demos.ecommerce.scenario import run_ecommerce
from mission_engine_demos.research import run_research
from mission_engine_demos.task_graph import run_task_graph

EXIT_CODES = {
    MissionStatus.SUCCEEDED: 0,
    MissionStatus.PARTIAL: 3,
    MissionStatus.FAILED: 1,
    MissionStatus.TIMED_OUT: 124,
}


def demonstration_scenarios() -> ScenarioRegistry[DemoContext]:
    scenarios = ScenarioRegistry[DemoContext](default="research")
    scenarios.register("research", Mission, run_research)
    scenarios.register("task-graph-demo", Mission, run_task_graph)
    scenarios.register(
        "ecommerce", EcommerceMission, run_ecommerce, legacy_field="ecommerce"
    )
    return scenarios


def main(
    argv: list[str] | None = None,
    *,
    scenarios: ScenarioRegistry[DemoContext] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description="Run a local AI Factory mission.")
    parser.add_argument("mission", type=Path, help="Mission JSON file")
    parser.add_argument("--output-dir", type=Path, default=Path("mission-results"))
    parser.add_argument(
        "--hermes-checkout", type=Path, default=Path.home() / ".hermes/hermes-agent"
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="OpenRouter model ID")
    parser.add_argument("--route", help="OpenRouter inference provider to allow")
    args = parser.parse_args(argv)
    scenarios = scenarios if scenarios is not None else demonstration_scenarios()
    try:
        execute = scenarios.resolve(args.mission.read_bytes())
    except OSError as error:
        parser.error(f"Cannot read the mission file: {error.strerror}.")
    except ScenarioResolutionError as error:
        parser.error(str(error))
    except ValidationError as error:
        details = [
            f"{'.'.join(map(str, item['loc'])) or 'mission'} ({item['type']})"
            for item in error.errors(include_input=False)
        ]
        parser.error(f"Invalid mission JSON: {', '.join(details)}.")
    try:
        args.output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        hermes = HermesAgent(args.hermes_checkout, args.model, args.route)
        status = asyncio.run(execute(DemoContext(hermes, args.output_dir)))
    except OSError as error:
        print(
            f"Could not persist the mission result: {error.strerror}.", file=sys.stderr
        )
        return 1
    return EXIT_CODES[status]
