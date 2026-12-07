"""Mutation-killing tests for delete-only resources, region drift, and notice timer."""

from __future__ import annotations

import pytest

from subprocessor_iac_trust_sync import (
    DetectedSubprocessor,
    TrustCenterEntry,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)


def test_mutation_deleted_resources_not_flagged_as_active_subprocessors() -> None:
    plan = {
        "resource_changes": [
            {
                "type": "pagerduty_service",
                "provider_name": "pagerduty",
                "change": {"actions": ["delete"]},
            }
        ]
    }
    assert detect_plan_subprocessors(plan) == []


def test_mutation_removed_and_region_drift_detected() -> None:
    det = [DetectedSubprocessor("aws", "Amazon Web Services, Inc.", "us-west-2", "plan")]
    dec = [
        TrustCenterEntry("aws", "Amazon Web Services, Inc.", "eu-central-1"),
        TrustCenterEntry("okta", "Okta, Inc.", "us"),
    ]
    res = diff_trust_center(det, dec)
    assert res.in_sync is False
    assert len(res.removed) == 1
    assert res.removed[0].provider == "okta"
    assert len(res.region_drift) == 1


def test_mutation_naive_timestamp_rejected() -> None:
    with pytest.raises(ValueError, match="timezone"):
        evaluate_dpa_notice_window("2026-12-01T00:00:00", "2027-01-01T00:00:00Z")
