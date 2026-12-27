# D-433 · Can the other arcs predict missing source detail?

**Proposed development test. Nothing has been fit or selected here.**

[D-431](P6_arc_lens_null.md) removed the direction where two
predictions disagree. [D-432](P6_arc_lens_square.md) ruled out
retuning that direction on the saved pairs. Neither tests whether
both fits missed the same source structure. Do not assume that
shared errors are necessarily caused by the source. Geometry and
optics can also create them.

## Evidence and distinction

[Karchev et al.](https://arxiv.org/abs/2105.09465) model correlated
source light with a pixel-aware Gaussian process.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) discuss
the degeneracy between source structure and potential perturbations
and the influence of regularization. These papers motivate a test
of a correlation model, without establishing an improvement here.
Read D-317, D-335 to D-337, D-365, D-398 and D-402 first. Earlier
donor and grid experiments already tested location matching and
changes to the reconstruction. The new question is whether a
small, shared field of source detail predicts **unseen exterior
measurements** better than unshared detail of the same marginal variance.

## First deliverable before any detector change

1. Restore the same D-407 development roster, starting with
   scripts/s3_arc_positive_pilot.py and scripts/s3_arc_exterior_warning.py.
   Verify the archived Native draws and mask hashes. Keep original
   held pixels out of every fit and design decision. Within the
   exterior make additional validation regions using geometry only.
   Exclude overlapping blur footprints. Refit normalization, lens,
   source, variance and ray matching without the validation pixels.
   Do not reuse a full-exterior fit for these folds. Verify by
   replacing held and validation values before fitting.
   Split the remaining exterior again. Fit the base on F only,
   and reserve disjoint donor pixels T for the conditional update.
   Compute predictions for T and V jointly given F. Never condition
   a second time on raw in-sample residuals from the base fit.
2. Work in source coordinates. Map the measured rays back through
   the fitted smooth lens, integrate subpixels, then blur. Let B
   be a low-rank source detail basis transported by those operations.
   Compare a shared coefficient vector across distinct arc views
   against independent copies per view. Preserve the within-view
   covariance, including at boundaries. Define views by geometry
   and exclude mixed blur supports before either fit. Use the same
   visible pixels, rank per view and prior for both. Include Native.
   Fix the base, masks, noise, marginal detail covariance and tuning
   budget. Change only cross-view detail covariance. Report effective
   degrees of freedom since total flexibility can differ. Record
   coverage and fail closed if no disjoint partners exist.
3. For a fixed fitted base, use residual r, training indices T,
   validation indices V, and positive definite covariance C of
   residuals plus the transported field. Predict the residual by
   C_VT solve(C_TT,r_T), with conditional covariance
   C_VV − C_VT solve(C_TT,C_TV). Keep the noise and background
   model consistent. Do not count the same fitted pixel twice as
   independent evidence. Treat the conditional covariance as a
   working model. Define fold Native as the same conditional update
   using only the base joint predictive covariance given F. Include
   the base cross-covariance even at zero detail. This comparator
   differs from the archived full-exterior detector. Require zero
   detail to reproduce the fold Native mean, covariance and log
   score. Check the low-rank implementation against a dense fixture
   and compare shared versus
   unshared fields on deliberately matched and mismatched rays.
4. Before scoring, commit the fold definitions, basis, physical
   scale, prior, treatment of the fitted residual covariance and
   stop rule. Set minimum paired coverage, weighting, improvement
   tolerance and handling of failed folds in advance. Require identical
   evaluation support. Use exterior-only nested validation if any tuning
   is unavoidable. Report validation squared error and predictive
   log score including log determinant, per scene, fold, galaxy
   and galaxy omission. Compare with both Native and unshared
   detail. Do not tune on known injections. Keep the matched
   control and injection in the same galaxy group.

## Conditions for further work

Proceed to a separate localization screen only if shared detail
improves both scores against both comparators on the predeclared
group and each galaxy omission, with meaningful paired coverage.
No improvement or missing coverage is a result. Check geometry
or optical mismatch before increasing source flexibility.
For a candidate correction, propagate the exterior halo change
through the new predictor as well. Compare finite injected response
with the frozen-filter derivative and check control peaks, signed
transfer, paired lift, margins and locations under the D-429 gates.
A better light fit alone cannot justify adopting a detector.

No sealed data. Use sequential local batches, one worker pool
at a time. Do not edit code during a replay. Check scientific
dependencies, estimated cost and data access before considering
a larger job. No new training, external submission or paper claim
follows from this plan.
