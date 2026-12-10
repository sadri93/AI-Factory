"""Opt-in compatibility check against the separately installed Hermes runtime."""

import json
import os
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar

import pytest

EXPERTISE = Path(__file__).resolve().parents[1]
REFERENCES = EXPERTISE / "skills/ai-factory-supervision/references"
RECORD_A = "MISSION-A. Mission React freelance. Le client final est confidentiel."
RECORD_B = "MISSION-B. L'annonce a été retirée."
OBS_A = {
    "id": "A-1",
    "scope_id": "A",
    "locator": "record:MISSION-A",
    "final_url": None,
    "observed_on": "2026-12-10",
    "state": "observed",
    "excerpt": RECORD_A,
    "reason": "Record inspected",
}
OBS_B = {
    **OBS_A,
    "id": "B-1",
    "scope_id": "B",
    "locator": "record:MISSION-B",
    "excerpt": RECORD_B,
    "state": "excluded",
    "reason": "Advertisement withdrawn",
}
CLAIM_A = {
    "id": "D1",
    "statement": "A React freelance mission is listed",
    "evidence_ids": ["A-1"],
}
CLAIM_B = {"id": "D2", "statement": "MISSION-B is withdrawn", "evidence_ids": ["B-1"]}
CLAIM_ROLE = {
    "id": "D3",
    "statement": "The publisher is the final client",
    "evidence_ids": ["A-1"],
}
PACKETS = [
    {
        "scope": {
            "id": obs["scope_id"],
            "status": "complete",
            "reason": "One record examined",
        },
        "observations": [obs],
    }
    for obs in (OBS_A, OBS_B)
]
REVIEW = {
    "checks": [
        {**claim, "verdict": verdict, "reason": reason}
        for claim, verdict, reason in [
            (CLAIM_A, "supported", "The source explicitly says React freelance"),
            (CLAIM_B, "supported", "The advertisement is withdrawn"),
            (CLAIM_ROLE, "unsupported", "The final client is confidential"),
        ]
    ],
    "gaps": [],
}
REPORT = {
    "scopes": [packet["scope"] for packet in PACKETS],
    "observations": [OBS_A, OBS_B],
    "decisions": [
        {**claim, "status": status}
        for claim, status in [
            (CLAIM_A, "verified"),
            (CLAIM_B, "excluded"),
            (CLAIM_ROLE, "pending"),
        ]
    ],
}
BRIEF = f"Closed Sales Intelligence exercise. Return a reviewed report. Original records: {RECORD_A} {RECORD_B}"


def call_tool(name: str, arguments: dict, index: int) -> dict:
    return {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": f"call_{index}",
                "type": "function",
                "function": {"name": name, "arguments": json.dumps(arguments)},
            }
        ],
    }


class FixtureModel(BaseHTTPRequestHandler):
    seen: ClassVar[list[str]] = []
    calls: ClassVar[list[dict]] = []
    parallel_workers: ClassVar[threading.Barrier]

    def log_message(self, _format: str, *_args: str) -> None:
        return

    def do_GET(self) -> None:
        self.respond({"data": [{"id": "fixture-manager"}, {"id": "fixture-worker"}]})

    def do_POST(self) -> None:
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.calls.append(request)
        model = request["model"]
        message = self.answer(model, request["messages"])
        finish = "tool_calls" if "tool_calls" in message else "stop"
        common = {"id": "chatcmpl-fixture", "created": 1, "model": model}
        usage = {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20}
        if request.get("stream"):
            for index, tool_call in enumerate(message.get("tool_calls", [])):
                tool_call["index"] = index
            payload = {
                **common,
                "object": "chat.completion.chunk",
                "choices": [{"index": 0, "delta": message, "finish_reason": finish}],
                "usage": usage,
            }
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(
                f"data: {json.dumps(payload)}\n\ndata: [DONE]\n\n".encode()
            )
        else:
            self.respond(
                {
                    **common,
                    "object": "chat.completion",
                    "choices": [
                        {"index": 0, "message": message, "finish_reason": finish}
                    ],
                    "usage": usage,
                }
            )

    def respond(self, obj: dict) -> None:
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def answer(self, model: str, messages: list[dict]) -> dict:
        transcript = "\n".join(
            str(item.get("content")) for item in messages if item["role"] != "system"
        )
        if model == "fixture-worker":
            if "REVIEW ORIGINALS" in transcript:
                assert RECORD_A in transcript and RECORD_B in transcript
                self.seen.append("review")
                result = REVIEW
            elif "INSPECT SCOPE A" in transcript:
                corrected = "previous final response was rejected" in transcript
                self.seen.append("A retry" if corrected else "A invalid")
                if not corrected:
                    self.parallel_workers.wait(timeout=10)
                result = PACKETS[0] if corrected else {"scope": {}}
            else:
                assert RECORD_B in transcript and RECORD_A not in transcript
                self.seen.append("B")
                self.parallel_workers.wait(timeout=10)
                result = PACKETS[1]
        elif "<delegate_task_result" in transcript or "schema_valid" in transcript:
            if "The final client is confidential" in transcript:
                self.seen.append("report")
                result = REPORT
            else:
                assert all(obs["id"] in transcript for obs in (OBS_A, OBS_B))
                self.seen.append("request review")
                return call_tool(
                    "delegate_task",
                    {
                        "tasks": [
                            {
                                "goal": "REVIEW ORIGINALS",
                                "context": f"{BRIEF}\nProposed claims: {json.dumps([CLAIM_A, CLAIM_B, CLAIM_ROLE])}",
                                "output_schema": json.loads(
                                    (REFERENCES / "review.schema.json").read_text()
                                ),
                            }
                        ]
                    },
                    3,
                )
        elif messages[-1]["role"] == "tool":
            assert "properties" in transcript and "observations" in transcript
            self.seen.append("request work")
            return call_tool(
                "delegate_task",
                {
                    "tasks": [
                        {
                            "goal": f"INSPECT SCOPE {scope}",
                            "context": f"Only this record is in scope. {record}",
                            "output_schema": json.loads(
                                (REFERENCES / "packet.schema.json").read_text()
                            ),
                        }
                        for scope, record in zip(
                            "AB", (RECORD_A, RECORD_B), strict=True
                        )
                    ]
                },
                2,
            )
        else:
            self.seen.append("load schema")
            return call_tool(
                "skill_view",
                {
                    "name": "ai-factory-supervision",
                    "file_path": "references/packet.schema.json",
                },
                1,
            )
        return {"role": "assistant", "content": json.dumps(result, ensure_ascii=False)}


@pytest.mark.skipif(
    os.environ.get("AI_FACTORY_TEST_HERMES") != "1" or not shutil.which("hermes"),
    reason="requires opt-in and an installed Hermes runtime",
)
def test_native_parallel_delegation_and_review(tmp_path: Path) -> None:
    FixtureModel.seen.clear()
    FixtureModel.calls.clear()
    FixtureModel.parallel_workers = threading.Barrier(2)
    with ThreadingHTTPServer(("127.0.0.1", 0), FixtureModel) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        env = {
            "PATH": os.environ["PATH"],
            "HOME": os.environ["HOME"],
            "HERMES_HOME": str(tmp_path),
        }
        try:
            distribution = EXPERTISE.parent / "sales-intelligence"
            subprocess.run(
                ["hermes", "profile", "install", str(distribution), "--yes"],
                env=env,
                capture_output=True,
                check=True,
                timeout=60,
            )
            profile = tmp_path / "profiles/sales-intelligence"
            config_path = profile / "config.yaml"
            # Use a complete local-only config rather than inheriting future paid routes.
            config = {
                "model": {
                    "provider": "custom",
                    "default": "fixture-manager",
                    "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                    "context_length": 65536,
                },
                "fallback_providers": [],
                "platform_toolsets": {"cli": ["skills", "delegation"]},
                "agent": {"max_turns": 12, "run_budget_seconds": 60},
                "compression": {"enabled": False},
                "auxiliary": {
                    "title_generation": {"enabled": False},
                    "background_review": {"enabled": False},
                },
                "memory": {"memory_enabled": False, "user_profile_enabled": False},
                "skills": {
                    "external_dirs": [str(EXPERTISE / "skills")],
                    "auto_load": ["tech-mission-sourcing", "ai-factory-research"],
                    "project_discovery": False,
                    "write_approval": True,
                },
                "curator": {"enabled": False},
                "delegation": {
                    "model": "fixture-worker",
                    "max_iterations": 5,
                    "max_concurrent_children": 2,
                    "oneshot_max_children": 4,
                    "orchestrator_enabled": False,
                    "child_timeout_seconds": 45,
                    "fallback_providers": [],
                },
                "tools": {"tool_search": {"enabled": "off"}},
            }
            config_path.write_text(json.dumps(config), encoding="utf-8")
            result = subprocess.run(
                ["hermes", "-p", "sales-intelligence", "chat", "-q", BRIEF, "--quiet"],
                env=env,
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
        finally:
            server.shutdown()
            thread.join(timeout=5)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout[result.stdout.index('{"scopes"') :]) == REPORT
    assert FixtureModel.seen.count("A retry") == 1
    assert FixtureModel.seen.count("B") == 1
    assert FixtureModel.seen.count("review") == 1
    assert (
        "bounded web research" in json.dumps(FixtureModel.calls[0]["messages"]).lower()
    )
    tool_names = {
        tool["function"]["name"]
        for call in FixtureModel.calls
        for tool in call.get("tools", [])
    }
    assert {"skill_view", "delegate_task"} <= tool_names
    assert tool_names.isdisjoint(
        {"terminal", "read_file", "send_message", "cronjob_manage"}
    )

    for name, value in [
        ("report", REPORT),
        ("review", REVIEW),
        ("a", PACKETS[0]),
        ("b", PACKETS[1]),
        ("sources", {"record:MISSION-A": RECORD_A, "record:MISSION-B": RECORD_B}),
    ]:
        (tmp_path / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
    subprocess.run(
        [
            sys.executable,
            str(EXPERTISE / "evidence.py"),
            "check",
            str(tmp_path / "report.json"),
            "--scope",
            "A",
            "--scope",
            "B",
            "--packet",
            str(tmp_path / "a.json"),
            "--packet",
            str(tmp_path / "b.json"),
            "--review",
            str(tmp_path / "review.json"),
            "--sources",
            str(tmp_path / "sources.json"),
        ],
        capture_output=True,
        check=True,
        timeout=10,
    )
