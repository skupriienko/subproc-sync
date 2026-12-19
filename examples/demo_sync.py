"""Standalone example: detect IaC subprocessors, diff Trust Center, and check DPA notice window."""

from __future__ import annotations

import json

from subproc_sync import (
    TrustCenterEntry,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)

SAMPLE_PLAN = {
    "configuration": {
        "provider_config": {
            "aws": {"expressions": {"region": {"constant_value": "eu-central-1"}}},
            "datadog": {},
        }
    },
    "resource_changes": [],
}

DECLARED_TRUST_CENTER = [
    TrustCenterEntry(
        provider="aws", legal_name="Amazon Web Services EMEA SARL", region="eu-central-1"
    ),  # noqa: E501
]


def main() -> None:
    detected = detect_plan_subprocessors(SAMPLE_PLAN)
    diff = diff_trust_center(detected, DECLARED_TRUST_CENTER)
    notice = evaluate_dpa_notice_window(
        notified_at="2026-12-01T00:00:00Z",
        effective_at="2027-01-05T00:00:00Z",
        window_days=30,
    )
    print(
        json.dumps(
            {
                "detected": [item.to_dict() for item in detected],
                "diff": diff.to_dict(),
                "notice": notice.to_dict(),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
