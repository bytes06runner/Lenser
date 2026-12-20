# Forward-response audit

## D-354

A pre-run method review checked ray origins, count scaling, nonlinear
deflections and the distinction between frozen and refitted light.
A separate read-only reviewer independently reconstructed eligibility
from D-338, checked the archive hash, nearest indices and digests,
recomputed quadratic identities and checked the archived joint terms
on both masks. The closest template agrees with D-338. The independent
review used stored numbers without regenerating the physics simulation.
The producer checks the full rendered change and a second interpolation
implementation. Tests compare triangular whitening with a direct solve.

The first summary lacked individual exceptions. The [revised tables](../generated/P6_arc_response.md)
now identify every non-improvement by galaxy, stream and site. Ratios
can rise when reference power falls. The mask dependence is substantial.
The light swap removes noise, regularization and representation error
together. Exterior counts can contain some injected signal. Views repeat
the same galaxies and locations. No out-of-sample or detection claim.

## D-355

A separate reviewer checked the predecision, matched the nearby rows
to D-354 and recomputed the [screen](../generated/P6_arc_spline.md)
from the D-355 archive. The original maps agree with D-338 at every
trial. Although cubic improved template fidelity, its distances tied
the linear refit throughout. Some control scores rose. Checks compare
the sparse cubic basis to independent spline sampling including boundaries,
blank held data and weights during fitting, and exercise score signs and
ties. No new held-out performance follows.

## D-356

A separate reviewer reproduced the [margin table](../generated/P6_arc_margin.md)
using linear programming instead of polygon clipping, including the
per-view bounds and the joint feasibility decisions. They matched nearest
indices to reported labels rather than rederiving coordinates. The D-354
review independently checked the same geometric selection. Unit tests
cover zero-area ties, a strictly interior solution and the cost sign.

## D-357

A separate reviewer matched the views to D-354, reconstructed the
native scores against D-338 and independently obtained all nearest
and added-center comparisons from the archived terms. They verified
that the supplied center is excluded from grid selection. The producer
also checks image-level closure and the signal bound. Tests include
a counterexample where direct noise changes the winning trial.

## D-358

An independent reviewer checked the producer chain, variance formula,
bound, selected contrasts and reconstructed score gaps against D-357.
The [table](../generated/P6_arc_separation.md) reproduced. The files
lack raw contrasts and filter weights, so the reviewer could not
independently rebuild absolute noise scales from JSON. Unit tests
compare with a direct projected covariance on a fixture. The target
sites share crops. The result describes fixed linear scores only.

## D-359

The reviewer independently reconstructed the squared budget and win
counts from the archived contrasts and inspected the QR check. Raw
operators are not archived. D-358 reports a median ratio. D-359
averages squared ratios, a different statistic. The no-halo rival is
a competing template in an injected exposure, not a negative control.

## D-360

Independent recomputation from the D-358 and D-360 files reproduced
every reported share. The disjoint sums reconcile with the earlier
contrasts. The review confirmed that the eligibility rule excludes
overlap with the exterior under the numerical blur footprint.

## D-361

A separate reviewer matched every target to D-355, checked exposure
identity, compared nearby distances to D-357 and reproduced the
[paired checks](../generated/P6_arc_eligible.md). Eligibility uses
only the blur geometry. Target and partner values do not enter the
exterior fit. The covariance nesting check was inspected in code and
was not independently rerun. Widening raised projected power while
median distance worsened against the same cubic basis.

## D-362

An independent calculation from D-361 and D-357 positions reproduced
the [detail rows and counts](../generated/P6_arc_increment.md), power
bounds and score sums. Subtracting a disk mean from scalar scores
cannot move a peak. Removing a common template direction would require
reconstructing the pixel templates and updating the cost as well.
The saved scores alone do not determine their cross-products.

## D-363

A code reviewer checked the target-first covariance factorization,
profile cost and separation of scoring from injected components.
A separate numerical review used the archived D-357 positions and
D-361 and D-363 records. It reproduced all [comparisons](../generated/P6_arc_common_mode.md)
including the distance medians. The improved within-tolerance view
also had a higher peak on the matched control. The fixed signed term
fell in every nearby view versus wide cubic. These sites were selected
earlier and the streams reuse galaxies. Neither a new detection rate
nor a controlled false-alarm rate follows from this check.

## D-364

A separate calculation enumerated rational breakpoints including
ties and endpoints instead of intersecting strict half intervals.
It reproduced the [winning limits and control signs](../generated/P6_arc_common_bound.md).
The nearest trial never wins uniquely. There is no positive
strength preserving every control peak or every fixed signed term.
This result is restricted to the archived score family.

## D-365

A reviewer checked the masking order, signed shift calculation,
whitening, rank and paired random frames. A separate numerical review
recomputed the [primary checks](../generated/P6_arc_grid_error.md)
from archived values and checked the identities and dimensions against
D-361 and nearest positions against D-357. It did not independently
render the galaxies or generate new random frames.

The production run matched both the exterior fit and the unshifted
source prediction, then recovered the D-361 wide cubic scores, costs
and signed components. At f18c177 we reran every forecast with
non-exterior observations replaced by missing values before the
forecast. Diagnostics were evaluated against the original observations
only after freezing predictions. The primary report matched byte for
byte. The post hoc repeat summary was added separately. Its grouping
requires both streams of the same galaxy and site. The sensitivity of
a frozen linear response cannot establish preservation under a refit.
