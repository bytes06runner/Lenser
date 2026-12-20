# Review of partner geometry and small-halo tests

[Methods and reproduction](../research/P6_arc_trace.md)

## D-335

The design review checked the older wide-mask failures and common
exterior requirement. An independent archive recount confirmed the
orientation comparisons, best-partner stability, available cases and
shared pixel IDs. Common IDs do not imply identical donor sets. The
original disks already had partners. Enlarging their pool also
changes the achieved sample size in some cases. Do not attribute
every change to ray geometry.

A name collision during initial implementation caused an import error.
The existing trace source was restored byte for byte before any run.
The write guard then rejected a previously used destination. The new
producer and output have separate sector names. Both earlier files
are unchanged.

## D-336 and D-337

A separate reviewer derived the same constrained gain and full
propagated covariance. Unit tests compare the gain to a constrained
linear system and compare the conditional evidence to a Schur
complement calculation. Empty and single-pixel donors are tested.
Independent archive recounts matched the D-336 control and near
criteria and D-337 comparisons. All central score components close.
Both proposals fail. Near comparisons involve repeated disks and
noise streams from a subset of the design galaxies. The saved score
summaries support recounting but complete recomputation of the
predictive matrices requires running the numerical producers.

A larger simulated signal contribution is not sufficient evidence of
improved localization. In the joint calculation the smooth term also
moved against the small template. Cosine at a supplied position is
a simulated diagnostic only.

## D-338 through D-341

The fine map reader verifies the source archives, exposure identities,
site order, grid geometry, score sums and parent center scores. Separate
archive arithmetic agreed with the central scores. A separate reviewer
recomputed the [term interventions](../generated/P6_arc_fine_terms.md)
and [averaged exposures](../generated/P6_arc_fine_repeat.md) from saved
values and development parent positions. All printed comparisons agreed.
Subtracting terms from a fixed score retains the original noisy fit.

Another independent recount matched every summary arm of the
[reciprocal test](../generated/P6_arc_repeat_transfer.md), including
the paired control at the injected proposal. In the high-overlap arm
the accepted near moves were farther from the injection. Positive
changes on controls are relative to their centers, not thresholded
alarms. Selection uses the same exposures in reverse, so transfer
directions cannot be treated as independent trials. These checks
verify archived calculations only. No new galaxy or sealed test was used.

## D-342

A separate reviewer reconstructed every high-overlap row of the
[term table](../generated/P6_arc_repeat_terms.md) directly from the
archived fine maps. Scores, site medians, opposite-exposure gains,
injection-selected control offsets and removal counts agreed at printed
precision. Unit tests check sign, unequal amplitudes, zero energy,
center subtraction and swapped streams. For the high-overlap near
sample, deleting the injection contribution alone preserved the
directions with positive gain. A highly repeatable injection component
therefore need not determine the selected peak. Fixed-proposal evidence
cannot predict a new detector's ranking after a refit.
