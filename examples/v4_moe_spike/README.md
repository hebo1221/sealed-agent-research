# Case Study: V4 MoE Loss-Spike Reproduction

The reference implementation of `sealed-agent-research` in production. Four
sealed preregistrations over 14 weeks, one autonomous AI agent (OpenAI Codex)
as the orchestrator, ~100 GPU-hours total spend, four written outcome reports.

The study attempted to reproduce the DeepSeek-V4 §4.2.3 loss-spike phenomenon
at 30M-250M parameter scale. Outcome: the phenomenon does not reproduce under
the declared search frontier; a related but quantitatively distinct phenomenon
(corpus-heterogeneity batch difficulty) explains the events that the strict
detector flagged.

This case study is included not because the *finding* is novel, but because the
*process* illustrates each protocol element:

| protocol element | where it shows up here |
| --- | --- |
| sealed detector | `preregistration.v1.json` §`inherited_from_v1_sealed.spike_definition` (inherited by v2/v3/xseries unchanged) |
| sealed search axes with hard caps | `preregistration.v2.json` §`search_axes_with_hard_caps` |
| explicit forbidden actions | all four prereg JSONs, `forbidden_actions` field |
| sealed inheritance | v2 inherits v1; v3 inherits v1 and v2; xseries inherits all three |
| post-hoc ratification | v3 ratified R-series experiments that codex had executed before the formal v3 seal |
| auto-hold on go/no-go gate | v1 phase 0b failed; null result was published |
| budget cap | v2 hard cap 500 GPU-h; never approached |
| honest null-result reporting | all four `outcomes/` documents |

## Reading order

1. `preregistration.v1.json` and `GOAL_SPEC.v1.md` if present (the initial commitment).
2. `outcomes/v1_null_result.md` — the first phase failed at its go/no-go gate. The protocol said "publish null result and halt"; we did.
3. `preregistration.v2.json` — a new prereg, not an edit. Inherits v1's detector. Adds an explicit search frontier with hard caps.
4. `outcomes/v2_enhanced_negative.md` — v2 also reached its halt condition. Stronger negative.
5. `preregistration.v3.json` and `GOAL_SPEC.v3.md` — v3 ratifies an autonomous-agent R-series that ran before the seal, then extends with planned Z-series.
6. `outcomes/v3_paper_draft.md` — v3 outcome.
7. `preregistration.xseries.v1.json` and `GOAL_SPEC.xseries.md` — the surgical x-series that produced the closest thing to a positive finding.
8. `outcomes/xseries_mechanism.md` — final mechanism characterization.

## Why this matters as evidence for the protocol

The most interesting parts are the *temptations the protocol prevented*:

- **v1 had cascade-precursor metrics elevated across all seeds but zero loss-detector firings**. Under a less disciplined process, this could have been narrated as a positive finding ("we detected the cascade!"). The sealed detector held — zero spikes is zero spikes — and the v1 outcome is honestly "null result; not reproduced".

- **v2 saw three configurations each produce exactly one spike, all on the same seed at the same step**. A motivated narrative would call this 50% reproducer success and start writing the mechanism paper. The protocol required us to look at *what those three spikes actually were*, which led to the x-series discovering that they were one underlying event reproduced across architectures (a data trigger, not an architectural one). What looked like 3 spikes was 1 event.

- **The "long-run tokens" hypothesis from x1 looked clean for about 36 hours**. The x5 synthetic-toxin experiment then falsified it. If we'd stopped at x1 ("we found the trigger!") we would have published an incorrect mechanism. The protocol required the falsification experiment.

Each of these moments is the kind of decision that a less careful project gets wrong. The protocol — sealed detectors, mandatory falsification, no post-hoc detector redefinition — is what produced honest outcomes.

## What's missing from this dump

- The raw training logs, csv metrics, and intermediate checkpoints (too large for GitHub; would be in artifact storage in a real reproducible release).
- The codex agent's full session transcripts (privacy / size).
- The compute budget log per phase (preserved internally; consolidated into outcome docs).

The audit-trail-verifiable files — the preregistration JSONs and the GOAL_SPEC
markdown files — are present in full, and the outcomes documents reflect the
sealed acceptance criteria.

## Note on schema conformance

These four preregistrations were written *during* the protocol's evolution.
They predate `protocol/schemas/preregistration.schema.json` and have some
structural differences (e.g., the early `v1` lacked an explicit `name` field;
`v2`/`v3` used `supplements` as a single string instead of an array). The
historical files are preserved verbatim because they are the *actual* sealed
documents, with their original SHAs; rewriting them to fit the canonical
schema would defeat the purpose of audit-trail integrity.

For *new* projects, follow `templates/preregistration_template.json`, which
validates cleanly against the schema. The case-study files document where the
protocol came from; the templates document where it goes next.

## How to use this as a template for your own project

```bash
cp -r examples/v4_moe_spike examples/my_project
cd examples/my_project
# edit preregistration.v1.json to your thesis, detectors, axes, phases
# edit GOAL_SPEC.v1.md to match
# seal both:
python ../../tooling/seal_prereg.py \
  --prereg preregistration.v1.json --name v1 \
  --goal-spec GOAL_SPEC.v1.md \
  --status status.json
# verify whenever you want:
python ../../tooling/verify_sha.py --status status.json --reports-dir .
```

Then point your AI agent at the GOAL_SPEC and tell it to execute under the
declared protocol. The agent's job is to fill in the per-phase deliverables;
the protocol's job is to keep the agent honest.
