# Audit Trail

The protocol's correctness depends on one property: **the SHA256 of every
sealed file recorded in `STATUS.json` must match the SHA256 of the actual file
on disk at every point in time**.

If that chain holds, then any reader can:

1. Read `STATUS.json` to find the names of every sealed preregistration.
2. Recompute the SHA256 of each sealed file and confirm it matches.
3. Read the preregistration to know what was committed to.
4. Read the per-phase reports (referenced by `STATUS.phase_outcomes[*].report` with their own SHAs) to know what happened.

If any SHA mismatches, the audit chain is broken and the outcomes can no longer
be trusted as honest preregistered results.

## What the agent can and cannot modify

The agent **may**:

- Write new files under `reports/` (training logs, phase summaries, etc.).
- Update `STATUS.json` (record phase outcomes, gpu_hours, current_phase).
- Write new `preregistration.<new_name>.json` files for new phases of work.

The agent **may not**:

- Modify any preregistration whose SHA is recorded in `STATUS.json`.
- Modify any GOAL_SPEC whose SHA is recorded in `STATUS.json`.
- Add a new preregistration without also recording its SHA into `STATUS.json`.
- Delete `STATUS.json` or any sealed file.

These constraints are enforceable by:

- **`verify_sha.py`** as a pre-execution check or CI gate.
- **File system permissions** (mark sealed files read-only) on the system the agent runs on.
- **Code review** of the agent's planned actions before execution.

## Versioning sealed files

If a sealed preregistration needs to change — because the project's direction
changed, new evidence emerged, or the original commitments were incomplete —
the protocol's answer is **always** "write a new preregistration."

```
preregistration.v1.json      (sealed at commit_utc T1)
preregistration.v2.json      (sealed at commit_utc T2; supplements: ["v1"])
preregistration.v3.json      (sealed at commit_utc T3; supplements: ["v1", "v2"])
preregistration.xseries.v1.json  (sealed at commit_utc T4; supplements: ["v1", "v2", "v3"])
```

Each new preregistration:

- States what it inherits from the older ones (e.g., "inherits v1's detector
  unchanged").
- States what it changes or adds (e.g., "adds search axis X with hard_max Y").
- Has its own SHA registered into `STATUS.json` under a new key.

This way the audit trail records both *what was originally committed to* and
*how the commitments evolved over time*, with timestamps. A reviewer can read
the chain and see the full reasoning.

## Sealing is reversible — but visibly so

If you publish work with sealed files and SHAs in `STATUS.json`, then later
unseal one (by editing it), the SHA mismatch is permanent and visible. You can
choose to do this — the protocol does not prevent file edits — but you cannot
do it *without it being on the record*. This is the property that makes the
protocol useful.

## Post-hoc ratification

There is one common case where the agent has executed work *before* a formal
seal, and we need to incorporate that work without pretending it was sealed
when it wasn't. The protocol's pattern for this is **explicit post-hoc
ratification**:

1. Write a new preregistration that names the executed phases under a
   `ratified_evidence_pre_seal` block.
2. State explicitly: "these phases were executed before this preregistration
   was sealed; we ratify their outcomes as valid evidence under the inherited
   detector unchanged."
3. Seal the new preregistration normally.

The case study in `examples/v4_moe_spike/preregistration.v3.json` uses this
pattern (see `r_series_phases.ratified_evidence_pre_seal`). The ratification
is honest because:

- The detector used during the pre-seal execution was the v1 sealed detector,
  unchanged. No post-hoc tuning happened.
- The pre-seal phases were honestly reported by the agent (LOCALIZED_SINGLETON,
  not "reproducer found").
- The post-hoc seal does not hide the temporal order; the `commit_utc` of v3
  is *after* the R-series execution.

A reviewer can see that v3 ratifies pre-seal work and decide whether to trust
that ratification. The alternative — agent executes work, then we silently
incorporate it as if it had been sealed all along — is what the protocol
prevents.
