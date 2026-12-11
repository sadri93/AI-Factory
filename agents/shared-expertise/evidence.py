"""Check scope, evidence handoffs and review binding in exported Hermes reports."""

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Annotated, Literal, Self
from urllib.parse import urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    TypeAdapter,
    model_validator,
)

Identifier = Annotated[
    str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
]
Reason = Annotated[str, StringConstraints(min_length=1, max_length=160)]
Excerpt = Annotated[str, StringConstraints(min_length=1, max_length=240)]
Statement = Annotated[str, StringConstraints(min_length=1, max_length=320)]
WebUrl = Annotated[str, StringConstraints(pattern=r"^https?://", max_length=2048)]
Locator = Annotated[
    str,
    StringConstraints(pattern=r"^(https?://|record:[A-Za-z0-9_-]+$)", max_length=2048),
]
REFERENCES = Path(__file__).parent / "skills/ai-factory-supervision/references"


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Scope(Record):
    id: Identifier
    status: Literal["complete", "partial", "blocked"]
    reason: Reason


class Observation(Record):
    id: Identifier
    scope_id: Identifier
    locator: Locator
    final_url: WebUrl | None
    observed_on: date
    state: Literal["observed", "pending", "excluded"]
    excerpt: Excerpt | None
    reason: Reason

    @model_validator(mode="after")
    def check_origin(self) -> Self:
        if not self.id.startswith(f"{self.scope_id}-"):
            raise ValueError(
                f"{self.id}: observation ID must start with its scope ID and '-'"
            )
        if self.state == "observed" and not (self.excerpt or "").strip():
            raise ValueError(
                f"{self.id}: observed evidence requires a verbatim excerpt"
            )
        if self.locator.startswith("record:") and self.final_url is not None:
            raise ValueError(f"{self.id}: a closed record cannot redirect")
        urls = [
            urlsplit(value)
            for value in (self.locator, self.final_url)
            if value and not value.startswith("record:")
        ]
        if any(not entry.hostname or entry.username is not None for entry in urls):
            raise ValueError(
                f"{self.id}: source URL must have a host and no user information"
            )
        return self


class Packet(Record):
    scope: Scope
    observations: Annotated[list[Observation], Field(max_length=16)]

    @model_validator(mode="after")
    def check_scope(self) -> Self:
        observations = unique_index(self.observations)
        if any(item.scope_id != self.scope.id for item in observations.values()):
            raise ValueError(
                f"{self.scope.id}: packet contains an observation from another scope"
            )
        return self


class Claim(Record):
    id: Identifier
    statement: Statement
    evidence_ids: Annotated[list[Identifier], Field(min_length=1)]


class Decision(Claim):
    status: Literal["verified", "pending", "excluded"]


class Check(Claim):
    verdict: Literal["supported", "unsupported", "unavailable"]
    reason: Reason


class Review(Record):
    checks: list[Check]
    gaps: list[Reason]


class Report(Record):
    scopes: Annotated[list[Scope], Field(min_length=1)]
    observations: list[Observation]
    decisions: list[Decision]


class ExpectedPacket(Record):
    id: Identifier
    locators: list[Locator] = Field(default_factory=list)


class ReviewPlan(Record):
    packets: Annotated[list[ExpectedPacket], Field(min_length=1)]


def unique_index[T: (Scope, Observation, Decision, Check, ExpectedPacket)](
    items: list[T],
) -> dict[str, T]:
    indexed = {}
    for item in items:
        if item.id in indexed:
            raise ValueError(f"Duplicate ID: {item.id}")
        indexed[item.id] = item
    return indexed


def reconcile_strict(
    report: Report,
    plan: ReviewPlan,
    packets: list[Packet],
    review: Review,
    sources: dict[str, str],
) -> None:
    expected = unique_index(plan.packets)
    received = unique_index([packet.scope for packet in packets])
    if expected.keys() != received.keys():
        raise ValueError(
            f"Packet scopes mismatch: missing {sorted(expected.keys() - received.keys())}, "
            f"unexpected {sorted(received.keys() - expected.keys())}"
        )
    for packet in packets:
        planned = set(expected[packet.scope.id].locators)
        locators = {observation.locator for observation in packet.observations}
        if planned and planned != locators:
            raise ValueError(
                f"{packet.scope.id}: expected source locators do not match packet"
            )
    extra = {item.id for item in report.observations} - {
        item.id for packet in packets for item in packet.observations
    }
    if extra:
        raise ValueError(f"Observations without worker packets: {sorted(extra)}")
    for scope in report.scopes:
        original = received.get(scope.id)
        if original and original.status != "complete" and scope.status == "complete":
            raise ValueError(f"{scope.id}: incomplete worker scope was promoted")
    checks = unique_index(review.checks)
    decisions = unique_index(report.decisions)
    if checks.keys() != decisions.keys():
        raise ValueError("Report decisions do not match the reviewed decisions")
    for decision in decisions.values():
        check = checks[decision.id]
        if (
            check.statement != decision.statement
            or check.evidence_ids != decision.evidence_ids
        ):
            raise ValueError(f"{decision.id}: decision changed after review")
    reconcile(report, set(expected), packets, review, sources)


def reconcile(
    report: Report,
    expected_scopes: set[str],
    packets: list[Packet],
    review: Review | None,
    sources: dict[str, str] | None = None,
) -> None:
    scopes = unique_index(report.scopes)
    observations = unique_index(report.observations)
    decisions = unique_index(report.decisions)
    if scopes.keys() != expected_scopes:
        raise ValueError(
            f"Scope mismatch: missing {sorted(expected_scopes - scopes.keys())}, "
            f"unexpected {sorted(scopes.keys() - expected_scopes)}"
        )
    for observation in observations.values():
        if observation.scope_id not in scopes:
            raise ValueError(f"{observation.id}: unknown scope {observation.scope_id}")
        if sources is not None and observation.state == "observed":
            source = sources.get(observation.final_url or observation.locator)
            if (
                source is None
                or observation.excerpt is None
                or observation.excerpt not in source
            ):
                raise ValueError(
                    f"{observation.id}: excerpt missing from the original source bundle"
                )
    packet_observations = unique_index(
        [observation for packet in packets for observation in packet.observations]
    )
    for packet in packets:
        if packet.scope.id not in scopes:
            raise ValueError(f"{packet.scope.id}: unexpected packet scope")
    for item_id, observation in packet_observations.items():
        if observations.get(item_id) != observation:
            raise ValueError(
                f"{item_id}: observation lost or changed during the handoff"
            )

    checks = unique_index(review.checks) if review is not None else {}
    used_ids: set[str] = set()
    for decision in decisions.values():
        evidence_ids = set(decision.evidence_ids)
        if len(evidence_ids) != len(decision.evidence_ids):
            raise ValueError(f"{decision.id}: repeated observation reference")
        if unknown := evidence_ids - observations.keys():
            raise ValueError(f"{decision.id}: unknown observations {sorted(unknown)}")
        used_ids.update(evidence_ids)
        if decision.status != "verified":
            continue
        if any(observations[item_id].state != "observed" for item_id in evidence_ids):
            raise ValueError(
                f"{decision.id}: verified decision relies on pending or excluded evidence"
            )
        if review is not None:
            check = checks.get(decision.id)
            if (
                check is None
                or check.verdict != "supported"
                or check.statement != decision.statement
                or check.evidence_ids != decision.evidence_ids
            ):
                raise ValueError(
                    f"{decision.id}: exact verified claim lacks an independent supported verdict"
                )
    if unused := observations.keys() - used_ids:
        raise ValueError(f"Observations missing a decision: {sorted(unused)}")


def export_schemas() -> None:
    for name, model in (("packet", Packet), ("review", Review), ("report", Report)):
        path = REFERENCES / f"{name}.schema.json"
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2) + "\n", encoding="utf-8"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("export-schemas")
    check = commands.add_parser("check")
    check.add_argument("report", type=Path)
    check.add_argument(
        "--scope", action="append", required=True, help="Planned scope ID, repeatable"
    )
    check.add_argument("--packet", type=Path, action="append", default=[])
    check.add_argument(
        "--review",
        type=Path,
        help="Require a supported review for every verified claim",
    )
    check.add_argument(
        "--sources",
        type=Path,
        help="JSON object mapping original locators to source text",
    )
    check.add_argument(
        "--strict-plan",
        type=Path,
        help="Require every planned packet, source and review check",
    )
    args = parser.parse_args()
    if args.command == "export-schemas":
        export_schemas()
        return
    try:
        report = Report.model_validate_json(args.report.read_bytes())
        packets = [
            Packet.model_validate_json(path.read_bytes()) for path in args.packet
        ]
        review = (
            Review.model_validate_json(args.review.read_bytes())
            if args.review
            else None
        )
        sources = (
            TypeAdapter(dict[Locator, str]).validate_json(
                args.sources.read_bytes(), strict=True
            )
            if args.sources
            else None
        )
        if args.strict_plan:
            if review is None or sources is None:
                raise ValueError("Strict verification requires --review and --sources")
            plan = ReviewPlan.model_validate_json(args.strict_plan.read_bytes())
            if {packet.id for packet in plan.packets} != set(args.scope):
                raise ValueError("Planned packet scopes do not match --scope")
            reconcile_strict(report, plan, packets, review, sources)
        else:
            reconcile(report, set(args.scope), packets, review, sources)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Report check failed: {exc}\n")
    print(
        f"Checked {len(report.scopes)} scopes, {len(report.observations)} observations, "
        f"{len(report.decisions)} decisions and {len(packets)} worker packets."
        + (" Independent review binding checked." if review is not None else "")
    )


if __name__ == "__main__":
    main()
