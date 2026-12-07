---
name: subprocessor-iac-trust-sync
description: Detect subprocessors in Terraform/OpenTofu plans, diff against Trust-Center manifests, and evaluate GDPR Art. 28 DPA notice windows.
---

# subprocessor-iac-trust-sync

Zero-dependency Python 3.11+ gate for IaC subprocessor detection, Trust-Center diffing, and GDPR Art. 28 notice timers.

## CLI Commands

- `subprocessor-iac-trust-sync detect-plan --plan-json <PATH>`
- `subprocessor-iac-trust-sync detect-hcl --hcl-file <PATH>`
- `subprocessor-iac-trust-sync diff-trust --plan-json <PATH> --trust-json <PATH>`
- `subprocessor-iac-trust-sync check-notice --notified-at <ISO8601> --effective-at <ISO8601> [--window-days <INT>]`
- `subprocessor-iac-trust-sync check-license [--token <TOKEN>]`

## MCP Server (`subprocessor-iac-trust-sync-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `detect_plan_subprocessors`, `detect_hcl_subprocessors`, `diff_trust_center`, `evaluate_dpa_notice_window`.
