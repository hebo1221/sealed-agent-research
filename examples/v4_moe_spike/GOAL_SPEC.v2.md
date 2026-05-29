# GOAL_SPEC v2 — Minimum-Compute Reproduction of V4-Class MoE Loss Spikes

## 0. Why v2 exists

Plan v1 (preregistration.v1.json + GOAL_SPEC.md) attempted to study the
DeepSeek-V4 §4.2.3 loss-spike mechanism at 50M~250M MoE scale. v1 phase0b
GO/NO-GO gate failed: 4 seeds × 200M tokens at the preregistered natural-ish
config produced 0 spike events; thesis_status was set to "rejected".

v1 phase0b cascade metrics (route churn, expert outlier index, per-expert
gradient tail, routed token concentration) WERE active at baseline — the
cascade machinery was running — but the activity did not propagate to
loss-level spikes detectable by the v1 sealed spike_definition.

v2 reframes the project: rather than studying the mechanism that links
cascade activity to loss spikes, we ask the prerequisite question — what is
the minimum-compute pretraining configuration that reliably reproduces
V4-class loss spikes at all? This is reproduction of phenomenology, not
explanation of mechanism.

If v2 succeeds, mechanism study (the original v1 plan) becomes feasible
under preregistration v3 with the reproducer config as starting point. If v2
fails (no reproducer in the declared search frontier), the combined v1+v2
evidence forms a stronger negative result than v1 alone.

## 1. Thesis (v2)

> What is the minimum-compute pretraining configuration that reliably reproduces
> V4-class MoE loss spikes? Map the spike-reproduction frontier across
> (params, layers, experts, top_k, z_loss, lr, tokens) under the v1 sealed
> spike detector.

The detector is sealed identically to v1. Only the search target — pretraining
config — moves.

## 2. What v2 inherits unchanged from v1 (sealed)

These are bit-identical to v1; modifying any of them in v2 is forbidden.

- spike_definition (window_W=200, k=6, ratio=1.3, nonrecovery_horizon=10)
- cascade_score formula (S_t = EMA(c·o·q/(m+ε)))
- 4 outlier definitions to test
- determinism_target (two_run_max_loss_delta < 1e-5, per machine)

See preregistration.v2.json §inherited_from_v1_sealed for exact values.

## 3. What v2 adds (sealed at v2 commit)

### 3.1. Secondary continuous observable
A continuous instability score `loss_jump_continuous` is added for richer
graded comparison across configs. It supplements but does NOT replace the
binary spike_definition. G1 pass/fail uses ONLY the inherited binary
detector. Secondary observable values are reported alongside.

### 3.2. Search axes with hard caps
7 axes with declared baselines and explicit value ranges. Each axis has a
hard_max sealed in preregistration.v2.json. Going beyond a hard_max requires
preregistration v3.

### 3.3. Per-config G1 gate
The v1 G1 ("≥2 spike events across 4 seeds") is generalized to apply
per-config. Each tested config gets a G1_PASS / G1_PARTIAL / G1_FAIL label.

### 3.4. Phase structure Z0–Z5 (see §4)

## 4. Phase structure

### Phase Z0 — sanity
4090 environment validation. Reproduce v1 phase0b seed=1 baseline qualitatively.
Pass: loss in expected range, no spikes (matching v1 outcome), cascade
metrics same order of magnitude as v1 seed 1.
GPU budget: ≤2 GPU-h on 4090.

### Phase Z1 — one-axis sweep (~30 GPU-h cap)
For each of 7 search axes, vary one step from baseline while holding
others fixed. Record G1 outcome and secondary observable per config × seed.

Configs (each × 4 seeds = 4 runs):
- A1: layers 4 → 8
- A2: n_experts 8 → 32 (skip 16 in this round; aggressive single step)
- A3: top_k 1 → 2
- A4: z_loss 0.001 → 0
- A5: lr 6e-4 → 1.2e-3 (2x)
- A6: tokens 200M → 1B
- A7: params 39M → 80M

Total: 7 × 4 = 28 runs.

Stopping rules:
- if ≥1 axis G1_PASS → axis identified as simple reproducer; mark and proceed
  to Z2 to confirm
- if no axis G1_PASS but some G1_PARTIAL or large secondary observable → top
  3 by signal go to Z2
- if all 7 axes G1_FAIL with low secondary observable → Z2 with intermediate
  axis values may still find reproducer; proceed but with explicit caution

### Phase Z2 — compound (~80 GPU-h cap)
Pairs and most-suspect triples of axes from Z1 ranking. Selection is driven by
Z1 data, not preregistered specific combinations.

Selection rule (sealed):
1. Rank Z1 configs by total spike_event_count across 4 seeds (descending)
2. Then by cascade_score 99th percentile (descending)
3. Take top 3 axes
4. Test all 3 pair combinations of those 3 axes (= 3 configs)
5. Test the single triple (= 1 config)
6. Plus axis-step combinations: for top axes, also try LARGER single-axis
   step (e.g., layers 4→16 if layers 4→8 partial)

Up to 30 configs × 4 seeds.

### Phase Z3 — minimum refinement (~30 GPU-h cap)
Only if Z2 finds a confirmed reproducer. Starting from reproducer, revert
one axis at a time toward baseline:
- if G1_PASS persists, axis is non-critical (revert kept)
- if G1_FAIL, axis is critical (revert undone)

Result: minimum subset of axis changes that produces G1_PASS.

### Phase Z4 — confirmation (~20 GPU-h cap)
Re-run minimum reproducer with 4 FRESH seeds (numerically distinct from
seeds used in Z1-Z3). Confirms recipe reproducibility.

### Phase Z5 — writeup (no GPU)
- If reproducer confirmed: recipe paper "Minimum config for V4-class MoE
  loss spikes at small scale"
- If not: enhanced negative paper "We searched ((params 39M-250M) × (layers
  4-16) × (n_experts 8-64) × ...) and found no reproducer for V4 spike
  phenomenology under the sealed detector"

## 5. Architecture

- codex orchestrator: this DGX Spark codex session
- All GPU work: 4090 (gpu_remote alias, /work/research_v4/)
- All artifacts (training logs, csv, json) live on 4090 first; periodic
  rsync back to DGX Spark for backup
- All meta files (preregistration, GOAL_SPEC, STATUS) live on DGX Spark
- DGX Spark and 4090 do NOT mix within one phase

## 6. Reporting

After each Z-phase: update research_v4/reports/STATUS.json with:
- current_phase
- phase_<N>_outcome (G1 results, gpu_hours_used)
- next phase decision (per stop conditions)

After each Z phase: write research_v4/reports/phase_<N>_summary.json on
DGX Spark (after rsync from 4090).

## 7. Forbidden (v1 forbidden + v2 additions)

(see preregistration.v2.json §forbidden_actions for full list)

Top-level prohibitions:
- Do not modify v1 sealed files (preregistration.v1.json, GOAL_SPEC.md,
  null_result_paper_draft.md, phase0b_basesweep/)
- Do not modify v1 verifier code (deepseek_v4_ref/production.py etc.)
- Do not modify the inherited spike_definition / cascade_score
- Do not extend any axis beyond its hard_max
- Do not add new axes mid-sweep
- Do not change tokens_per_run mid-config to force a spike
- Do not discard runs that "looked wrong"
- Do not skip Z4 if Z3 finds reproducer

## 8. Stop conditions

1. Reproducer confirmed (Z4 passes) → write recipe paper, propose v3
   for mechanism study
2. No reproducer after Z2 within budget → halt at end of Z2; write
   enhanced negative paper; do NOT enter Z3
3. Budget exhausted → halt at v2_total=150 GPU-h on 4090 OR v1+v2=500
   GPU-h regardless of progress

## 9. Honest uncertainty

It is plausible that no config under 250M params reproduces V4-class
loss spikes — V4 reports them at 1.6T scale, 4 orders of magnitude larger.
A negative outcome under the declared search frontier is a honest
finding, not a failure of the search. The bound itself (no reproducer
within X) is a community-useful result.
