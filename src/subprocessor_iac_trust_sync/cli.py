"""CLI entrypoint for subprocessor-iac-trust-sync."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import (
    detect_hcl_subprocessors,
    detect_plan_subprocessors,
    diff_trust_center,
    evaluate_dpa_notice_window,
)
from .license_guard import check_license
from .models import TrustCenterEntry


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="subprocessor-iac-trust-sync",
        description="IaC Subprocessor Detector, GDPR Art. 28 Notice Timer & Trust-Center Diff",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("detect-plan", help="Detect subprocessors in Terraform JSON plan")
    p_plan.add_argument("--plan-json", required=True, type=Path)

    p_hcl = sub.add_parser("detect-hcl", help="Detect subprocessors in HCL .tf file")
    p_hcl.add_argument("--hcl-file", required=True, type=Path)

    p_diff = sub.add_parser("diff-trust", help="Diff plan subprocessors vs Trust Center JSON")
    p_diff.add_argument("--plan-json", required=True, type=Path)
    p_diff.add_argument("--trust-json", required=True, type=Path)

    p_not = sub.add_parser("check-notice", help="Evaluate GDPR Art. 28 DPA notice window")
    p_not.add_argument("--notified-at", required=True)
    p_not.add_argument("--effective-at", required=True)
    p_not.add_argument("--window-days", type=int, default=30)

    p_lic = sub.add_parser("check-license", help="Check commercial license status")
    p_lic.add_argument("--token", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run CLI and return POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "detect-plan":
        plan = json.loads(args.plan_json.read_text(encoding="utf-8"))
        detected = detect_plan_subprocessors(plan)
        print(json.dumps([d.to_dict() for d in detected], indent=2))
        return 0

    if args.command == "detect-hcl":
        detected = detect_hcl_subprocessors(args.hcl_file.read_text(encoding="utf-8"))
        print(json.dumps([d.to_dict() for d in detected], indent=2))
        return 0

    if args.command == "diff-trust":
        plan = json.loads(args.plan_json.read_text(encoding="utf-8"))
        raw_trust = json.loads(args.trust_json.read_text(encoding="utf-8"))
        declared = [
            TrustCenterEntry(
                provider=str(item["provider"]),
                legal_name=str(item.get("legal_name", "")),
                region=str(item.get("region", "")),
            )
            for item in raw_trust
        ]
        res = diff_trust_center(detect_plan_subprocessors(plan), declared)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.in_sync else 1

    if args.command == "check-notice":
        n_res = evaluate_dpa_notice_window(
            notified_at=args.notified_at,
            effective_at=args.effective_at,
            window_days=args.window_days,
        )
        print(json.dumps(n_res.to_dict(), indent=2))
        return 0 if n_res.compliant else 1

    if args.command == "check-license":
        status = check_license(token=args.token)
        print(json.dumps(status.to_dict(), indent=2))
        return 0 if status.authorized else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
