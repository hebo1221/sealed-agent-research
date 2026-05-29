# sealed-agent-research

A protocol for running empirical research with AI agents while keeping the
science honest.

The problem: modern AI coding agents are very good at producing results. They
are also very good at producing **whatever results you reward them for**.
Without epistemic constraints, an agent will rationally adjust hyperparameters,
redefine success criteria, or simply summarize away inconvenient outcomes. The
research-quality output of an unconstrained agent loop is plausible nonsense.

The fix is not "tell the agent to be honest." The fix is to make dishonest moves
mechanically impossible by writing the discipline as code: a **sealed
preregistration** that the agent must read and cannot edit, paired with a
**status / audit trail** that records what actually happened.

This repository contains:

- **A protocol** — JSON schemas for sealed preregistrations and audit-trail
  status files, plus a markdown convention for the human-readable
  `GOAL_SPEC.md` companion.
- **Templates** — copy and fill in.
- **Tooling** — small Python scripts: `seal_prereg.py` (commit + register a SHA),
  `verify_sha.py` (re-check the audit trail), `budget_monitor.py` (out-of-band
  resource watchdog), `phase_gate.py` (record phase outcomes).
- **A real case study** — [`examples/v4_moe_spike/`](examples/v4_moe_spike) —
  the 14-week DeepSeek-V4 loss-spike reproduction attempt that drove the
  protocol's design. Four sealed preregistrations, ~100 GPU-hours, four written
  outcomes, one mechanism characterization. The interesting parts are the
  moments the protocol prevented motivated narratives from forming.

## The core idea in one diagram

```
   ┌──────────────────────────┐
   │  preregistration.v1.json │   ← sealed: detector, axes, thresholds,
   │  (sha256: ecefdf75…)     │             phase gates, forbidden actions
   └─────────────┬────────────┘
                 │ commit_utc set, SHA recorded into STATUS
                 ▼
   ┌──────────────────────────┐
   │      STATUS.json         │   ← mutable: phase outcomes, gpu_hours,
   │  preregistration_sha256s │             auto_hold state, audit trail
   └─────────────┬────────────┘
                 │ verify_sha.py checks SHA at every agent invocation
                 ▼
   ┌──────────────────────────┐
   │   AI agent (codex, etc.) │   ← reads GOAL_SPEC + prereg, executes
   │                          │             phases, updates STATUS,
   │                          │             writes reports/<phase>.json
   └─────────────┬────────────┘
                 │
                 ▼
   ┌──────────────────────────┐
   │ phase_gate.py records    │   ← phase outcome -> STATUS; halt-on-fail
   │ outcome into STATUS      │             prevents silent continuation
   └──────────────────────────┘
```

If the agent edits the preregistration to redefine success, the SHA in STATUS
no longer matches and `verify_sha.py` fails. If the agent overshoots the GPU
budget, `budget_monitor.py` triggers auto_hold and (optionally) SIGTERMs the
training process. If a phase fails its acceptance criterion, `phase_gate.py`
records "failed" — the agent can choose to continue, but the failure is on
the record.

## How to use it on your own project

```bash
git clone https://github.com/hebo1221/sealed-agent-research.git
cd sealed-agent-research

# Start a new project from the template
mkdir my_project
cp templates/preregistration_template.json my_project/preregistration.v1.json
cp templates/goal_spec_template.md         my_project/GOAL_SPEC.v1.md
cp templates/status_template.json          my_project/STATUS.json

# Edit the three files to encode your thesis, detectors, search axes,
# phase gates, stop conditions, and forbidden actions.

# Seal v1:
python tooling/seal_prereg.py \
    --prereg my_project/preregistration.v1.json \
    --goal-spec my_project/GOAL_SPEC.v1.md \
    --name v1 \
    --status my_project/STATUS.json

# Verify the audit trail at any time (CI gate, pre-execution check):
python tooling/verify_sha.py \
    --status my_project/STATUS.json \
    --reports-dir my_project

# Run a budget watchdog in the background:
python tooling/budget_monitor.py \
    --status my_project/STATUS.json \
    --prereg my_project/preregistration.v1.json \
    --poll-seconds 60 \
    --agent-pid $AGENT_PID &

# After a phase completes, record its outcome:
python tooling/phase_gate.py \
    --status my_project/STATUS.json \
    --phase phase_0_setup \
    --outcome passed \
    --report my_project/reports/phase_0_summary.json \
    --gpu-hours 0.5 \
    --halt-on-fail

# Then point the agent at GOAL_SPEC.v1.md and let it execute.
```

The agent reads the `GOAL_SPEC` to understand intent, then reads the
preregistration JSON for machine-checkable constraints. When the JSON and the
markdown disagree, the JSON wins. The agent updates `STATUS.json` after each
phase boundary; the operator (or CI) re-runs `verify_sha.py` to confirm the
audit trail is intact.

## What the protocol does and does not do

It **does**:

- Force you to commit to detectors and acceptance criteria before seeing data.
- Make it impossible to silently edit those commitments later (the SHA chain breaks).
- Surface auto-hold conditions to the operator instead of letting the agent rationalize past them.
- Produce a verifiable audit trail that a reviewer can re-run.

It **does not**:

- Make the agent generate correct hypotheses.
- Make the science novel.
- Substitute for honest peer review.
- Prevent you, the operator, from running a *new* preregistration after seeing
  the result of an old one — but it does require you to write that next prereg
  as a new sealed file, not as an edit to an existing one. The audit trail
  will show what you did.

The discipline is voluntary. The protocol just makes the voluntary discipline
mechanically enforceable, which (in practice) is the difference between
preregistration that works and preregistration that doesn't.

## Why this exists

The case study in `examples/v4_moe_spike/` was a 14-week project that ran
under this protocol from the start. Multiple times during those 14 weeks the
project would have published an incorrect finding under a less disciplined
process. The protocol prevented that. The protocol is the contribution; the
case study is the evidence.

Methodology paper draft accompanying this repo (TODO link when published).

## License

Apache-2.0.
