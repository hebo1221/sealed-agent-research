#!/usr/bin/env python3
"""Watchdog process. Polls STATUS.json; halts the project on resource cap.

Run as a background process alongside the AI agent. When the soft cap is hit,
writes an auto_hold record to STATUS.json. When the hard cap is hit, additionally
attempts to SIGTERM the agent's working PID (recorded in STATUS).

This is the 'budget enforcement' half of the protocol: a constraint on the
agent that the agent itself cannot bypass.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_caps(prereg_path: Path) -> tuple[float | None, float | None]:
    if not prereg_path.exists():
        return (None, None)
    prereg = json.loads(prereg_path.read_text())
    cb = prereg.get("compute_budget", {})
    return cb.get("soft_cap_gpu_hours"), cb.get("hard_cap_gpu_hours")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--status", required=True, help="path to STATUS.json")
    p.add_argument("--prereg", required=True, help="path to active preregistration")
    p.add_argument(
        "--poll-seconds", type=int, default=60, help="poll interval (default 60)"
    )
    p.add_argument(
        "--agent-pid",
        type=int,
        default=0,
        help="optional PID to SIGTERM when hard cap is hit",
    )
    p.add_argument("--log", default="-", help="log file (or '-' for stdout)")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    status_path = Path(args.status)
    prereg_path = Path(args.prereg)
    if args.log == "-":
        log = sys.stdout
    else:
        log = open(args.log, "a")

    def emit(msg: str) -> None:
        print(f"[{utc_now()}] {msg}", file=log, flush=True)

    emit(f"watchdog start (poll={args.poll_seconds}s)")
    soft, hard = load_caps(prereg_path)
    emit(f"caps loaded: soft={soft}, hard={hard}")

    sigterm_sent = False
    while True:
        try:
            time.sleep(args.poll_seconds)
            if not status_path.exists():
                emit("STATUS.json missing; waiting")
                continue
            status = json.loads(status_path.read_text())
            used = float(status.get("gpu_hours_used_estimate", 0) or 0)
            if soft is not None and used >= soft:
                ah = status.get("auto_hold", {})
                if ah.get("status") != "active":
                    status["auto_hold"] = {
                        "status": "active",
                        "condition": f"soft cap reached: {used:.2f} >= {soft}",
                        "started_utc": utc_now(),
                        "resolved_utc": None,
                    }
                    status["next_human_input_required"] = (
                        "soft compute cap reached; awaiting operator decision"
                    )
                    status_path.write_text(json.dumps(status, indent=2) + "\n")
                    emit(f"SOFT CAP HIT: gpu_hours={used:.2f} >= {soft}; auto_hold set")
            if hard is not None and used >= hard:
                emit(f"HARD CAP HIT: gpu_hours={used:.2f} >= {hard}; halting")
                if args.agent_pid and not sigterm_sent:
                    try:
                        os.kill(args.agent_pid, signal.SIGTERM)
                        emit(f"sent SIGTERM to pid {args.agent_pid}")
                    except ProcessLookupError:
                        emit(f"pid {args.agent_pid} no longer present")
                    sigterm_sent = True
                # Continue polling so the operator can inspect, but no further actions.
        except KeyboardInterrupt:
            emit("watchdog stopped by interrupt")
            break
        except Exception as e:
            emit(f"watchdog error: {e!r}")
            time.sleep(args.poll_seconds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
