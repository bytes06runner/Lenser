# Development review of the halo and lens overlap tests

## D-320

A separate review derived the rank-one formulas with the source-only
partner gain fixed. The implementation saves full exterior and target
inner products so that an exterior fit term can be measured separately
from the covariance adjustment. Both matrices are checked for symmetry,
finite entries and positive semidefiniteness to numerical tolerance.
Image, smooth, signal and noise projections must close. Control signal
columns are zero. Tiny tests include a partner, no partner, an injection,
a control and a direct dense covariance solve.

A first fixture used the wrong pixel count for the expected loss. The
corrected fixture uses the target mask. An unintended duplicate process
was stopped during input checking before numerical workers started.
Only the clean replay wrote the final record. An independent archive
calculation reproduced the D-319 endpoint scores and components and
D-318 losses under each prior, including the sign reversal and weak
effect at the other nearby disks. The reference scores are unchanged.

## D-321

An independent implementation using the archived products reproduced
the mixture scores, losses and failed decision. The exterior and
conditional terms add to the combined log contrast. The lens amplitude
is shared. Independent Gaussian integration on a fixture verified
the result with and without the extra mode. Replacing all diagnostic
component columns with nonfinite values leaves the image-only scoring
function unchanged. Producers still use the simulations for archive
checks, preselected disks and evaluation groups. This is an adaptive
development analysis.

The additional worst-control check matters. The recurring maximum
fell yet other sampled maxima grew. The test suite exercises a case
where that single change disqualifies the candidate.

## D-322

A static review checked the original masks, mass ordering, physical
template definitions, conditioning and equal-weight log mean. A
separate archive recount confirmed bank membership, original centre
reproduction, likelihood-ratio averages, per-galaxy maxima and both
nearby checks. New tests compare against a direct generalized
least-squares solve on the stacked exterior and donor-adjusted
target. They exercise excluded duplicates, singleton equivalence,
permutation invariance, common shifts and an apparent gain from a
larger decrease on the paired control.

The unchanged primary null loss is structural. Some neighbouring
disks share many trial locations. Results depend on the discrete
grid and original tolerance. D-321 informed the D-322 choice. Neither
screen is a confirmatory test. The only improved primary paired change
came with a lower absolute injected score. Neither candidate passes.

## D-323 and D-324

A separate archive calculation used the reported nearest identifiers
to verify the local small-mass winners, paired and absolute ranks,
and injected winner versus nearest margins split by region. The
winner in the control need not be the injected winner. Both are
reported. The original tolerance was checked separately from exact
nearest-point agreement. All comparisons use adaptive development
sites. They do not establish whether a detector could pick the
right patch on a fresh galaxy.

## D-325 and D-326

An independent recount using the stored nearest identifiers checked
parent hashes, every nearby small-template position score, original
centre terms against D-320 and the reported D-324 margin split.
The dominant smooth preference agrees. This cannot isolate the
physical origin of every residual. The operator depends on the
particular exposure and the winning alternative was selected using
the injected image.

D-326 reselects winners after omitting each signed term on the
archived fits. A separate standard-library recount checked the
injected winner identifiers and exact nearest counts. A fixture
checks a change in the winner across interventions. Each intervention
keeps the signed cost and the noisy expansion point. These
subtractions are retrospective. The radius check on controls uses
their paired injection coordinates and is not a false-positive rate.
The original search, calibration and sealed holdout remain unchanged.
