# Does broader matching compensate for less lens information?

D-312 · [Replay](P6_arc_partner_wide.md) · [Incomplete attempt](../../results/p6/s3_arc_partner_wide_v1.failed_1797739057775985000.json). 5/32 original patches failed. All 27 completed originals reproduced the same fit records, masks and partner selections. Largest absolute change in a score, energy or prediction summary divided by one plus its original magnitude was 1.48e-10. Lens bounds reached in 32/32 replay fits.

Mean per-pixel loss differences. Negative favours the new comparison. Exterior is the new context minus D-307 context. Both compares wide with narrow at a common fit and budget. Wide only compares with context where narrow has no match. End to end compares wide with the old D-307 high arm including its fallbacks, so the fit and donor count can also change.

COSMOS | Scene | Patches | Bounds | Exterior | Both n | Both | Wide only n | Wide only | End to end n | End to end
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | control | 4 | 4 | +2.174488 | 2 | +0.127906 | 2 | -0.144556 | 4 | +4.396326
40818 | small | 4 | 4 | +1.939882 | 2 | -0.266426 | 2 | -0.127314 | 4 | +5.047622
135499 | control | 6 | 6 | +0.519975 | 6 | +0.087642 | 0 | N/A | 6 | +1.536751
135499 | small | 6 | 6 | +0.514458 | 6 | +0.159363 | 0 | N/A | 6 | +1.592216
38709 | control | 6 | 6 | +1.032280 | 6 | +0.087507 | 0 | N/A | 6 | +1.289461
38709 | small | 6 | 6 | +0.993072 | 6 | +0.352758 | 0 | N/A | 6 | +1.507965

Reused sites, control and injected means reported separately. No search rankings or rate estimates.
