# GOAL_SPEC X-Series v1

## 0. Why X-series exists

K1 was stopped after X1 produced mechanism evidence that has higher marginal
value than the remaining K1 trace. This does not edit or redefine the sealed
v3 preregistration. The deviation is recorded in `STATUS.json`; v1, v2, and v3
sealed files remain unchanged.

X1 found that seed 201 step 9915 contains unusually long repeated-token runs:
a 37-token run of token 764 (`' .'`) in one sequence and a 28-token run in the
next. Nearby seeds at the same step have longest runs of only 2-5 tokens. This
matches the observed LOCALIZED_SINGLETON behavior: only seed 201 has the long
run and only seed 201 spiked.

## 1. Thesis

MoE loss spikes at the 30M-250M frontier follow Theory F: long-run
repeated-token batches interact with a receptive routing state. X-series tests
causality by transplanting the seed 201 toxic batch into seed 202's model
state and then mapping whether state, batch content, or both are necessary.

## 2. Inherited Definitions

Unchanged from sealed v1/v2/v3:

- spike_definition
- cascade_score
- outlier_definitions
- secondary_observable loss_jump_continuous

## 3. X1 Evidence Used

- X1 analysis: `research_v4/reports/phase_xseries/x1_analysis.json`
- Seed 201 batch SHA256: `eeb2e69f315ccaf3ba03496816ee1f4068b97f23c0feaf8cdaf8f312a43da0e3`
- Key finding: seed 201 step 9915 contains 37 consecutive occurrences of
  token 764 (`' .'`) in seq 87 and 28 consecutive occurrences in seq 88.

## 4. Phases

### X2 Forward Transplant

Goal: test whether seed 201's toxic step-9915 batch produces spike-equivalent
loss when fed to a model trained on seed 202 data through step 9914.

Method: train seed 202 using the P3/R1 config to the state immediately before
step 9915. Evaluate forward-only loss for seed 202's natural step-9915 batch
as control and seed 201's X1 toxic step-9915 batch as treatment.

Deliverable: `research_v4/reports/phase_xseries/x2_forward_transplant.json`.

Acceptance:

- PASS: treatment loss > 5.0 and control loss < 5.0.
- FAIL_state: treatment loss <= 5.0 and control loss < 5.0.
- FAIL_neither: neither configuration produces a spike-equivalent loss.

Budget cap: 2.0 GPU-h on 4090.

### X3 Receptive Window

Goal: identify at which training steps the toxic batch becomes spike-inducing.

Method: use seed 202 checkpoints at steps 100, 1000, 5000, 9000, and 9914.
Measure forward loss on the seed 201 toxic batch.

Deliverable: `research_v4/reports/phase_xseries/x3_receptive_window.json`.

Blocking: X2 must complete first.

### X4 Reverse Sanity

Goal: confirm seed 202's non-toxic step-9915 batch does not spike on seed 201's
state.

Method: use the seed 201 state at step 9914 if available; otherwise retrain.
Measure forward loss on seed 202's step-9915 batch.

Deliverable: `research_v4/reports/phase_xseries/x4_reverse_sanity.json`.

### X5 Synthetic Toxic

Goal: synthesize toxic batches and induce spikes on demand.

Method: replace one seed 202 step-9915 sequence with N consecutive `' .'`
tokens for N in 10, 20, 30, 37, 50, and 65. Measure forward loss for each and
estimate the threshold N where spike-equivalent loss emerges.

Deliverable: `research_v4/reports/phase_xseries/x5_synthetic_toxic.json`.

Blocking: X2 must succeed.

### X6 Writeup

Goal: integrate X1-X5 into `research_v4/reports/xseries_paper_draft.md`.
Preserve `v3_paper_draft.md`.

## 5. Compute Budget

- X-series GPU budget max: 5 GPU-h on 4090.
- v1+v2+v3+xseries combined hard cap: 600 GPU-h.
- Expected cumulative use: <= 95 GPU-h.

## 6. Forbidden Actions

- Modify v1/v2/v3 sealed files.
- Modify spike detector, cascade score, or outlier definitions.
- Post-hoc redefine X1 findings.
- Extend training beyond X2-X5.
- Rerun K1 without explicit user approval.
- Modify `x1_batches/*.npy` input artifacts.
- Edit `preregistration.xseries.v1.json` after seal.
