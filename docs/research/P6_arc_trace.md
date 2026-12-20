# Looking for a small halo in multiple distorted images

[Geometry](../generated/P6_arc_sector_trace.md) · [Protected prediction](../generated/P6_arc_protected.md) · [Joint evidence](../generated/P6_arc_joint_pixels.md) · [Review](../audits/P6_arc_trace_review.md)

A small halo bends light locally. If the source brightness S hardly
changes along the extra deflection, the leading change −∇S·δα is
small even at a bright arc. The calculation here evaluates the finite
difference S(β−δα)−S(β) on subpixels before optical blurring and pixel
integration. A visible lump in the background galaxy can mimic a
perturbation. A second image can help constrain the light only if it
provides relevant information.

[Koopmans](https://arxiv.org/abs/astro-ph/0501324) uses extended arcs
to probe perturbations of the potential. [Minor](https://arxiv.org/abs/2408.11090)
shows why subpixel integration matters in a specific lens.
[Hughes et al.](https://arxiv.org/abs/2403.04349) study source
complexity, while [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
study angular structure of the lens. Neither smooth-light fitting nor
source matching by itself guarantees an accurate mass model.

## D-335 — geometric coverage

Use the D-327 common exterior. Every candidate window and its full
optical guard, the central trial disk and original opposite region
are excluded before fitting. Reproduce the fit digest per exposure.
For each pair integrate the blurred source interpolation weights by
Jacobian sign, with the same normalization as [D-334](P6_arc_sector_release.md).
Compare histogram intersections after reversal, without reversal and
ignoring sign. The maximum includes the opposite partner.
It can only equal or exceed the opposite value by construction.
Check whether a unique positive best partner repeats under another
noise draw. Both views come from the same simulated exposure.

Independently match individual pixels using the original
[D-307](P6_arc_partner.md) reverse orientation, support and contrast
criteria. Keep the opposite region's budget cap. Match low overlap
pixels to high by fitted brightness and radius without replacement.
Achieved counts can differ between the enlarged pool and the original
region. Matching is approximate. The archive keeps pixel IDs and
covariates for audit. Only disks enter the next experiments.

## D-336 — protect the small trial within the donor update

Inspired by constrained filtering in a different problem
([Erler et al.](https://arxiv.org/abs/1809.06446)), require the source
update to ignore the modeled small halo direction on the donor pixels.
Use the same fitted ray map for both candidate masses. Subtract the
predicted response from exterior pixels from each held template.
Let A denote the trial disk, B the donors, W the predictive covariance
with lens parameters held fixed and C the joint predictive covariance.
For the small residualized template t and LLᵀ = W_BB, normalize
L⁻¹t_B to u. The constrained gain is

    G = W_AB L⁻ᵀ (I − uuᵀ) L⁻¹.

The ordinary gain omits the projection. Use the ordinary gain at
exactly zero template and no update without donors. Scale before
normalizing nonzero vectors. Apply G to both the residual and each
template. Propagate the full covariance

    V = C_AA − G C_BA − C_AB Gᵀ + G C_BB Gᵀ.

This ensures G t_B vanishes at the fixed fit. Whitening still changes
and the true perturbation can differ from t. The no-donor and self
arms use the common prediction and its response to reconstructed
light, respectively. Error comparisons use fixed context whitening.
Loss includes the propagated log determinant. Frozen and refit
projections follow the [sector definitions](P6_arc_sector_error.md).
No simulated components set a gain or determine a score.

## D-337 — can the donors contribute halo evidence directly?

For each hypothesis use identical pixels and covariance within the
arm. Whiten the residual and template in target-first order. Sum the
whitened residual-template product minus half the whitened template
energy. The first block reproduces the D-336 no-donor score. The
remaining rows give the incremental donor evidence conditional on
the target. This avoids counting correlated structure twice under
the working Gaussian model. Verify against a dense solve in detector
order. The score is conditional on fitted geometry and selected pixels.

Only after scoring, split the alignment into the smooth reconstruction
error, simulated signal and noise. Re-evaluate the trial profile at
the supplied center on the same disk for a shape comparison only.
A cosine describes alignment, irrespective of amplitude. It is undefined
at zero energy. These sites are previously selected, and several
near comparisons share images. No winner selection or detection
rate on new galaxies follows.

## D-338 — finer positions on the same pixels

[Fine maps](../generated/P6_arc_fine_disk.md). Use the measured native
pixel pitch to construct a Cartesian disk around each previous trial
center, bounded by the existing localization tolerance. This is a
local probe on previously selected sites. It may extend beyond the
original radial grid. Use the smaller mass and keep the chosen pixels,
source, mass model and covariance fixed within each arm.

The central template must reproduce its D-337 score and energy.
The position mixture is the log mean of the likelihood ratios on the
discrete disk. The position with the largest observed score is a
separate diagnostic. Only during reporting does the code use the
injection location to identify the nearest available trial. The
number of nearby comparisons exceeds the number of distinct galaxies
because of repeated masks and noise streams. Higher control scores
are warnings, not false-alarm rates at a calibrated threshold.

## Reproduce

Use the repository environment and local D-307 inputs. From the root,
regenerate the tables from the archived measurements with

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for run in sector_trace protected joint_pixels fine_disk; do
  .venv/bin/python "scripts/s3_arc_${run}_report.py" || exit 1
done
```

For numerical replication only, use clean checkouts at the indicated
commits, with the local simulation assets, parent files and an absent
destination. Do not overwrite the archived measurements.

| Step | Commit | Command |
|---|---|---|
| D-335 | fdbf660 | `caffeinate -i .venv/bin/python scripts/s3_arc_sector_trace.py` |
| D-336 | 0d59b63 | `caffeinate -i .venv/bin/python scripts/s3_arc_protected.py` |
| D-337 | cd8b34f | `caffeinate -i .venv/bin/python scripts/s3_arc_joint_pixels.py` |
| D-338 | 68c8088 | `caffeinate -i .venv/bin/python scripts/s3_arc_fine_disk.py` |

The remaining [frozen terms](../generated/P6_arc_fine_terms.md) and
[repeat check](../generated/P6_arc_fine_repeat.md) read the committed
D-338 maps. Run `.venv/bin/python scripts/s3_arc_fine_terms.py` and
`.venv/bin/python scripts/s3_arc_fine_repeat.py` in the same environment.

## D-339 and D-340 — why a finer map can still miss

The score decomposes exactly into signed contributions on a fixed
map. Subtracting the known simulated noise or smooth mismatch before
taking a new maximum changes only those terms. Neither operation
undoes the effect of noisy data on the lens fit or window selection.
Removing both still leaves template cost. This simulation diagnostic
tests if a useful ordering exists in the bank. It is unavailable in
an actual search.

A separate test averages the observed score of each trial over both
noise streams, then selects a position and computes a position mixture.
It uses no simulated subtraction. The streams share the galaxy and
can share a systematic reconstruction error. We compare against the
average central score and against the average single-exposure distance.

## D-341 — test a proposed offset on another exposure

[Cross-exposure table](../generated/P6_arc_repeat_transfer.md).
Run `.venv/bin/python scripts/s3_arc_repeat_transfer.py` from the
repository root in the same environment. This reads the fine maps
and their development parents without refitting.

Within each disk choose the highest observed score on one exposure.
Compare its score to the central score on the other exposure, then
reverse the roles. Move only when both differences are positive.
Of the proposed locations choose the one with the larger minimum
gain across exposures. Stay at center for an exact tie between
distinct proposals. The no-halo image runs the same rule independently.

For diagnosis only, evaluate each injected proposal on the paired
control at the identical offset in the other stream. An increase there
means a repeatable preference for the offset can exist without a halo.
The streams share the simulated galaxy and the proposals use both
exposures. Treat neither direction as an independent test. Compare the
same locations with the [averaged map](../generated/P6_arc_fine_repeat.md)
and [integrated scores](../generated/P6_arc_fine_disk.md).

## D-342 — which contributions explain repeatable preferences?

[Term table](../generated/P6_arc_repeat_terms.md). Run
`.venv/bin/python scripts/s3_arc_repeat_terms.py` from the repository
root. This uses the same development archives as the transfer test.
[Nightingale et al.](https://arxiv.org/abs/2209.10566) found that
changing the smooth mass model could remove apparent subhalo candidates
in Hubble imaging. [He et al.](https://arxiv.org/abs/2202.10191) tested
the effect of mass model assumptions in cosmological simulations.
These results motivate checking smooth residuals here. They do not
identify the source of the mismatch on these simulated galaxies.

For each score component, subtract its central value within each
exposure. Let a and b denote the resulting vectors over the same
noncentral offsets. Agreement is the signed inner product doubled and
divided by the sum of squared norms. Equivalently it is unity minus the
squared distance divided by that sum. It rewards agreement in amplitude
and shape. If both vectors vanish it is undefined. RMS is the square
root of the mean squared entry across both vectors. Summaries take
medians over sites, keeping overlap choices separate.

Then freeze each proposal. On the other stream remove one component
of its gain over center at a time. A positive gain is lost if the
remainder is nonpositive. This skips reselection and does not refit
the galaxy. Paired controls use injected proposals and their own
positivity mask. These are simulated diagnostics. Direct noise can
also affect fitted geometry, weights and selection indirectly.

In the high-overlap arm each positive near preference depended on
smooth mismatch. Removing the direct noise term alone preserved every
such preference. The dependence on mismatch was less consistent with
low overlap or without donors. A repeatable term need not be a halo,
and removing every repeatable term could suppress the genuine response.
We cannot yet attribute the smooth error to lens mass, source light or
optics separately.
