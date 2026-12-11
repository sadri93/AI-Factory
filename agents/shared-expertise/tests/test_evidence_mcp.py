import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SCRIPT = Path(__file__).resolve().parents[1] / "evidence_mcp.py"


@pytest.mark.asyncio
async def test_stdio_tool_checks_actual_json_dates() -> None:
    source = "Mission React. Le client final reste inconnu."
    scope = {"id": "A", "status": "complete", "reason": "Original supplied"}
    observation = {
        "id": "A-1",
        "scope_id": "A",
        "locator": "record:1",
        "final_url": None,
        "observed_on": "2026-12-10",
        "state": "observed",
        "excerpt": source,
        "reason": "Exact source text",
    }
    claim = {
        "id": "D1",
        "statement": "A React mission is listed",
        "evidence_ids": ["A-1"],
    }
    bundle = {
        "plan": {"packets": [{"id": "A", "locators": ["record:1"]}]},
        "packets": [{"scope": scope, "observations": [observation]}],
        "report": {
            "scopes": [scope],
            "observations": [observation],
            "decisions": [{**claim, "status": "verified"}],
        },
        "review": {
            "checks": [{**claim, "verdict": "supported", "reason": "Original read"}],
            "gaps": [],
        },
        "sources": {"record:1": source},
    }
    parameters = StdioServerParameters(command=sys.executable, args=[str(SCRIPT)])
    async with (
        stdio_client(parameters) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = await session.list_tools()
        assert [tool.name for tool in tools.tools] == ["validate_evidence"]
        good = await session.call_tool("validate_evidence", {"bundle": bundle})
        bad = await session.call_tool(
            "validate_evidence", {"bundle": {**bundle, "packets": []}}
        )
        wrapped = await session.call_tool(
            "validate_evidence",
            {
                "bundle": {
                    **bundle,
                    "packets": [
                        {
                            "packet": bundle["packets"][0],
                            "decisions": bundle["report"]["decisions"],
                        }
                    ],
                }
            },
        )
    assert good.structuredContent and good.structuredContent["valid"] is True
    assert bad.structuredContent and bad.structuredContent["valid"] is False
    assert "Packet scopes mismatch" in bad.structuredContent["message"]
    assert wrapped.structuredContent and wrapped.structuredContent["valid"] is False
    assert "packets.0.packet" in wrapped.structuredContent["message"]
