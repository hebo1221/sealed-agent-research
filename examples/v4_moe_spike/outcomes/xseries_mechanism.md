# X-Series Mechanism Draft

Generated UTC: `2026-05-13T15:45:56Z`

## Summary

X-series tests Theory F: the seed-201 step-9915 loss spike is driven by a natural toxic batch interacting with a receptive routing state.

The natural seed-201 batch is sufficient to induce spike-equivalent loss on seed-202 state, while a simple repeated-token prefix injected into seed-202's natural batch is not sufficient. Theory F therefore narrows from repeated token alone to natural toxic-batch context plus model state. Reverse sanity supports data specificity: seed-202's non-toxic batch does not spike on seed-201 state.

## X1 Batch Forensics

- Seed 201 step 9915 longest repeated-token run: `37`
- Other seeds' longest runs at step 9915: `[3, 5, 3, 2]`
- Seed 201 raw batch SHA256: `eeb2e69f315ccaf3ba03496816ee1f4068b97f23c0feaf8cdaf8f312a43da0e3`
- Key interpretation: the spike-local seed is also the only seed with an extreme repeated-token run in the target batch.

## X2 Forward Transplant

- Control: seed-202 natural step-9915 batch on seed-202 state.
- Treatment: seed-201 toxic step-9915 batch on seed-202 state.
- Control loss: `4.2143`
- Treatment loss: `6.1374`
- Ratio: `1.4563`
- Verdict: `DATA_TRIGGER_SUFFICIENT`

X2 passes the registered sufficient-data criterion because treatment loss exceeds 5.0 while control loss remains below 5.0.

## X3 Receptive Window

Receptive threshold step: `100`

- State after 100 steps: toxic loss `9.2403`, spike-equivalent `True`
- State after 1000 steps: toxic loss `7.0818`, spike-equivalent `True`
- State after 5000 steps: toxic loss `6.2437`, spike-equivalent `True`
- State after 9000 steps: toxic loss `6.1337`, spike-equivalent `True`
- State after 9915 steps: toxic loss `6.1374`, spike-equivalent `True`

The toxic natural batch is spike-equivalent across all saved seed-202 states, including the earliest checkpoint tested.

## X5 Synthetic Toxic

Synthetic repeated token 764 prefixes did not reproduce the transplant loss.

- Synthetic N=10: loss `4.2138`, spike-equivalent `False`
- Synthetic N=20: loss `4.2132`, spike-equivalent `False`
- Synthetic N=30: loss `4.2128`, spike-equivalent `False`
- Synthetic N=37: loss `4.2124`, spike-equivalent `False`
- Synthetic N=50: loss `4.2112`, spike-equivalent `False`
- Synthetic N=65: loss `4.2105`, spike-equivalent `False`

Threshold repeat length: `None`

This rejects the simplest repeated-token-count-only version of Theory F.

## X4 Reverse Sanity

- Batch: seed-202 natural step-9915 batch.
- State: seed-201 step-9914-equivalent state.
- Loss: `4.3265`
- Verdict: `REVERSE_SANITY_PASS`

## Current Interpretation

The v2/v3 LOCALIZED_SINGLETON pattern is best explained by a natural batch-level data trigger rather than an architecture-wide multi-seed instability. The trigger is not captured by a naive synthetic prefix replacement, so the mechanism likely depends on the surrounding natural sequence context, target alignment, or batch mixture in addition to the repeated-token run.
