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
