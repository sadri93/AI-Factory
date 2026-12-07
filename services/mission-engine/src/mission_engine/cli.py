import argparse
import asyncio
import sys
from pathlib import Path

from pydantic import ValidationError

from mission_engine.contracts import MissionStatus
from mission_engine.hermes import DEFAULT_MODEL, HermesAgent
from mission_engine.scenarios import load_mission, run_scenario

EXIT_CODES = {
    MissionStatus.SUCCEEDED: 0,
    MissionStatus.PARTIAL: 3,
    MissionStatus.FAILED: 1,
    MissionStatus.TIMED_OUT: 124,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run a local AI Factory research mission."
    )
    parser.add_argument("mission", type=Path, help="Mission JSON file")
    parser.add_argument("--output-dir", type=Path, default=Path("mission-results"))
    parser.add_argument(
        "--hermes-checkout", type=Path, default=Path.home() / ".hermes/hermes-agent"
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="OpenRouter model ID")
    parser.add_argument("--route", help="OpenRouter inference provider to allow")
    args = parser.parse_args(argv)
    try:
        mission = load_mission(args.mission.read_bytes())
    except OSError as error:
        parser.error(f"Cannot read the mission file: {error.strerror}.")
    except ValidationError as error:
        details = [
            f"{'.'.join(map(str, item['loc'])) or 'mission'} ({item['type']})"
            for item in error.errors(include_input=False)
        ]
        parser.error(f"Invalid mission JSON: {', '.join(details)}.")
    try:
        args.output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        hermes = HermesAgent(args.hermes_checkout, args.model, args.route)
        status = asyncio.run(run_scenario(mission, hermes, args.output_dir))
    except OSError as error:
        print(
            f"Could not persist the mission result: {error.strerror}.", file=sys.stderr
        )
        return 1
    return EXIT_CODES[status]
