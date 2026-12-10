"""Score a Hermes CSV against the independent, annotated reference lot."""

import argparse
import csv
import io
import json
from collections import Counter
from pathlib import Path

FIELDS = ("id", "kind", "canonical", "finance", "publisher_role", "contact_relation")
VERIFIED = {"freelance", "recruitment", "signal"}


def read_records(text: str) -> list[dict[str, str]]:
    lines = text.strip().splitlines()
    if lines and lines[0].startswith("```") and lines[-1] == "```":
        lines = lines[1:-1]
    reader = csv.DictReader(io.StringIO("\n".join(lines)), strict=True)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("Unexpected CSV header")
    records = []
    try:
        for row in reader:
            if None in row or not all(
                value and value.strip() for value in row.values()
            ):
                raise ValueError("Incomplete or malformed CSV row")
            records.append({field: value.strip() for field, value in row.items()})
    except csv.Error as exc:
        raise ValueError("Malformed CSV") from exc
    return records


def score(
    reference: list[dict[str, str]], actual: list[dict[str, str]]
) -> dict[str, object]:
    expected = {row["id"]: row for row in reference}
    if not expected or len(expected) != len(reference):
        raise ValueError("Reference must contain unique IDs and at least one row")
    occurrences = Counter(row["id"] for row in actual)
    answers = {row["id"]: row for row in actual if occurrences[row["id"]] == 1}
    include = [row for row in actual if row["kind"] in VERIFIED]
    retained = [row for row in expected.values() if row["kind"] in VERIFIED]
    relevant = [
        row
        for row in include
        if row["id"] in answers
        and expected.get(row["id"], {}).get("kind") == row["kind"]
    ]
    expected_groups = {row["canonical"] for row in retained}
    matched_groups = {expected[row["id"]]["canonical"] for row in relevant}
    duplicates = [row for row in retained if row["canonical"] != row["id"]]
    scores = {
        field: [
            sum(
                answers.get(case_id, {}).get(field) == row[field]
                for case_id, row in expected.items()
            ),
            len(expected),
        ]
        for field in FIELDS[1:]
    }
    finance_retention = {}
    for status in sorted(
        {row["finance"] for row in retained if row["kind"] == "freelance"}
    ):
        candidates = {
            row["canonical"]
            for row in retained
            if row["kind"] == "freelance" and row["finance"] == status
        }
        finance_retention[status] = [len(candidates & matched_groups), len(candidates)]
    return {
        "rows": len(actual),
        "matching_rows": len(expected.keys() & answers.keys()),
        "unknown_ids": sorted(occurrences.keys() - expected.keys()),
        "repeated_ids": sorted(
            case_id for case_id, count in occurrences.items() if count > 1
        ),
        "precision": [len(relevant), len(include)],
        "unique_coverage": [len(matched_groups), len(expected_groups)],
        "false_positive_rows": len(include) - len(relevant),
        "unmerged_duplicates": sum(
            answers.get(row["id"], {}).get("canonical") != row["canonical"]
            for row in duplicates
        ),
        "facts": scores,
        "freelance_retention_by_rate": finance_retention,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="CSV produced by a Hermes run")
    args = parser.parse_args()
    reference = Path(__file__).with_name("reference.csv")
    result = score(
        read_records(reference.read_text()), read_records(args.output.read_text())
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
