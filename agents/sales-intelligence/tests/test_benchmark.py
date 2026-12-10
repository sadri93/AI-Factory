import json
import subprocess
import sys
from pathlib import Path

import pytest

BENCHMARK = Path(__file__).resolve().parents[3] / "docs/poc/sales-intelligence/advanced"
HEADER = "id,kind,canonical,finance,publisher_role,contact_relation\n"
ROW = "E01,freelance,E01,below_target,final,none\n"


def score(directory: Path, csv_text: str) -> subprocess.CompletedProcess[str]:
    output = directory / "run.csv"
    output.write_text(csv_text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(BENCHMARK / "score.py"), str(output)],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )


def test_duplicate_ids_cannot_inflate_precision_or_coverage(tmp_path: Path) -> None:
    unknown = ROW.replace("E01", "ZZ1")
    result = score(tmp_path, HEADER + ROW + ROW + unknown)
    assert result.returncode == 0, result.stderr
    metrics = json.loads(result.stdout)
    assert metrics["unknown_ids"] == ["ZZ1"]
    assert metrics["repeated_ids"] == ["E01"]
    assert metrics["precision"] == [0, 3]
    assert metrics["unique_coverage"] == [0, 24]


def test_empty_result_keeps_reference_denominators(tmp_path: Path) -> None:
    result = score(tmp_path, HEADER)
    assert result.returncode == 0, result.stderr
    metrics = json.loads(result.stdout)
    assert metrics["precision"] == [0, 0]
    assert metrics["unique_coverage"] == [0, 24]
    assert metrics["facts"]["kind"] == [0, 32]


@pytest.mark.parametrize("bad_row", ['"unclosed\n', ROW.replace("final", "   ")])
def test_malformed_csv_is_rejected(tmp_path: Path, bad_row: str) -> None:
    result = score(tmp_path, HEADER + bad_row)
    assert result.returncode == 1
    assert "ValueError:" in result.stderr
