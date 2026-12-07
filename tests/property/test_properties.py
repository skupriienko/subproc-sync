"""Property-based invariant tests for catalog mapping, diffing, and notice timer."""

from __future__ import annotations

from subprocessor_iac_trust_sync import (
    PROVIDER_SUBPROCESSOR_CATALOG,
    DetectedSubprocessor,
    TrustCenterEntry,
    detect_hcl_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)


def test_property_all_catalog_providers_detected_from_hcl() -> None:
    for prov, legal in PROVIDER_SUBPROCESSOR_CATALOG.items():
        found = detect_hcl_subprocessors(f'provider "{prov}" {{ region = "eu-west-1" }}')
        assert len(found) == 1
        assert found[0].legal_name == legal


def test_property_diff_identity_is_in_sync() -> None:
    det = [
        DetectedSubprocessor("aws", "Amazon Web Services, Inc.", "eu-west-1", "hcl"),
        DetectedSubprocessor("stripe", "Stripe, Inc.", "", "hcl"),
    ]
    dec = [TrustCenterEntry(d.provider, d.legal_name, d.region) for d in det]
    res = diff_trust_center(det, dec)
    assert res.in_sync is True
    assert len(res.sync_digest) == 64


def test_property_notice_window_boundary_exact_30_days() -> None:
    res = evaluate_dpa_notice_window(
        "2026-12-01T00:00:00Z", "2026-12-31T00:00:00Z", window_days=30
    )
    assert res.compliant is True
    assert res.actual_days == 30.0
