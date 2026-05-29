#!/usr/bin/env python3
"""Seal a preregistration file: fill in commit_utc, compute SHA256, register it
into STATUS.json's preregistration_sha256s map.

After this script runs, modifying the prereg file will cause `verify_sha.py` to
fail and the audit chain to break.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prereg", required=True, help="path to preregistration.<name>.json")
    p.add_argument("--name", required=True, help="logical name, e.g. 'v1', 'xseries.v1'")
    p.add_argument("--status", required=True, help="path to STATUS.json (updated in place)")
    p.add_argument(
        "--goal-spec",
        default=None,
        help="optional path to corresponding GOAL_SPEC.<name>.md to seal together",
    )
    p.add_argument(
        "--force",
        action="store_true",
        help="overwrite the prereg's commit_utc even if already set",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    prereg_path = Path(args.prereg)
    status_path = Path(args.status)
    if not prereg_path.exists():
        print(f"FAIL: {prereg_path} not found", file=sys.stderr)
        return 2

    prereg = json.loads(prereg_path.read_text())
    if not prereg.get("sealed"):
        print(f"FAIL: prereg's `sealed` field is not true", file=sys.stderr)
        return 2

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    existing = prereg.get("commit_utc")
    if existing and not args.force:
        if not str(existing).startswith("<"):
            print(
                f"FAIL: commit_utc already set ({existing}). Use --force to overwrite.",
                file=sys.stderr,
            )
            return 2

    prereg["commit_utc"] = now_iso
    prereg_path.write_text(json.dumps(prereg, indent=2) + "\n")
    prereg_sha = sha256(prereg_path)
    print(f"SEALED  preregistration: {prereg_path.name}")
    print(f"   name:        {args.name}")
    print(f"   commit_utc:  {now_iso}")
    print(f"   sha256:      {prereg_sha}")

    goal_spec_sha = None
    if args.goal_spec:
        gs = Path(args.goal_spec)
        if not gs.exists():
            print(f"FAIL: goal_spec {gs} not found", file=sys.stderr)
            return 2
        goal_spec_sha = sha256(gs)
        print(f"SEALED  goal_spec:       {gs.name}")
        print(f"   sha256:      {goal_spec_sha}")

    # Update STATUS.json
    if status_path.exists():
        status = json.loads(status_path.read_text())
    else:
        status = {
            "current_phase": "phase_0_setup",
            "thesis_status": "active",
            "phases_passed": [],
            "phases_failed": [],
            "preregistration_sha256s": {},
            "goal_spec_sha256s": {},
            "next_human_input_required": None,
            "gpu_hours_used_estimate": 0,
            "auto_hold": {"status": "none"},
            "phase_outcomes": {},
        }

    status.setdefault("preregistration_sha256s", {})[args.name] = prereg_sha
    if goal_spec_sha:
        status.setdefault("goal_spec_sha256s", {})[args.name] = goal_spec_sha
    status_path.write_text(json.dumps(status, indent=2) + "\n")
    print(f"\nSTATUS updated: {status_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
