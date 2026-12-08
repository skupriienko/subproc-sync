---
name: subproc-sync
description: Detect subprocessors in Terraform/OpenTofu plans, diff against Trust-Center manifests, and evaluate GDPR Art. 28 DPA notice windows.
---

# subproc-sync

Zero-dependency Python 3.11+ gate for IaC subprocessor detection, Trust-Center diffing, and GDPR Art. 28 notice timers.

## CLI Commands

- `subproc-sync detect-plan --plan-json <PATH>`
- `subproc-sync detect-hcl --hcl-file <PATH>`
- `subproc-sync diff-trust --plan-json <PATH> --trust-json <PATH>`
- `subproc-sync check-notice --notified-at <ISO8601> --effective-at <ISO8601> [--window-days <INT>]`
- `subproc-sync check-license [--token <TOKEN>]`

## MCP Server (`subproc-sync-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `detect_plan_subprocessors`, `detect_hcl_subprocessors`, `diff_trust_center`, `evaluate_dpa_notice_window`.
