# D-434 · Review of correspondence and error accounting

**Scope.** Development simulations only. The [protocol](../research/P6_arc_correspondence.md)
was committed at 8c222a0 before replay. Producer e6f48bf, archive
f024bb3, reference and reporting checks b297f58. The parent
[D-433 report](../generated/P6_arc_detail.md) reproduced byte for
byte. The original search masks, fit identities, lens solutions,
directional losses and coverage were checked against the pinned
archive. All fits were retained. No access to the sealed holdout.

## Geometry and numerics

An independent code review checked the ray coordinates, blur
footprints, direction reversal and the translated source frame.
The padded forward calculation checks the smooth counts at simulator
sampling. The separate [ray check](../../scripts/s3_arc_correspondence_check.py)
compared the deflection calculation with lens-model ray shooting at
detector subpixels and exercised a nonzero source translation on
each development identity. It passed. These checks share the lens
library. They do not independently validate the physical simulator.

The finite grid reproduces the old overlap. The extended grid must
conserve optical mass and cannot reduce that overlap. The reported
mixed-parity flag concerns any support on both sides of the local
sign change. It is sensitive to faint wings. No parity cut is applied.
The partner comparison excludes ambiguous or unsupported maxima
and gives its denominator. It tests a pixel-level summary of the
ray footprint. Neither a disagreement nor nearby agreement by itself
decides if the underlying patch physically corresponds.

The conditional mean matched a block-precision solve. Conditional
quadratic forms and log determinants matched joint minus donor terms.
The validation-noise split retained its signed cross term. It leaves
noise in the conditioning observations. Unit tests cover clipped
support, partner changes, ambiguous assignments, unequal strip
sizes, excluded target data, invalid covariance and prior-use IDs.

A separate standard-library calculation on the result files,
without the producer or report imports, reproduced the
[partner counts and disk coverage](../generated/P6_arc_correspondence.md#best-donor-agreement),
equal-galaxy Q decomposition, and omission comparisons. The
quadratic term explains the worse shared log score. The determinant
term points weakly the other way. The galaxy with the largest Q
differs from the one with the largest raw squared error. Results
are descriptive. No independent sample size follows from the pixel
or draw counts. No new detector or localization result.

## Source identity audit

An independent metadata review cross-checked [prior use](../generated/P6_arc_source_inventory.md).
The [inventory script](../../scripts/s3_arc_source_inventory.py) uses
COSMOS identifiers rather than image indices. D-262 interleaving
and D-433 membership are checked. Teacher, comparison and bank
overlaps are set unions. Each K1 training manifest already contains
the entire packed residual from the D-265 location inventory.
Membership shows prior dataset inclusion. It does not establish
that the current local method trained on those objects or that a
particular weight update used an individual object.

The version of pack_stamps at 9368276 in
[src/lenser/sim/sources.py](../../src/lenser/sim/sources.py) skips
failed twin preparation. The pack record cannot diagnose individual
omissions. Do not count those catalogue entries as a fresh sample.
Prior-use exclusions suffice to exhaust this pack without inspecting
any unseen images. This is neither an exhaustive catalogue search
nor a cross-survey alias check. The [next gate](../research/P6_D435_plan.md)
requires both provenance and physical identity checks before reuse.
