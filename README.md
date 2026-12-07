# subprocessor-iac-trust-sync

Deterministic **Terraform/OpenTofu Plan & Provider Subprocessor Detector, GDPR Art. 28 DPA Notice-Window Timer, & Trust-Center Diff Sync**:
- **IaC Subprocessor Detector**: Parses Terraform/OpenTofu JSON plans (`provider_config`, `resource_changes`) and HCL `.tf` snippets to identify cloud/SaaS subprocessors and deployment regions.
- **Trust-Center Diff Sync**: Detects shadow/undeclared subprocessors, removed subprocessors, and region drift between IaC and a Trust-Center JSON manifest.
- **GDPR Art. 28 DPA Notice-Window Timer**: Evaluates 30-day (or custom) DPA objection notice windows between notification and effective rollout timestamps.
- **MCP 2026-07-28 Stdio Server**: `subprocessor-iac-trust-sync-mcp` exposing 4 JSON-RPC 2.0 tools with a 4 MiB frame guard.

## Quick Start

```bash
PYTHONPATH=src python -m subprocessor_iac_trust_sync.cli check-notice \
  --notified-at 2026-12-01T00:00:00Z --effective-at 2027-01-05T00:00:00Z --window-days 30

PYTHONPATH=src pytest -W error
```
