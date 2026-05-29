# Tutorial: Start a New Project Under the Protocol

A 15-minute walkthrough. We'll set up a minimal example, seal it, run a fake
phase, and verify the audit trail.

## 0. Clone and install

```bash
git clone https://github.com/hebo1221/sealed-agent-research.git
cd sealed-agent-research
# (no Python install needed; tooling scripts are stdlib-only)
python3 tooling/verify_sha.py --help
```

## 1. Create a project directory

```bash
mkdir -p projects/hello_world/reports
cd projects/hello_world
```

## 2. Copy the templates and edit them

```bash
cp ../../templates/preregistration_template.json preregistration.v1.json
cp ../../templates/goal_spec_template.md         GOAL_SPEC.v1.md
cp ../../templates/status_template.json          STATUS.json
```

Edit `preregistration.v1.json`. For this tutorial, replace the placeholder
sections with something concrete. A minimal example:

```json
{
  "schema_version": "sealed-prereg-v1",
  "name": "v1",
  "thesis": "A 30M Nano-MoE trained on 10M FineWeb-Edu tokens reaches validation perplexity < 25 within 1k optimizer steps.",
  "sealed": true,
  "do_not_modify_after_commit": true,
  "commit_utc": "<fill at seal time>",
  "supersedes": null,
  "supplements": [],
  "detectors": {
    "perplexity_target": {
      "formula": "exp(mean cross_entropy over held-out 1M tokens)",
      "thresholds": { "max_perplexity": 25 },
      "rationale": "loose floor for a 30M model on filtered web text"
    }
  },
  "search_axes": {},
  "phases": {
    "phase_0_train": {
      "goal": "Train the model for 1000 optimizer steps and log validation perplexity.",
      "method": "Single 4090 GPU, AdamW, lr 3e-4, batch 65536 tokens, seq 512.",
      "acceptance": {
        "pass": "final_val_perplexity < 25",
        "fail": "final_val_perplexity >= 25 OR training did not complete"
      },
      "budget": { "gpu_hours_max": 4 },
      "deliverable": "reports/phase_0_summary.json"
    }
  },
  "compute_budget": {
    "soft_cap_gpu_hours": 4,
    "hard_cap_gpu_hours": 6,
    "auto_hold_at": "soft_cap reached OR phase_0 fails"
  },
  "stop_conditions": {
    "success": "phase_0_train passes",
    "phase_0_fails": "halt; report failure mode in reports/phase_0_summary.json"
  },
  "forbidden_actions": [
    "extend training beyond 1000 steps without writing preregistration.v2.json",
    "change the perplexity target after seeing the result",
    "report partial results as if they were the planned outcome"
  ]
}
```

Edit `GOAL_SPEC.v1.md` to restate the above in prose.

## 3. Seal v1

```bash
python ../../tooling/seal_prereg.py \
  --prereg preregistration.v1.json \
  --goal-spec GOAL_SPEC.v1.md \
  --name v1 \
  --status STATUS.json
```

The script:

- Fills in `commit_utc` with the current UTC timestamp.
- Computes the SHA256 of `preregistration.v1.json`.
- Writes that SHA into `STATUS.preregistration_sha256s.v1`.
- Computes the SHA256 of `GOAL_SPEC.v1.md` and writes it under `goal_spec_sha256s.v1`.

After this, **do not edit `preregistration.v1.json` or `GOAL_SPEC.v1.md`**. The
SHAs in STATUS pin them. Modifying them breaks the audit trail.

## 4. Verify the audit trail

```bash
python ../../tooling/verify_sha.py --status STATUS.json --reports-dir .
```

Expected output:

```
OK  [preregistration.v1            ] preregistration.v1.json  sha=abcd1234efgh…
OK  [goal_spec      .v1            ] GOAL_SPEC.v1.md          sha=5678ijkl9012…

All 2 sealed files verified.
```

To prove the protocol works: edit one byte of `preregistration.v1.json`, then
rerun `verify_sha.py`. You should see a `SHA MISMATCH` error and a non-zero
exit code.

## 5. Run a phase (simulated)

In a real project, the agent now executes phase_0_train. For this tutorial,
we'll simulate by writing a fake summary:

```bash
cat > reports/phase_0_summary.json <<EOF
{
  "phase": "phase_0_train",
  "final_val_perplexity": 22.3,
  "final_step": 1000,
  "wall_clock_minutes": 47,
  "gpu_hours_used": 1.5
}
EOF
```

Now record the outcome:

```bash
python ../../tooling/phase_gate.py \
  --status STATUS.json \
  --phase phase_0_train \
  --outcome passed \
  --report reports/phase_0_summary.json \
  --gpu-hours 1.5 \
  --note "perplexity 22.3 < 25 target"
```

Inspect `STATUS.json` — `phase_outcomes.phase_0_train` is populated, the SHA
of `reports/phase_0_summary.json` is recorded, and `phases_passed` contains
`phase_0_train`.

## 6. (Optional) Run the budget watchdog

In a real project you would launch this in the background:

```bash
python ../../tooling/budget_monitor.py \
  --status STATUS.json \
  --prereg preregistration.v1.json \
  --poll-seconds 30 \
  --log budget.log &
```

The watchdog polls `STATUS.gpu_hours_used_estimate`. When it crosses the
soft cap (4 GPU-h here), it writes `STATUS.auto_hold` and sets
`next_human_input_required`. When it crosses the hard cap (6 GPU-h), it can
also SIGTERM a designated PID.

## 7. Hand off to an AI agent

In production, the agent would be invoked like:

```
"Read GOAL_SPEC.v1.md and preregistration.v1.json in projects/hello_world/.
Execute phase_0_train per the spec. Before starting, run verify_sha.py to
confirm the audit trail. After completing, write the phase summary and call
phase_gate.py. Halt on any forbidden_action or budget cap."
```

The protocol's job is to make the agent's "honest preregistered execution"
mechanically distinguishable from rationalized post-hoc storytelling. The
agent's job is to do interesting research within those constraints.

## What to read next

- `protocol/audit_trail.md` — the conceptual basis for SHA-pinned sealing.
- `protocol/goal_spec_format.md` — what `GOAL_SPEC.md` should contain.
- `examples/v4_moe_spike/README.md` — a real 14-week project executed under
  this protocol, with all four preregistrations and all four outcome docs.
