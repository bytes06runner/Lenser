# D-416 · Can the original search locate the halo with its fit held fixed?

## Plan before reading outcomes

[D-415](P6_arc_lens_margin.md) held the prediction fixed only in a
correction. Here we ask what would happen if the halo could not
change the original J prediction, the original J filter or either.
[Despali et al.](https://arxiv.org/abs/2111.08718) study how source
structure and lens configuration affect sensitivity. [O'Riordan et al.](https://arxiv.org/abs/2211.15679)
estimate position-dependent sensitivity in Euclid-like simulations.
Their detection thresholds and mass definitions do not calibrate
our nearest-grid test. Keep each disk visible.

Use every D-414 paired projection. C denotes the matched control
fit and I the fit with injection. Let M_pf be the joint smooth score
with prediction p and filter f. H_f is the direct halo projection
under filter f. Form both H maps and all four M_pf + H_f maps
before accessing position labels. The original is II. CC adds the
simulated halo to a fixed no-halo reconstruction and filter.
CI replaces only the prediction. IC replaces only the filter.
The direct maps remove the entire smooth residual by construction.

[D-408](P6_arc_refit_blend.md) evaluated the direct projection using
the injected fit and recombined exposure pairs. The new comparison
crosses scene fits without blending exposures. Check II, H_I and
the actual no-halo M_CC against the archived endpoints, including
leaders and energies through D-414. Check CC minus M_CC equals H_C.
Keep the same M_CC reference for the four full maps. Report its
maximum including zero and whether a nearest win clears it. The
crosses depend on a known twin. They do not define a new detector.
Controls for a pure direct-only map are undefined here.

## Readouts

Record the unique positive nearest win, regional win and offset,
the strongest non-target trial or zero, the gap and every tied
leader. Compare full and direct margins at the same filter. At
the direct map's strongest rival, split the full minus direct gap
into the smooth target-minus-rival contrast and the cost of a new
rival. Average tied old rival contributions. Check closure with
the moving maximum. Use inherited tie rules and D-414 tolerances.
Check the sign of the mean change relative to II with each galaxy
omitted. Weight pairs within disks, disks within galaxies and
galaxies equally. Count gains, losses and disks winning on both
pairs. Show all and nearby separately. No additional draws, new
alarm thresholds, tuning or holdout.

If CC misses where H_C wins, a smooth residual already present in
the control can obscure the location. If H_C and H_I both miss
on both pairs, inspect the physical pattern and grid ambiguity
before targeting reconstruction alone. The direct terms still use
estimated shapes and weights. They are not exact physical templates.

## [Findings](../generated/P6_arc_lens_freeze.md)

For these nearby disks, the two direct maps agree on which nearest
points win. Both exposure pairs locate 135499/113 and 38709/210
when only the injected light is scored. Adding the smooth residual
removes these wins, including when both prediction and filter were
built without the halo. A mismatch present even in a no-halo fit
can therefore defeat localization in this experiment. Changing
the response of the fit to a halo alone cannot address it here.

The average nearby smooth contrast against the original direct
rival is positive. Once all rivals can compete, the switch cost
more than offsets it. This is an accounting identity. It does not
identify why a particular rival wins. For both CC and IC the sign
of the mean nearby margin change versus II depends on which galaxy
is omitted. No full map earns a nearest win anywhere on the roster.

At 135499/114 the direct maps consistently prefer the same neighbor
under both filters. That neighbor is inside the old radius. Exact
nearest-trial failure here differs from a distant false peak. The
evidence does not distinguish off-grid sampling from an imperfect
physical pattern. A direction outside the nearby group can win the
nearest available trial and remain far from the injection.

Run the [report](../../scripts/s3_arc_lens_freeze_report.py) at
6817716 with the [D-414 archive](P6_arc_lens_cross.md) at 25fb6ca.
Compare stdout to the generated file.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_freeze_report.py
```
