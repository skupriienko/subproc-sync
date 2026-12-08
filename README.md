# `subproc-sync`

![Version](https://img.shields.io/badge/version-0.1.1-blue)

**A single `terraform apply` adding `datadog` or `openai` creates an undeclared GDPR Art. 28 subprocessor — breaking enterprise DPA notice windows before Legal even sees the PR.**

`subproc-sync` is a zero-dependency Python 3.11+ CLI and MCP server that detects subprocessors from Terraform/OpenTofu plans and `.tf` files, diffs them against your Trust-Center manifest, and enforces DPA objection notice timers in CI.

## Why Teams Hit This in Production

- **Shadow subprocessors ship in infra PRs:** Engineers add a Terraform provider or SaaS integration without updating the public Trust Center.
- **Region drift invalidates EU residency commitments:** A provider's region shifts from `eu-central-1` to `us-east-1` unnoticed.
- **GDPR Art. 28 notice windows get violated:** Rollouts go live before the 30-day customer objection period elapses.

## Verified Examples

### CLI

```bash
subproc-sync check-notice \
  --notified-at 2026-12-01T00:00:00Z \
  --effective-at 2027-01-05T00:00:00Z \
  --window-days 30
```

### Python

```bash
python examples/demo_sync.py
```

## Technical Architecture & Specialist Reference

- **IaC Detector (`subproc_sync.engine`):** Parses Terraform/OpenTofu JSON plans (`provider_config`, `resource_changes`) and HCL `.tf` files against `PROVIDER_SUBPROCESSOR_CATALOG`.
- **Trust-Center Diff (`diff_trust_center`):** Flags `added` (shadow) subprocessors, `removed` entries, and `region_drift`, emitting a deterministic `sync_digest`.
- **DPA Notice Timer (`evaluate_dpa_notice_window`):** Enforces UTC ISO-8601 notice windows (`window_days=30` default).
- **MCP `2026-07-28` Stdio Server (`subproc-sync-mcp`):** Exposes 4 JSON-RPC 2.0 tools with a 4 MiB frame guard.
- **Full Spec:** See [docs/spec.md](docs/spec.md).

## When NOT to Use

- You do not use Terraform/OpenTofu or have no GDPR/DPA subprocessor disclosure obligations.
- Your Trust Center is already driven directly from a live CMDB/procurement approval workflow with IaC policy-as-code gates.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
