"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for subprocessor-iac-trust-sync."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .engine import (
    detect_hcl_subprocessors,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)
from .models import DetectedSubprocessor, TrustCenterEntry

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_FRAME_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "detect_plan_subprocessors",
        "description": "Detect cloud/SaaS subprocessors from a Terraform/OpenTofu JSON plan.",
        "inputSchema": {
            "type": "object",
            "properties": {"plan": {"type": "object"}},
            "required": ["plan"],
        },
    },
    {
        "name": "detect_hcl_subprocessors",
        "description": "Detect cloud/SaaS subprocessors from Terraform/OpenTofu HCL text.",
        "inputSchema": {
            "type": "object",
            "properties": {"hcl_text": {"type": "string"}},
            "required": ["hcl_text"],
        },
    },
    {
        "name": "diff_trust_center",
        "description": "Diff detected IaC subprocessors against declared Trust-Center entries.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "detected": {"type": "array", "items": {"type": "object"}},
                "declared": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["detected", "declared"],
        },
    },
    {
        "name": "evaluate_dpa_notice_window",
        "description": "Evaluate GDPR Art. 28 DPA subprocessor objection notice window.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "notified_at": {"type": "string"},
                "effective_at": {"type": "string"},
                "window_days": {"type": "integer"},
            },
            "required": ["notified_at", "effective_at"],
        },
    },
]


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "detect_plan_subprocessors":
        plan = args.get("plan")
        if not isinstance(plan, dict):
            raise ValueError("'plan' must be an object")
        items = [d.to_dict() for d in detect_plan_subprocessors(plan)]
        return {"subprocessors": items, "count": len(items)}

    if name == "detect_hcl_subprocessors":
        items = [d.to_dict() for d in detect_hcl_subprocessors(str(args["hcl_text"]))]
        return {"subprocessors": items, "count": len(items)}

    if name == "diff_trust_center":
        raw_det = args.get("detected")
        raw_dec = args.get("declared")
        if not isinstance(raw_det, list) or not isinstance(raw_dec, list):
            raise ValueError("'detected' and 'declared' must be arrays")
        detected = [
            DetectedSubprocessor(
                provider=str(x["provider"]),
                legal_name=str(x.get("legal_name", "")),
                region=str(x.get("region", "")),
                source=str(x.get("source", "mcp")),
            )
            for x in raw_det
        ]
        declared = [
            TrustCenterEntry(
                provider=str(x["provider"]),
                legal_name=str(x.get("legal_name", "")),
                region=str(x.get("region", "")),
            )
            for x in raw_dec
        ]
        return diff_trust_center(detected, declared).to_dict()

    if name == "evaluate_dpa_notice_window":
        return evaluate_dpa_notice_window(
            notified_at=str(args["notified_at"]),
            effective_at=str(args["effective_at"]),
            window_days=int(args.get("window_days", 30)),
        ).to_dict()

    raise KeyError(f"Unknown tool: {name}")


def handle_request(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line."""
    if len(raw_line.encode("utf-8")) > MAX_FRAME_BYTES:
        return _jsonrpc_error(None, -32000, "Frame exceeds 4 MiB limit")

    try:
        msg = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "subprocessor-iac-trust-sync-mcp",
                    "version": __version__,
                },
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict) or "name" not in params:
            return _jsonrpc_error(req_id, -32602, "Missing tool name")
        tool_name = str(params["name"])
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Tool arguments must be an object")
        try:
            payload = _call_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, f"Invalid arguments: {exc}")
        return _jsonrpc_result(
            req_id,
            {
                "content": [{"type": "text", "text": json.dumps(payload)}],
                "structuredContent": payload,
                "isError": False,
            },
        )

    if req_id is None:
        return None
    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run MCP 2026-07-28 stdio loop until EOF."""
    while True:
        line = stdin.readline(MAX_FRAME_BYTES + 2)
        if not line:
            break
        stripped = line.rstrip("\r\n")
        if not stripped:
            continue
        response = handle_request(stripped)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0


def main() -> int:
    """Entrypoint for subprocessor-iac-trust-sync-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
