import json
from pathlib import Path

from mission_engine.contracts import Mission, Termination
from mission_engine.hermes import HermesAgent


def test_adapter_keeps_valid_pages_when_a_batch_is_incomplete(tmp_path: Path) -> None:
    first = "https://tunis.example/erp"
    second = "https://sfax.example/erp"
    third = "https://example.invalid/"
    events = [
        {
            "name": "web_search",
            "arguments": {},
            "output": json.dumps({"data": {"web": [{"url": first}, {"url": second}]}}),
        },
        {
            "name": "web_extract",
            "arguments": {"urls": [first, second, third]},
            "output": json.dumps(
                {
                    "results": [
                        {
                            "url": f"{first}#offer",
                            "content": "Intégration ERP à Tunis.\n──────── [TRUNCATED] ────────\n"
                            "Full text saved to: /tmp/profile/full.txt",
                        },
                        {"url": second, "content": ["invalid"]},
                    ]
                }
            ),
        },
    ]
    (tmp_path / "tools.jsonl").write_text(
        "".join(f"{json.dumps(event)}\n" for event in events), encoding="utf-8"
    )
    (tmp_path / "outcome.json").write_text('{"completed": true, "report": "Rapport"}')

    mission = Mission(name="ERP", objective="Find ERP integrators in Tunisia.")
    result = HermesAgent(tmp_path)._collect(mission, tmp_path, 0)

    assert result.termination == Termination.COMPLETED
    assert [page.requested_url for page in result.sources] == [first, second, third]
    source, malformed, missing = result.sources
    assert source.usable and source.truncated
    assert source.text == "Intégration ERP à Tunis."
    assert str(source.resolved_url) == f"{first}#offer"
    assert malformed.error == "Invalid extraction result for this URL."
    assert missing.error == "No result was returned for this URL."
