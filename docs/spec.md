# `subproc-sync` Specification (`v0.1.1`)

## 1. Purpose
`subproc-sync` detects cloud and SaaS subprocessors introduced in Terraform/OpenTofu plans and `.tf` HCL files, diffs them against a declared Trust-Center manifest, and validates GDPR Art. 28 DPA customer notice windows before infrastructure changes roll out.

## 2. IaC Subprocessor Detector (`subproc_sync.engine`)
- `detect_plan_subprocessors(plan: dict) -> list[DetectedSubprocessor]`:
  - Inspects Terraform/OpenTofu JSON `configuration.provider_config` and `resource_changes` against `PROVIDER_SUBPROCESSOR_CATALOG`.
  - Extracts provider key, legal entity name, region, and detection source.
- `detect_hcl_subprocessors(hcl_text: str) -> list[DetectedSubprocessor]`:
  - Scans `.tf` `provider "<name>" { ... }` and `required_providers` blocks.

## 3. Trust-Center Diff Sync (`subproc_sync.engine.diff_trust_center`)
- Compares detected `DetectedSubprocessor` records against declared `TrustCenterEntry` items.
- Returns `TrustCenterDiffResult` (`in_sync`, `added`, `removed`, `region_drift`, `sync_digest`).

## 4. GDPR Art. 28 DPA Notice-Window Timer (`subproc_sync.engine.evaluate_dpa_notice_window`)
- Evaluates `effective_at - notified_at >= window_days` (default `30` days) in UTC ISO-8601.
- Returns `DpaNoticeResult` (`compliant`, `status`, `notified_at`, `effective_at`, `elapsed_days`, `window_days`).

## 5. CLI (`subproc-sync`) & MCP Server (`subproc-sync-mcp`)
- CLI subcommands: `detect-plan`, `detect-hcl`, `diff-trust`, `check-notice`, `check-license`.
- MCP `2026-07-28` stdio JSON-RPC 2.0 server (`4 MiB` frame guard) exposing `detect_plan_subprocessors`, `detect_hcl_subprocessors`, `diff_trust_center`, and `evaluate_dpa_notice_window`.
