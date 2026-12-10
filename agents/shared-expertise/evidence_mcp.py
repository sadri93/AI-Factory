"""Expose evidence reconciliation to Hermes as a single network-free stdio tool."""

import json

from evidence import Locator, Packet, Report, Review, ReviewPlan, reconcile_strict
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, JsonValue

server = FastMCP("AI Factory evidence")


class Bundle(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    plan: ReviewPlan
    packets: list[Packet]
    report: Report
    review: Review
    sources: dict[Locator, str]


@server.tool()
def validate_evidence(bundle: dict[str, JsonValue]) -> dict[str, bool | str]:
    """Check a report against all planned worker packets, original texts and exact review verdicts."""
    try:
        evidence = Bundle.model_validate_json(json.dumps(bundle))
        reconcile_strict(
            evidence.report,
            evidence.plan,
            evidence.packets,
            evidence.review,
            evidence.sources,
        )
    except ValueError as exc:
        return {"valid": False, "message": str(exc)}
    return {
        "valid": True,
        "message": "All supplied packets, excerpts and review verdicts reconcile.",
    }


if __name__ == "__main__":
    server.run(transport="stdio")
