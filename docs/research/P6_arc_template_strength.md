# D-376 · Is the halo distortion too strong or the wrong shape?

[Build plan, branch A](P6_D375_plan.md) · [D-375](../generated/P6_arc_wide_rerank.md)

## Why separate the questions?

[Erler et al.](https://arxiv.org/abs/1809.06446) discuss response to a
known template in the presence of contamination. A scalar can rescale
that template but cannot rotate it. [Minor et al.](https://arxiv.org/abs/1612.05250)
show why the mass constrained by lensing and the inferred total mass
need care. [Tsang et al.](https://arxiv.org/abs/2401.16624) find strong
dependence on concentration and resolution. Our multiplier changes
neither the halo profile nor the length scale of its deflection.
It cannot be read as a mass estimate. A larger searched peak also
requires new calibration before any detection claim, as motivated by
[Gross and Vitells](https://arxiv.org/abs/1005.1891).

## Choices before calculation

Replay the entire D-375 table. Use every wide cubic control and
injection, original supports, grid, scene identities and fitted
operators. Preserve D-373 numerical ties on displayed map rankings.
Use the inherited nearby subset for the decision. Report other
sites separately. Keep observational scores separate from the isolated
simulated signal plus cost. The latter still depends on noisy fits.

For trial k use D-361 energy E and linear term q. Sum the saved
smooth, signal and direct noise projections for observed q. Use only
the signal projection for isolated q. In both cases verify the score
q − E/2 against D-375. Take exact fractions of each stored binary
term before summing and differencing for feasibility. Strength a
applies to the predicted halo template. D-374 scaled the error instead.

- Fixed. Reproduce the original rankings at a = 1.
- Shared within a map. A unique nearest winner j at a positive
  strength requires a (E_k − E_j) > 2 (q_k − q_j) for every rival k.
  Beating the absent halo also requires −a E_j > −2 q_j. Intersect
  strict bounds, retaining ties as exclusions. Report feasibility
  separately without and with the null, and intersection across all
  nearby maps. No oracle-selected strength enters a detector.
- Profiled. Each trial maximizes a q − a² E/2 over a ≥ 0. For E > 0,
  the maximizer is max(q, 0)/E and peak max(q, 0)²/(2E).
  A zero template must have zero response. Its score stays zero
  with multiplier undefined. Keep ties with the null. Report nearest
  wins, wins above zero, radius, and control peak changes. A score
  above zero is only a preference over the null. No search cutoff.
  Report weak-template diagnostics including minimum positive norm
  and largest multiplier. A profiled peak cannot decrease in exact
  arithmetic since the fixed strength is available.

In the isolated injected map let D be the simulated response power
stored as wide. Require q² ≤ DE within numerical precision. For
nonzero norms, report cosine q/√(DE), norm ratio √(E/D) and optimal
multiplier. Squared distance satisfies D + E − 2q = ||d − w||².
With a free nonnegative amplitude the score becomes D times half
the squared positive cosine. A better aligned rival can thus win
even after rescaling. Compare the nearest, strongest fixed rival
and strongest profiled rival on the same map. Undefined directions
and ties provide no evidence for a shape advantage.

If a rival still has strictly greater positive alignment on any
nearby isolated map after profiling, take branch B of the plan
and examine physical template fidelity. If every isolated nearest
wins above zero after profiling, assess whether shared scaling
suffices and follow branch C for residual observed instability.
Keep ambiguous cases explicit. Neither outcome licenses a new
detector, fresh sample or holdout access.

## Outcome

[Generated comparison](../generated/P6_arc_template_strength.md) · [Independent checks](../audits/P6_arc_template_strength_review.md)

On the observed maps the nearest trial never wins among the nearby
pairs. Every interval for a shared positive multiplier within a nearby
map is empty, even without requiring a positive score. Fitting an
amplitude per trial changes some winners without improving the nearby
nearest or radius totals. Every observed control maximum rises. Since
zero amplitude is available, a negative control peak cannot remain
negative. The changes do not count false alarms.

For the isolated comparison the same alternative trial beats the
nearest in both views of the remaining difficult site. The bounds
conflict even within each view. That alternative has a larger energy
penalty, yet a stronger linear match and a greater cosine. The nearest
template is weaker than the injected response there, but rescaling
cannot fix its ranking. Both competing locations are within the
allowed distance. This is a local alignment discrepancy on selected
simulations, with no demonstrated improvement in a blind search.

## Reproduce

With full Git history at 68d5143 or later and the [thread limits](../HANDOFF.md)
use the archive-only report command below. The script verifies the
D-375 table in memory before calculating the new comparison. It needs
no new model, image or GPU job.

```sh
.venv/bin/python scripts/s3_arc_template_strength.py
```

## D-377 proposal · Identify where the mismatch enters

Follow [branch B](P6_D375_plan.md#b-which-physical-changes-are-worth-trying).
Adapt [D-357](../../scripts/s3_arc_oracle_grid.py) to the actual D-361
[wide cubic operator](../../scripts/s3_arc_eligible.py). The earlier
target-only result cannot supply the wide-support counterfactual.

- Before running, specify the comparison, verify availability and
  digests of the development assets, and decide compute placement
  from measured costs. Do not replace unavailable inputs with sealed
  data. Preserve the original cubic source when building the padded
  reference. Verify the native maps, fitted operators, and all D-376
  responses before interpreting changes.
- Keep exterior and eligible masks, grid, covariance, noise, fits
  and control pairing fixed. Separate pixel integration and padding
  from the changes due to source light, ray mapping and halo profile.
  Cross fitted versus supplied ingredients, anchoring displacements
  to the same source origin. Use simulator information only in
  diagnostic arms. Where applying a supplied profile to a control,
  use the matched injection's profile and label that dependence.
- Compare every trial in identical whitened coordinates. Require the
  supplied response at the exact injected center to reproduce the
  projected injected difference when all physical ingredients match.
  Keep that center out of the grid rankings. If closure fails, check
  units, signs, pixel shifts, sampling and convolution before proceeding.
- Report the nearest, the D-376 rival and the newly strongest rival.
  Retain every site and report controls. If the fully supplied grid
  still prefers a neighbor despite exact-center closure, compare
  spatial sampling and the local distinguishability of the two
  deflection patterns. A physically closest trial need not be the
  closest in image space. If an ingredient restores alignment, check
  its effect across all pairs and interactions before proposing any
  image-only change. Leave observed rank stability to branch C.
