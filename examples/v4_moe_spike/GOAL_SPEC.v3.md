# GOAL_SPEC v3 - Integrated R-Series + Z-Series

## 0. Why v3 exists

v1 Phase 0b failed. v2 Z1+Z2 failed to find G1_PASS reproducer; three Z2
configs reached G1_PARTIAL with exactly 1 spike at seed 201 step 9915.

codex began an autonomous reproducer hunt in v3 (R0/R1/R2) and produced
the key empirical finding: those three v2 partials are a single
data-cursor-localized event tied to seed 201. The cascade machinery is
active across the v2 frontier but does not propagate to architecture-driven
spikes within tested axes.

v3 ratifies the autonomous R-series and adds a formal Z-series of
GPU-free analyses plus a targeted Z10 4090 sweep of v2-frontier regions
left unexplored by v2 selection rule. Together they answer: is the cascade
fundamentally disconnected from spike emergence at this scale, and are
there missed frontier corners that would have produced a real reproducer?

## 1. Thesis (v3)

> The v2 partial spikes are localized to seed 201 step 9915 data-cursor
> singularity. Cascade activity at v2 frontier does not propagate to
> sealed-detector spikes by architectural means. Targeted stressor and
> frontier configs (R3-R5 plus Z10) close the v2 frontier as either
> producing a true multi-seed reproducer or empirically exhausted.

## 2. Inheritances (sealed, unchanged in v3)

From v1 and v2:
- spike_definition (binary detector)
- cascade_score formula and EMA alpha
- 4 outlier definitions
- secondary_observable loss_jump_continuous
- search_axis_hard_caps for params, layers, n_experts, top_k, z_loss, lr, tokens_per_run
- per_config_g1 labels

## 3. New axis added in v3

- capacity_factor with baseline 1.25 and values {1.0, 1.25}. Hard_min 1.0.
  Not in v2 scope.

## 4. R-series (ratified pre-seal + planned)

### Ratified pre-seal

R0 known-event rerun: deterministic reproduction of Z2_P3 seed 201 step
9915 spike confirmed.

R1 seed-neighborhood (seeds 199-203, P3 config): seed 201 spiked, others
did not. Verdict: LOCALIZED_SINGLETON.

R2 z_loss=0 stressor: same localization preserved. Verdict: z_loss removal
does not generalize.

### Planned (on 4090, after this seal commit)

R3 capacity_factor=1.0: ~5.5 GPU-h, seeds 199-203, P3 config + cap=1.0.
R4 top_k=2: ~5.5 GPU-h, seeds 199-203, P3 config + top_k=2.
R5 n_experts=32: ~5.5 GPU-h, seeds 199-203, P3 config + n_experts=32.

Acceptance per R3/R4/R5: >= 2 spikes among seeds 199-203 excluding the
known seed 201 event -> multi-seed reproducer found.

## 5. Z-series (planned)

### Z7 cascade-spike correlation (DGX Spark, GPU-free)

Pearson/Spearman correlation, ROC, scatter plot. Deliverable:
research_v4/reports/phase_z7_cascade_spike_correlation.json plus
research_v4/figures/fig_cascade_spike_disconnect.png.

### Z8 per-axis decomposition (DGX Spark, GPU-free)

Per-axis response curves. Deliverable:
research_v4/reports/phase_z8_per_axis_decomposition.json plus
research_v4/figures/fig_per_axis_response.png.

### Z9 v3 paper draft (DGX Spark, GPU-free)

Integrate R-series + Z7 + Z8 into research_v4/reports/v3_paper_draft.md.
v2 enhanced_negative_paper_draft.md remains untouched.

### Z10 targeted 4090 sweep (4090, gated)

A8 layers=12, A9 layers=16, K1 all-axes-hard-max. Each x 4 seeds 301-304.
Budget cap 100 GPU-h. May reduce config set post-hoc if R-series finds
reproducer, but not skip the phase.

## 6. Architecture

- DGX Spark: codex orchestrator + Z7, Z8, Z9 (GPU-free)
- 4090: R3, R4, R5, Z10
- No mixing within a phase

## 7. Stop conditions

1. R3/R4/R5/Z10 finds G1_PASS reproducer -> recipe paper (positive)
2. None find G1_PASS -> triple-strengthened negative paper
3. Budget exhausted -> halt at hard_max

## 8. Reporting

After each phase: update research_v4/reports/STATUS.json with phase
outcome, gpu_hours, draft SHA.
