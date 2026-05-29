# Enhanced Negative Result Draft: V2 Minimum-Compute MoE Spike Reproduction Search

## Claim Status

This draft records the v2 reproduction search outcome after the sealed v1
Phase 0b null result. The v2 search did not find a minimum-compute
configuration that reaches the sealed G1 gate for V4-class MoE loss spikes.

The result is negative within the executed v2 frontier. It is not a proof that
small MoE models cannot spike under any configuration. It is evidence that the
declared Z1 and Z2 search path did not produce a reproducible spike recipe
under the inherited sealed detector.

## Sealed Gate

The spike detector and G1 gate were inherited unchanged from
`research_v4/reports/preregistration.v1.json` and sealed again in
`research_v4/reports/preregistration.v2.json`.

Per-config G1:

- `G1_PASS`: at least 2 spike events across 4 seeds
- `G1_PARTIAL`: exactly 1 spike event across 4 seeds
- `G1_FAIL`: 0 spike events across 4 seeds

No post-hoc detector edits, threshold edits, cascade-score edits, or new axes
were introduced.

## V1 Anchor

The v1 Phase 0b baseline completed 4 seeds at the preregistered natural-ish
39M Nano-MoE configuration.

| phase | seeds | tokens per run | total detected spike events | outcome |
| --- | ---: | ---: | ---: | --- |
| v1 Phase 0b | 1,2,3,4 | 200,000,000 | 0 | G1 fail |

The v1 null result draft is preserved at:

- `research_v4/reports/null_result_paper_draft.md`

## V2 Z1 Result

Z1 tested seven one-axis changes from the v1 anchor configuration. Each config
used 4 fresh seeds and the inherited sealed detector.

| config | axis | spike events | G1 label |
| --- | --- | ---: | --- |
| A1_layers_8 | layers | 0 | G1_FAIL |
| A2_n_experts_32 | n_experts | 0 | G1_FAIL |
| A3_top_k_2 | top_k | 0 | G1_FAIL |
| A4_z_loss_0 | z_loss | 0 | G1_FAIL |
| A5_lr_1_2e_3 | lr | 0 | G1_FAIL |
| A6_tokens_1B | tokens_per_run | 0 | G1_FAIL |
| A7_params_80M | params | 0 | G1_FAIL |

Z1 therefore found no single-axis reproducer.

## V2 Z2 Result

Z2 selected the top three Z1 axes by sealed ranking:

1. `n_experts`
2. `tokens_per_run`
3. `lr`

It then ran the preregistered pair, triple, and larger-step configs. Each Z2
config used seeds 201, 202, 203, and 204.

| config | parameter count | tokens per run | spike events | G1 label |
| --- | ---: | ---: | ---: | --- |
| Z2_P1_n_experts_x_tokens_per_run | 114,746,112 | 1,000,000,000 | 1 | G1_PARTIAL |
| Z2_P2_n_experts_x_lr | 114,746,112 | 200,000,000 | 0 | G1_FAIL |
| Z2_P3_tokens_per_run_x_lr | 39,224,064 | 1,000,000,000 | 1 | G1_PARTIAL |
| Z2_T1_n_experts_x_tokens_per_run_x_lr | 114,746,112 | 1,000,000,000 | 1 | G1_PARTIAL |
| Z2_L_n_experts_n_experts_64 | 215,442,176 | 200,000,000 | 0 | G1_FAIL |
| Z2_L_lr_lr_0_0024 | 39,224,064 | 200,000,000 | 0 | G1_FAIL |

Z2 produced partial spike events in three configs, but no config reached
`G1_PASS`.

Total Z2 detected spike events across all tested configs: 3.

## Stop Condition

The v2 stop condition is triggered:

`no_reproducer_after_Z2_within_budget`

Per `GOAL_SPEC.v2.md`, the project halts at the end of Z2, does not enter Z3,
and writes this enhanced negative result. Z3 minimum refinement, Z4 fresh-seed
confirmation, replay fork, precursor causality, and intervention studies are
not started because no reproducer config exists.

## Interpretation

The v2 search strengthened the v1 null result. The cascade machinery remained
active and several Z2 configs produced isolated spike events, but these events
did not become reproducible enough to satisfy the sealed per-config G1 gate.

The honest conclusion is:

Within the executed v2 Z1/Z2 search frontier, no minimum-compute pretraining
configuration reproduced V4-class MoE loss spikes under the inherited sealed
detector.

This is a negative reproduction result, not a causal mechanism result.

## Evidence Files

- `research_v4/reports/preregistration.v1.json`
- `research_v4/reports/preregistration.v2.json`
- `research_v4/reports/GOAL_SPEC.v2.md`
- `research_v4/reports/phase_z1_summary.json`
- `research_v4/reports/phase_z1_one_axis_sweep.log`
- `research_v4/reports/phase_z1_one_axis_sweep/`
- `research_v4/reports/phase_z2_summary.json`
- `research_v4/reports/phase_z2_compound.log`
- `research_v4/reports/phase_z2_compound/`

## Non-Claims

- This does not prove that V4-scale systems cannot spike.
- This does not prove that no sub-250M MoE configuration can spike.
- This does not test CSA/HCA, mHC, distributed training, or V4-scale serving.
- This does not support replay-fork causal claims.
- This does not justify changing the sealed spike detector post hoc.

## Next Direction

Any further work requires a new preregistration. A valid next plan would need
to decide whether to widen the reproducer search frontier, move to larger
models, change the detector only under a new seal, or stop with this negative
result.
