# Null Result Draft: Nano-MoE Natural-Regime Spike Base Rate

## Claim Status

This draft records the Phase 0b go/no-go result for the preregistered
DeepSeek-V4 loss-spike mechanism study. Under the preregistered natural-ish
Nano-MoE-LM regime, the experiment did not reproduce the required loss-spike
base rate.

## Preregistered Gate

Phase 0b G1 required at least 2 spike events across seeds {1, 2, 3, 4}, using
the sealed spike definition in `research_v4/reports/preregistration.v1.json`.

The executed condition was:

- model: Nano-MoE-LM, 39,224,064 parameters
- layers: 4
- d_model: 256
- n_heads: 4
- seq_len: 512
- vocab: GPT-2 50257
- MoE every layer
- n_experts: 8
- top_k: 1
- expert_hidden: 1024
- SwiGLU expert, no clamp
- router: sigmoid score with top-1 routing
- z_loss: 0.001
- capacity_factor: 1.25
- dropless: false
- optimizer: AdamW, beta1=0.9, beta2=0.95, eps=1e-8, wd=0.1
- lr: 6e-4, warmup 1000, cosine decay target 6e-5 over 50K steps
- seeds: 1, 2, 3, 4
- tokens_per_run: 200,000,000
- batch_tokens: 65,536

## Data

FineWeb-Edu `sample-10BT` was downloaded and tokenized locally with the GPT-2
tokenizer into non-streaming uint16 shards under:

`/work/v4-ref/data/fineweb_edu_10bt/`

The full Hugging Face `sample-10BT` source was exhausted. The observed local
token count was 9,953,989,333 tokens, 46,010,667 below the nominal 10B target.
No padding, duplication, synthetic data, or extra corpus top-up was added.

## Result

The Phase 0b run completed all four preregistered seeds.

| seed | tokens | steps | detected spike events |
| --- | ---: | ---: | ---: |
| 1 | 200,000,000 | 3,052 | 0 |
| 2 | 200,000,000 | 3,052 | 0 |
| 3 | 200,000,000 | 3,052 | 0 |
| 4 | 200,000,000 | 3,052 | 0 |

Total detected spike events: 0.

Phase 0b G1 therefore failed.

## Interpretation

The preregistered natural-ish 39M-parameter Nano-MoE-LM regime did not produce
the minimum base rate needed to continue the original causal mechanism plan.
This rejects the practical H_repro gate as stated for Phase 0b. The study
should not proceed to Phase 0c, Phase 1, or replay-fork causal claims under
the original thesis without a new preregistration.

This is a null result, not evidence for the closed-loop spike mechanism. The
honest conclusion is that the configured microscope-scale regime did not show
the predicted natural loss-spike phenomenon.

## Evidence Files

- `research_v4/reports/phase0b_summary.json`
- `research_v4/reports/phase0b_basesweep/seed_1/loss.csv`
- `research_v4/reports/phase0b_basesweep/seed_1/cascade_metrics.csv`
- `research_v4/reports/phase0b_basesweep/seed_1/spike_events.json`
- `research_v4/reports/phase0b_basesweep/seed_2/loss.csv`
- `research_v4/reports/phase0b_basesweep/seed_2/cascade_metrics.csv`
- `research_v4/reports/phase0b_basesweep/seed_2/spike_events.json`
- `research_v4/reports/phase0b_basesweep/seed_3/loss.csv`
- `research_v4/reports/phase0b_basesweep/seed_3/cascade_metrics.csv`
- `research_v4/reports/phase0b_basesweep/seed_3/spike_events.json`
- `research_v4/reports/phase0b_basesweep/seed_4/loss.csv`
- `research_v4/reports/phase0b_basesweep/seed_4/cascade_metrics.csv`
- `research_v4/reports/phase0b_basesweep/seed_4/spike_events.json`

## Next Direction

The next paper direction is a null-result report: the scale-invariance
hypothesis failed under the preregistered natural-ish Nano-MoE setting. Any
attempt to force spikes by escalating hyperparameters would violate the sealed
pre-registration and is out of scope for this result.
