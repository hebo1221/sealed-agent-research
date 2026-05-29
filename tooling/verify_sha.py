#!/usr/bin/env python3
"""Verify the audit trail: every preregistration / GOAL_SPEC referenced by
STATUS.json must hash to exactly the SHA256 recorded there.

If any file has changed since it was sealed, this script exits non-zero. Use
as a CI gate or as a pre-execution check by the AI agent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--status", required=True, help="path to STATUS.json")
    p.add_argument(
        "--reports-dir",
        default=None,
        help="directory containing the prereg / GOAL_SPEC files referenced by STATUS "
        "(default: same directory as STATUS.json)",
    )
    p.add_argument("--quiet", action="store_true")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    status_path = Path(args.status)
    if not status_path.exists():
        print(f"FAIL: STATUS file not found: {status_path}", file=sys.stderr)
        return 2

    reports_dir = Path(args.reports_dir) if args.reports_dir else status_path.parent
    status = json.loads(status_path.read_text())

    failures = []
    checked = 0

    for kind, mapping in [
        ("preregistration", status.get("preregistration_sha256s", {})),
        ("goal_spec", status.get("goal_spec_sha256s", {})),
    ]:
        for name, expected_sha in mapping.items():
            # Try a few common filename conventions
            candidates = []
            if kind == "preregistration":
                candidates = [
                    reports_dir / f"preregistration.{name}.json",
                    reports_dir / f"preregistration.{name}.v1.json",
                ]
            else:
                candidates = [
                    reports_dir / f"GOAL_SPEC.{name}.md",
                    reports_dir / f"GOAL_SPEC.{name}.v1.md",
                ]
            path = next((c for c in candidates if c.exists()), None)
            if path is None:
                failures.append(f"MISSING [{kind}.{name}]: no file matching {[str(c) for c in candidates]}")
                continue
            actual = sha256(path)
            checked += 1
            if actual != expected_sha:
                failures.append(
                    f"SHA MISMATCH [{kind}.{name}]: {path.name}\n"
                    f"  expected: {expected_sha}\n"
                    f"  actual:   {actual}"
                )
            elif not args.quiet:
                print(f"OK  [{kind:14s}.{name:14s}] {path.name}  sha={expected_sha[:12]}…")

    if failures:
        print(f"\n{len(failures)} verification failures:", file=sys.stderr)
        for f in failures:
            print(f"  {f}", file=sys.stderr)
        return 1
    print(f"\nAll {checked} sealed files verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
