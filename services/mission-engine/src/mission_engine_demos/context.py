from dataclasses import dataclass
from pathlib import Path

from mission_engine.hermes import HermesAgent


@dataclass(frozen=True)
class DemoContext:
    hermes: HermesAgent
    output: Path
