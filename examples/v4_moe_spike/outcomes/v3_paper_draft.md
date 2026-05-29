# v3 Paper Draft

Generated UTC: 2026-05-12T22:39:15Z

## Scope

This draft integrates the ratified R-series reproducer hunt with the Z7/Z8 cascade-spike disconnect analyses. It does not modify v1/v2 sealed files and does not start Z10.

## R-series outcome

### R3

- Decision: `LOCALIZED_SINGLETON_PROCEED_TO_R2`
- Targeted pass: `False`
- Spike events total: `1`
- Targeted spike events excluding known seed 201 step 9915: `0`
- GPU hours estimate: `5.703825301286111`

### R4

- Decision: `LOCALIZED_SINGLETON_PROCEED_TO_R2`
- Targeted pass: `False`
- Spike events total: `1`
- Targeted spike events excluding known seed 201 step 9915: `0`
- GPU hours estimate: `6.267332915090277`

### R5

- Decision: `LOCALIZED_SINGLETON_PROCEED_TO_R2`
- Targeted pass: `False`
- Spike events total: `1`
- Targeted spike events excluding known seed 201 step 9915: `0`
- GPU hours estimate: `9.0433100042025`

## Z7 cascade-spike correlation

- Status: `completed_with_R_series`
- Config count: `18`
- Spike-positive config count: `8`
- Total spike events: `8`
- Report SHA256: `daca6f0b8fe306c4c9f61ba9977f976ab416917e7a8dee4cb45a649ef844be09`

## Z8 per-axis decomposition

- Status: `completed_with_R_series`
- Axes: `capacity_factor, layers, lr, n_experts, params, tokens_per_run, top_k, z_loss`
- Report SHA256: `46fdd0d0a7cd95d2bab72648fb96870a93ba44addbc2070b5ea7cb6d08ab3d51`

## Interpretation placeholder

R-series and Z7/Z8 evidence should be interpreted against the sealed v3 preregistration. If all R3/R4/R5 targeted passes are false, the current evidence strengthens the localized data-cursor event interpretation and justifies proceeding to gated Z10 before final paper claims.

## Next gate

Z10 remains blocked until this Z9 draft is reviewed and STATUS marks Z7/Z8/Z9 complete. If any R-series phase has `targeted_pass=true`, do not start Z10; switch to recipe-paper path instead.
