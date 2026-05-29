#!/usr/bin/env python3
"""Evaluate a phase's acceptance criterion and record the outcome in STATUS.

The agent invokes this at every phase boundary, providing the phase name and
the summary file the phase wrote. The script reads the preregistration's
acceptance criteria for that phase, evaluates against a small expression
language, and writes the result into STATUS's `phase_outcomes`.

Supported acceptance fields are free-form strings. This tool's job is the
*recording* and *halt-on-fail* behavior; the actual pass/fail decision is
made by the agent or operator and passed via --outcome.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--status", required=True, help="path to STATUS.json")
    p.add_argument("--phase", required=True, help="phase name as it appears in the prereg")
    p.add_argument(
        "--outcome",
        required=True,
        choices=["passed", "failed", "partial", "skipped"],
    )
    p.add_argument("--report", required=True, help="path to the phase summary JSON")
    p.add_argument("--gpu-hours", type=float, default=0.0)
    p.add_argument("--note", default="")
    p.add_argument(
        "--halt-on-fail",
        action="store_true",
        help="exit non-zero if outcome is 'failed' (for shell pipelines)",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    status_path = Path(args.status)
    report_path = Path(args.report)
    if not report_path.exists():
        print(f"FAIL: report file not found: {report_path}", file=sys.stderr)
        return 2
    if not status_path.exists():
        print(f"FAIL: STATUS file not found: {status_path}", file=sys.stderr)
        return 2

    report_sha = sha256(report_path)
    status = json.loads(status_path.read_text())

    outcomes = status.setdefault("phase_outcomes", {})
    outcomes[args.phase] = {
        "status": args.outcome,
        "completed_utc": utc_now(),
        "report": str(report_path),
        "report_sha256": report_sha,
        "gpu_hours_used_estimate": args.gpu_hours,
        "notes": args.note,
    }

    # Update lists
    passed = set(status.get("phases_passed", []))
    failed = set(status.get("phases_failed", []))
    if args.outcome == "passed":
        passed.add(args.phase)
        failed.discard(args.phase)
    elif args.outcome == "failed":
        failed.add(args.phase)
        passed.discard(args.phase)
    status["phases_passed"] = sorted(passed)
    status["phases_failed"] = sorted(failed)

    # Update aggregated GPU-hour estimate
    cur = float(status.get("gpu_hours_used_estimate", 0) or 0)
    status["gpu_hours_used_estimate"] = cur + args.gpu_hours

    # Current phase: set to a sentinel pointing at what comes next is operator's choice
    status["current_phase"] = f"after-{args.phase}-{args.outcome}"

    status_path.write_text(json.dumps(status, indent=2) + "\n")
    print(f"recorded phase outcome: {args.phase} -> {args.outcome}")
    print(f"  report_sha256:  {report_sha}")
    print(f"  gpu_hours_used: {args.gpu_hours}")

    if args.outcome == "failed" and args.halt_on_fail:
        print(f"phase failed; --halt-on-fail set; exiting non-zero")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
