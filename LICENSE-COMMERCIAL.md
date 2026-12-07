# Commercial License & Community Grant (`LICENSE-COMMERCIAL.md`)

**Copyright (c) 2026 Serhii Kupriienko (`subprocessor-iac-trust-sync`). All rights reserved.**

This repository operates under an **Open-Core Dual-Contour Model** combining an open-source core (**`Apache-2.0`**, [`LICENSE`](LICENSE)) with a commercial **Common Paper Software License Agreement (Version 1.0)** Cover Page for enterprise GRC and multi-tenant SaaS deployments.

## 1. Permanently Open-Source Core (`Apache-2.0`)

The following components remain permanently free and open-source under the **Apache License, Version 2.0**:
- Local CLI (`subprocessor-iac-trust-sync`) for Terraform/OpenTofu subprocessor detection, GDPR Art. 28 notice-window evaluation, and Trust-Center diff syncing.
- Pure-Python 3.11+ stdlib engine (`subprocessor_iac_trust_sync.engine`).
- Local MCP stdio server (`subprocessor-iac-trust-sync-mcp`).

## 2. Commercial Enterprise Tier (`$199.00/mo` per Workspace)

A commercial license (`SUBPROCESSOR_SYNC_LICENSE` token with `SUBPROCESSOR_SYNC_ENFORCE_LICENSE=1`) is required for:
1. Organizations with **200+ employees** or **`>= $10M USD`** annual gross revenue running production CI/CD subprocessor gating across multi-account IaC pipelines.
2. Multi-tenant hosted SaaS or Trust-Center platforms embedding `subprocessor-iac-trust-sync` for third-party organizations.

## 3. Community Seed Grant (`$0/mo`, `< 200` Employees)

Organizations with fewer than 200 employees and less than $10M USD annual gross revenue may self-host for internal GDPR Art. 28 compliance at no cost (`SUBPROCESSOR_SYNC_ENFORCE_LICENSE=0`).
