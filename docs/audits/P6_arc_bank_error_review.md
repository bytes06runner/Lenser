# Review of the protected error predictor and classifier comparison

[Methods](../research/P6_arc_bank_error.md) · [Development checks](../generated/P6_arc_bank_error.md)

## D-343

An independent review of the masks, covariance calculation, archive
identities and outcome counts matched the primary screen. The regression
uses no target count or simulator light as a donor. Unit tests compare
it with a constrained block solve, replace hidden values with missing
data, add a linear combination of trial patterns and check redundant
and saturated banks. The tests cover protection at a fixed fitted state.
A genuine perturbation can fall outside that span. Some refits changed
the sign of the paired response. The high-overlap predictor fails.
The regions had previously been selected using scores from both scenes.

## D-344

A separate reviewer verified local training file hashes and matched
scratch initializations. Another reviewer recomputed the ensemble scores
from the saved probabilities. A further check reproduced corrected and
spoiled counts and exact paired comparisons. The common horizon uses
the last zero-based history index of the shorter recipe, not the next
index. This corrects a preliminary off-by-one reading. The comparison
uses the same images as checkpoint selection. It cannot support a claim
against an external test result. No P3 checkpoint or held-out result changed.

## D-345 and D-346

Independent archive checks confirmed closure at every stored offset and
the largest absolute component counts. The fixed pool used its own image.
The crossed masks and operator replacements are diagnostic only. Keeping
all donors still fails the control and response criteria. Changes to
the constrained donor gain usually dominate the fit contribution in the
near subset. The gain itself depends on covariance and the template
subspace. This split cannot say which of those inputs is responsible.

These reviews independently checked code and archived arithmetic, not an
independent replication on new galaxies. No candidate is promoted.

## D-348

An independent recount confirmed the order weights, parent hash,
closure at every offset and the larger contribution at each nearest
trial. The [gain split](../generated/P6_arc_gain_inputs.md) compares
changes inside the regression. Its pattern bank includes the projection
through the exterior. The near sites repeat across noise streams.

## D-349

The independent review checked all exposure and site identities against
the D-343 and D-338 archives. It reproduced the control comparisons,
position counts, signed response checks and median drift. The empirical
second moment and centered covariance give the same optimum under the
mean constraint. Tests compare both against a block solve, permute and
repeat the bank, and check the single-pattern limit. None guarantees
that an actual simulated injection lies in the protected direction.

## D-350 through D-352

An independent reconstruction confirmed the global constraints and the
loss margins using exact arithmetic. Row elimination is incomplete.
A reviewer identified a paired-only contradiction independently. D-352
finds an interior weight automatically without supplying the sites or
weight. The [certificate](../generated/P6_arc_paired_bound.md) supersedes
the inconclusive paired-only row of the [simple screen](../generated/P6_arc_blend_bound.md).
Unit tests distinguish touching intervals from strict intersections.

A separate reviewer recomputed both [localization bounds](../generated/P6_arc_blend_position.md),
including tie handling and signs. The weaker bound allows the weight to
change even within the same image. These results cannot exclude methods
that produce new score maps.

## D-353

The independent reviewer reproduced the local-high comparisons from
the complete clean archive and checked the masks and ranks. Tests
compare each scalar prediction with a separate constrained solve on
an axial neighborhood, including one-sided edges and a permuted trial
order. The control error beat unchanged, self and hard high throughout
but lost to soft high throughout. The localization and preservation
screens failed. No independent-galaxy or blind performance claim follows.
