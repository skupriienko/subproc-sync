"""Integration tests for CLI subcommands and MCP 2026-07-28 stdio server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from subprocessor_iac_trust_sync.cli import main as cli_main
from subprocessor_iac_trust_sync.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio


def test_integration_cli_end_to_end(tmp_path: Path) -> None:
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(
        json.dumps(
            {
                "configuration": {
                    "provider_config": {
                        "aws": {
                            "name": "aws",
                            "expressions": {"region": {"constant_value": "eu-central-1"}},
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    trust_path = tmp_path / "trust.json"
    trust_path.write_text(
        json.dumps(
            [
                {
                    "provider": "aws",
                    "legal_name": "Amazon Web Services, Inc.",
                    "region": "eu-central-1",
                }
            ]
        ),
        encoding="utf-8",
    )
    assert cli_main(["detect-plan", "--plan-json", str(plan_path)]) == 0
    assert (
        cli_main(["diff-trust", "--plan-json", str(plan_path), "--trust-json", str(trust_path)])
        == 0
    )
    assert (
        cli_main(
            [
                "check-notice",
                "--notified-at",
                "2026-12-01T00:00:00Z",
                "--effective-at",
                "2027-01-05T00:00:00Z",
            ]
        )
        == 0
    )
    assert cli_main(["check-license"]) == 0


def test_integration_mcp_stdio_session() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "detect_hcl_subprocessors",
                "arguments": {"hcl_text": 'provider "aws" { region = "eu-central-1" }'},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "evaluate_dpa_notice_window",
                "arguments": {
                    "notified_at": "2026-12-01T00:00:00Z",
                    "effective_at": "2026-12-10T00:00:00Z",
                    "window_days": 30,
                },
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 5
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert lines[1]["result"] == {}
    assert len(lines[2]["result"]["tools"]) >= 4
    assert lines[3]["result"]["structuredContent"]["count"] == 1
    assert lines[4]["result"]["structuredContent"]["compliant"] is False
