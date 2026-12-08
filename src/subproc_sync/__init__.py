"""Terraform/OpenTofu Subprocessor Detector, GDPR Art. 28 Notice Timer & Trust Sync."""

from .engine import (
    PROVIDER_SUBPROCESSOR_CATALOG,
    detect_hcl_subprocessors,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)
from .license_guard import LicenseStatus, check_license
from .models import (
    DetectedSubprocessor,
    DpaNoticeResult,
    TrustCenterDiffResult,
    TrustCenterEntry,
)

__all__ = [
    "DetectedSubprocessor",
    "DpaNoticeResult",
    "LicenseStatus",
    "PROVIDER_SUBPROCESSOR_CATALOG",
    "TrustCenterDiffResult",
    "TrustCenterEntry",
    "check_license",
    "detect_hcl_subprocessors",
    "detect_plan_subprocessors",
    "diff_trust_center",
    "evaluate_dpa_notice_window",
]

__version__ = "0.1.1"
