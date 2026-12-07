"""Data models for IaC subprocessor detection, Trust-Center diff, and DPA notice timer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class DetectedSubprocessor:
    """Subprocessor detected from Terraform/OpenTofu plan or HCL."""

    provider: str
    legal_name: str
    region: str
    source: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TrustCenterEntry:
    """Declared subprocessor entry in a Trust-Center manifest."""

    provider: str
    legal_name: str
    region: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TrustCenterDiffResult:
    """Result of diffing detected IaC subprocessors against Trust Center."""

    in_sync: bool
    added: tuple[DetectedSubprocessor, ...] = field(default_factory=tuple)
    removed: tuple[TrustCenterEntry, ...] = field(default_factory=tuple)
    region_drift: tuple[dict[str, str], ...] = field(default_factory=tuple)
    sync_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "in_sync": self.in_sync,
            "added": [a.to_dict() for a in self.added],
            "removed": [r.to_dict() for r in self.removed],
            "region_drift": list(self.region_drift),
            "sync_digest": self.sync_digest,
        }


@dataclass(frozen=True, slots=True)
class DpaNoticeResult:
    """Result of evaluating GDPR Art. 28 DPA notice-window compliance."""

    compliant: bool
    status: str
    notified_at: str
    effective_at: str
    window_days: int
    actual_days: float
    days_shortfall: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
