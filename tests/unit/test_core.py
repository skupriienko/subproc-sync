"""Unit tests for IaC subprocessor detector, Trust-Center diff, and DPA notice timer."""

from __future__ import annotations

import hashlib
import hmac

import pytest

from subprocessor_iac_trust_sync import (
    DetectedSubprocessor,
    TrustCenterEntry,
    check_license,
    detect_hcl_subprocessors,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)


def test_detect_plan_subprocessors() -> None:
    plan = {
        "configuration": {
            "provider_config": {
                "aws": {
                    "name": "aws",
                    "expressions": {"region": {"constant_value": "eu-central-1"}},
                }
            }
        },
        "resource_changes": [
            {
                "type": "datadog_monitor",
                "provider_name": "registry.terraform.io/datadog/datadog",
                "change": {"actions": ["create"], "after": {}},
            }
        ],
    }
    found = detect_plan_subprocessors(plan)
    providers = {s.provider: s for s in found}
    assert "aws" in providers
    assert providers["aws"].region == "eu-central-1"
    assert "datadog" in providers


def test_detect_hcl_subprocessors() -> None:
    hcl = """
    provider "google" {
      region = "europe-west1"
    }
    resource "snowflake_database" "analytics" {}
    """
    found = detect_hcl_subprocessors(hcl)
    providers = {s.provider: s for s in found}
    assert providers["google"].region == "europe-west1"
    assert "snowflake" in providers


def test_diff_trust_center_in_sync_and_drift() -> None:
    det = [
        DetectedSubprocessor("aws", "Amazon Web Services, Inc.", "eu-central-1", "plan"),
        DetectedSubprocessor("datadog", "Datadog, Inc.", "", "plan"),
    ]
    dec = [
        TrustCenterEntry("aws", "Amazon Web Services, Inc.", "eu-central-1"),
        TrustCenterEntry("datadog", "Datadog, Inc.", ""),
    ]
    assert diff_trust_center(det, dec).in_sync is True

    drift = diff_trust_center(
        det, [TrustCenterEntry("aws", "Amazon Web Services, Inc.", "us-east-1")]
    )
    assert drift.in_sync is False
    assert len(drift.added) == 1
    assert len(drift.region_drift) == 1


def test_evaluate_dpa_notice_window() -> None:
    ok = evaluate_dpa_notice_window(
        "2026-12-01T00:00:00Z", "2027-01-05T00:00:00Z", window_days=30
    )
    assert ok.compliant is True
    assert ok.days_shortfall == 0.0

    fail = evaluate_dpa_notice_window(
        "2026-12-01T00:00:00Z", "2026-12-15T00:00:00Z", window_days=30
    )
    assert fail.compliant is False
    assert fail.days_shortfall == 16.0


def test_license_guard_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUBPROCESSOR_SYNC_ENFORCE_LICENSE", raising=False)
    assert check_license().authorized is True

    monkeypatch.setenv("SUBPROCESSOR_SYNC_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("SUBPROCESSOR_SYNC_LICENSE", raising=False)
    assert check_license().authorized is False

    secret = "sub-secret"
    payload = "subprocessor_live_grc1"
    sig = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    monkeypatch.setenv("SUBPROCESSOR_SYNC_SIGNING_SECRET", secret)
    assert check_license(f"{payload}.{sig}").authorized is True
    assert check_license(f"{payload}.bad").authorized is False
