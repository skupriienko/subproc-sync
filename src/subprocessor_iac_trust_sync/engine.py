"""Core Terraform/OpenTofu subprocessor detector, Trust-Center diff, & DPA notice timer."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Any

from .models import (
    DetectedSubprocessor,
    DpaNoticeResult,
    TrustCenterDiffResult,
    TrustCenterEntry,
)

PROVIDER_SUBPROCESSOR_CATALOG: dict[str, str] = {
    "aws": "Amazon Web Services, Inc.",
    "google": "Google LLC",
    "google-beta": "Google LLC",
    "azurerm": "Microsoft Corporation",
    "azuread": "Microsoft Corporation",
    "datadog": "Datadog, Inc.",
    "snowflake": "Snowflake Inc.",
    "cloudflare": "Cloudflare, Inc.",
    "stripe": "Stripe, Inc.",
    "mongodbatlas": "MongoDB, Inc.",
    "pagerduty": "PagerDuty, Inc.",
    "sentry": "Functional Software, Inc. (Sentry)",
    "github": "GitHub, Inc.",
    "fastly": "Fastly, Inc.",
    "okta": "Okta, Inc.",
}

_HCL_PROVIDER_RE = re.compile(r'provider\s+"([a-zA-Z0-9_-]+)"\s*\{([^}]*)\}', re.DOTALL)
_HCL_RESOURCE_RE = re.compile(r'resource\s+"([a-zA-Z0-9_-]+)"\s+"[^"]+"')
_HCL_REGION_RE = re.compile(r'(?:region|location)\s*=\s*"([^"]+)"')


def _normalize_provider(raw: str) -> str:
    cleaned = raw.strip().lower()
    if "/" in cleaned:
        cleaned = cleaned.rsplit("/", 1)[-1]
    return cleaned


def _legal_name_for(provider: str) -> str:
    return PROVIDER_SUBPROCESSOR_CATALOG.get(provider, f"Unknown Provider ({provider})")


def detect_plan_subprocessors(plan: dict[str, Any]) -> list[DetectedSubprocessor]:
    """Detect cloud/SaaS subprocessors from a Terraform/OpenTofu JSON plan."""
    found: dict[tuple[str, str], DetectedSubprocessor] = {}

    cfg = plan.get("configuration")
    if isinstance(cfg, dict):
        prov_cfg = cfg.get("provider_config")
        if isinstance(prov_cfg, dict):
            for key, body in prov_cfg.items():
                raw_name = str(body.get("name", key)) if isinstance(body, dict) else key
                name = _normalize_provider(raw_name)
                region = ""
                if isinstance(body, dict):
                    exprs = body.get("expressions")
                    if isinstance(exprs, dict):
                        for rkey in ("region", "location"):
                            rval = exprs.get(rkey)
                            if isinstance(rval, dict) and "constant_value" in rval:
                                region = str(rval["constant_value"]).strip()
                                break
                found[(name, region)] = DetectedSubprocessor(
                    provider=name,
                    legal_name=_legal_name_for(name),
                    region=region,
                    source="provider_config",
                )

    changes = plan.get("resource_changes")
    if isinstance(changes, list):
        for ch in changes:
            if not isinstance(ch, dict):
                continue
            action_info = ch.get("change")
            actions = action_info.get("actions", []) if isinstance(action_info, dict) else []
            if actions == ["delete"]:
                continue
            prov_raw = str(ch.get("provider_name", ""))
            if not prov_raw and "_" in str(ch.get("type", "")):
                prov_raw = str(ch["type"]).split("_", 1)[0]
            name = _normalize_provider(prov_raw)
            if not name:
                continue
            region = ""
            after = action_info.get("after") if isinstance(action_info, dict) else None
            if isinstance(after, dict):
                for rkey in ("region", "location"):
                    if after.get(rkey):
                        region = str(after[rkey]).strip()
                        break
            if (name, region) not in found and not any(k[0] == name for k in found):
                found[(name, region)] = DetectedSubprocessor(
                    provider=name,
                    legal_name=_legal_name_for(name),
                    region=region,
                    source="resource_changes",
                )

    return sorted(found.values(), key=lambda s: (s.provider, s.region))


def detect_hcl_subprocessors(hcl_text: str) -> list[DetectedSubprocessor]:
    """Detect cloud/SaaS subprocessors from raw Terraform/OpenTofu HCL text."""
    found: dict[tuple[str, str], DetectedSubprocessor] = {}

    for match in _HCL_PROVIDER_RE.finditer(hcl_text):
        prov = _normalize_provider(match.group(1))
        body = match.group(2)
        reg_match = _HCL_REGION_RE.search(body)
        region = reg_match.group(1).strip() if reg_match else ""
        found[(prov, region)] = DetectedSubprocessor(
            provider=prov,
            legal_name=_legal_name_for(prov),
            region=region,
            source="hcl_provider",
        )

    for match in _HCL_RESOURCE_RE.finditer(hcl_text):
        res_type = match.group(1)
        if "_" in res_type:
            prov = _normalize_provider(res_type.split("_", 1)[0])
            if not any(k[0] == prov for k in found):
                found[(prov, "")] = DetectedSubprocessor(
                    provider=prov,
                    legal_name=_legal_name_for(prov),
                    region="",
                    source="hcl_resource",
                )

    return sorted(found.values(), key=lambda s: (s.provider, s.region))


def diff_trust_center(
    detected: list[DetectedSubprocessor],
    declared: list[TrustCenterEntry],
) -> TrustCenterDiffResult:
    """Compare detected IaC subprocessors against declared Trust-Center entries."""
    det_by_prov: dict[str, DetectedSubprocessor] = {d.provider: d for d in detected}
    dec_by_prov: dict[str, TrustCenterEntry] = {
        e.provider.strip().lower(): e for e in declared
    }

    added = tuple(
        det_by_prov[p] for p in sorted(det_by_prov) if p not in dec_by_prov
    )
    removed = tuple(
        dec_by_prov[p] for p in sorted(dec_by_prov) if p not in det_by_prov
    )
    region_drift: list[dict[str, str]] = []
    for p in sorted(set(det_by_prov) & set(dec_by_prov)):
        det_reg = det_by_prov[p].region.strip()
        dec_reg = dec_by_prov[p].region.strip()
        if det_reg and dec_reg and det_reg != dec_reg:
            region_drift.append(
                {
                    "provider": p,
                    "declared_region": dec_reg,
                    "detected_region": det_reg,
                }
            )

    in_sync = len(added) == 0 and len(removed) == 0 and len(region_drift) == 0
    canonical = json.dumps(
        {
            "added": [a.to_dict() for a in added],
            "removed": [r.to_dict() for r in removed],
            "region_drift": region_drift,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest().upper()

    return TrustCenterDiffResult(
        in_sync=in_sync,
        added=added,
        removed=removed,
        region_drift=tuple(region_drift),
        sync_digest=digest,
    )


def evaluate_dpa_notice_window(
    notified_at: str,
    effective_at: str,
    window_days: int = 30,
) -> DpaNoticeResult:
    """Evaluate GDPR Art. 28(2) DPA subprocessor objection notice window."""
    if window_days < 0:
        raise ValueError("window_days must be >= 0")
    t_notified = datetime.fromisoformat(notified_at.strip().replace("Z", "+00:00"))
    t_effective = datetime.fromisoformat(effective_at.strip().replace("Z", "+00:00"))
    if t_notified.tzinfo is None or t_effective.tzinfo is None:
        raise ValueError("Timestamps must include timezone information")

    actual_days = round((t_effective - t_notified).total_seconds() / 86400.0, 4)
    shortfall = round(max(0.0, float(window_days) - actual_days), 4)
    compliant = actual_days >= float(window_days)
    status = "COMPLIANT" if compliant else "VIOLATION_INSUFFICIENT_NOTICE"

    return DpaNoticeResult(
        compliant=compliant,
        status=status,
        notified_at=notified_at.strip(),
        effective_at=effective_at.strip(),
        window_days=window_days,
        actual_days=actual_days,
        days_shortfall=shortfall,
    )
