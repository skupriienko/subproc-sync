"""Fuzz tests for malformed IaC plans, HCL text, and MCP frames."""

from __future__ import annotations

import json

from subprocessor_iac_trust_sync import detect_hcl_subprocessors, detect_plan_subprocessors
from subprocessor_iac_trust_sync.mcp_server import MAX_FRAME_BYTES, handle_request


def test_fuzz_empty_and_malformed_plans_never_crash() -> None:
    plans: tuple[dict[str, object], ...] = (
        {},
        {"configuration": None, "resource_changes": "bad"},
        {"resource_changes": [{}]},
    )
    for plan in plans:
        res = detect_plan_subprocessors(plan)  # type: ignore[arg-type]
        assert isinstance(res, list)


def test_fuzz_arbitrary_hcl_text_never_crashes() -> None:
    for text in ("", "   ", "locals { x = 1 }", 'provider "unknown_x" {}'):
        res = detect_hcl_subprocessors(text)
        assert isinstance(res, list)


def test_fuzz_mcp_frame_guard_and_bad_json() -> None:
    oversized = "s" * (MAX_FRAME_BYTES + 1)
    err = handle_request(oversized)
    assert err is not None
    assert err["error"]["code"] == -32000

    bad = handle_request("{bad")
    assert bad is not None
    assert bad["error"]["code"] == -32700

    bad_rpc = handle_request(json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping"}))
    assert bad_rpc is not None
    assert bad_rpc["error"]["code"] == -32600
