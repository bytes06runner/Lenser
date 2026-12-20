# Does the predicted distortion resemble the injected distortion?

## D-354 — physical response on existing development images

[Despali et al.](https://arxiv.org/abs/2111.08718) motivate comparisons
at fixed positions. [He et al.](https://arxiv.org/abs/2202.10191) and
[O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714) motivate checking
the smooth deflection model. This experiment shares their concern about
ambiguous lens structure. Its selected simulated disks cannot reproduce
a survey sensitivity map or establish a lower detectable mass.

D-269 measured penalized loss on different fits. D-295 moved the light grid.
D-317 changed the residual predictor while holding templates fixed. D-339
removed additive score terms. Here we change the template itself while
holding the map from exterior to hidden pixels fixed within a comparison.
The native template already uses a finite displacement. Write it as
T = B[S(β − α) − S(β)], with blur and integration B, source light S,
smooth rays β and halo deflection α. The reference d is the simulated
difference of noiseless count images. Supply exact inputs for diagnosis
only. When swapping the lens keep the fitted grid origin fixed and use
absolute source coordinates for the continuous source. Hybrid swaps can
misalign the source. A refit on the exterior addresses that coupling.

For each exterior operator A and fixed joint whitening W, compare
W(T_H − A T_E) with W(d_H − A d_E). Before subtraction A is zero.
Hold W fixed to avoid attributing weight changes to subtraction.
The additional joint step depends on fitting source first. Terms need
not be independent or positive. Power here is a weighted squared norm.
It does not measure photons lost, detection probability or significance.

### Reading the [paired tables](../generated/P6_arc_response.md)

Start at nearest, the original search pattern. Center supplies the exact
location. Profile also supplies the injected truncation and concentration
parameters. From fit_grid on, integration includes the simulator's
subpixels and border. The prefix denotes fitted or supplied main-lens
rays. The suffix denotes the original grid, a new nonnegative grid fit
on exterior counts at fixed variance, or the simulated light distribution.
The positive fit and the signed linear exterior response have different
roles. Only the latter is subtracted from each template and injection.

The supplied light reduced relative error at every target and also with
partners, even using fitted rays. Supplying the lens alone helped less
consistently. Better positional precision did not uniformly help. The
joint subtraction reduced weighted power on each target, but sometimes
increased it when partners were included. This is local redistribution
under a fixed map. The presence of residual halo power does not imply it
beats background mismatch and noise. No simulator truth is available to
a detector. This does not exonerate the lens or rank causes in new data.

### Reproduction

Use the project environment with the original local development inputs.
Limit numerical libraries to one thread each as in the handoff. Producer
at 72a55f1 in an isolated checkout without the destination file, report
from c1e8edd or later. The producer regenerates noisy development images
and verifies their hashes. The report reads archives only.

```sh
.venv/bin/python scripts/s3_arc_response.py
.venv/bin/python scripts/s3_arc_response_report.py
```

### What comparable studies measure

[ML4SCI DeepLense](https://github.com/ML4SCI/DeepLense) includes
whole-image classification and parameter inference. See the
[unpaired benchmark comparisons](../../README.md#image-classification-compared-with-ml4sci-deeplense).
[CERN openlab's project catalogue](https://openlab.cern/our-projects/)
does not supply a matched template-error benchmark here.
[Tsang et al.](https://arxiv.org/abs/2401.16624) use segmentation on
simulated lenses with COSMOS sources. They show the importance of
concentration and resolution. [Polar input experiments](https://arxiv.org/abs/2607.02663)
test mass inference. Neither their detection fractions nor a classifier's
accuracy are comparable to these known-location response errors. A
prospective comparison needs the same lenses, mass definition, optics,
noise, search region, angular tolerance and whole-image false alarm budget.

## D-355 — change the slope of the reconstructed light

[Source-model comparisons on Abell S1063](https://arxiv.org/abs/2502.18571)
warn that a convincing clump can depend on how light is represented.
[Correlated regularization](https://arxiv.org/abs/2202.09378) motivates
tracking smoothing choices. Here the experiment is a separate numerical
test. A linear hat changes slope abruptly at a grid knot. A cubic
B-spline has continuous first and second derivatives. That may stabilize
small finite shifts but may also blur a real edge. Fit nonnegative
coefficients directly, without interpolating a pre-existing image.
Use the same neighboring-coefficient penalty on both bases. Freeze
the original covariance and exterior operator to measure template
changes alone. This is a diagnostic score, not a refit of the full
likelihood in the new basis.

### D-355 outcome and replay

[Source-basis comparison](../generated/P6_arc_spline.md). The cubic
basis reduced the nearest-trial response error and retained the signed
signal at fixed fit in each nearby view compared with both references.
The nearest trial still never won. Some control peaks rose. Differences
between paired scores also include changes in the exposure and its fit.
Neither a larger inner product nor a smaller template error suffices.
Keep the cubic pattern for diagnosis, with no change to the detector.

The archive uses the original detector sampling and search profile
rather than the supplied position, profile or source. The coefficient
solve sees only exterior data. Each image is scored before attaching
simulation components. Compare the raw response after the same joint
projection used by D-338. The target-only score uses the original
residual light map, which is a separate source of error.

Producer at a76819b with the same environment as D-354. Report from
0711143 or later. Do not overwrite the archive.

```sh
.venv/bin/python scripts/s3_arc_spline.py
.venv/bin/python scripts/s3_arc_spline_report.py
```

## D-356 — ranking margins

Following the [D-339 decomposition](../generated/P6_arc_fine_terms.md),
let each trial score be its signal term minus half the template energy,
plus a times its smooth mismatch term and b times its noise term.
For each rival the nearest trial has a margin c + u a + v b, obtained
by subtracting that rival's coefficients. All margins must be strictly
positive. On a line intersect the resulting intervals. On the unit square
clip the polygon by the closed half planes, then check its vertex mean
against every strict inequality. A strict feasible point has a neighborhood
inside the square with positive area, and at least one vertex must then
satisfy each constraint strictly. The vertex mean consequently suffices.
This tests intermediate values, including possible cancellation. It
does not fit a scale parameter or use a noise realization as a predictor.

[Continuous limits](../generated/P6_arc_margin.md). Recompute with
`python scripts/s3_arc_margin.py` from c56dfcd using the archives.
At a repeated location, no tested uniform attenuation makes the nearest
trial win in either exposure. A better forward model could still change
the ordering. Direct noise excludes noise-induced changes to the fit.

## D-357 — separate the best physical match from the nearest location

[Minor et al.](https://arxiv.org/abs/2011.10629) motivate a separate
profile check. Unlike D-288, retain the actual D-338 target filter metric
and error terms. Change only the template. If d is the whitened residual
of the injected change and t a trial, its signal-only score is
(‖d‖² − ‖t−d‖²)/2. The closest trial on the sky need not minimize
this response distance. The true physical center with every input
supplied must reach the upper bound. The original observed residual
includes reconstruction mismatch and noise, so the bound no longer
applies to its score. All comparisons here are simulation diagnostics.

[Grid check](../generated/P6_arc_oracle_grid.md). Native and padded use
the same fitted light. The latter reproduces simulator sampling and
the optical border. Other arms supply the source. Fit or true denotes
the smooth ray field. Scan or profile denotes the search or injected
halo parameters. The full physical response restored nearest-grid
wins on the isolated signal throughout, yet the exact position never
beat the grid under the observed residual. Both the direct noise and
smooth mismatch can overturn the ranking independently on these fixed
maps. This is neither a lens-model validation nor a performance gain.
Run `python scripts/s3_arc_oracle_grid.py` at 6fd898e then
`python scripts/s3_arc_oracle_grid_report.py` from 3d5bde9.

## D-358 — noise units for the position margin

[Earlier information analysis](P3_information_limit_prior_work.md)
and [sensitivity maps](https://arxiv.org/abs/2111.08718) motivate
separating weak physical contrast from losses specific to a search.
The earlier local penalized cost is a different quantity. Consider a
fixed linear score comparing two noiseless model crops with difference
δ. Use the injected image's diagonal variance V from the development
simulator (absolute mean plus squared sky noise). For filter w, the
mean separation divided by fresh noise deviation is wᵀδ/√(wᵀVw).
Cauchy–Schwarz gives the maximum ‖V⁻¹ᐟ²δ‖ on any specified support.
This is a linear comparison with a common variance yardstick. Alternative
variances may differ. It is not a bound on all nonlinear detectors.

Write P for the frozen exterior subtraction and C for the frozen joint
target covariance. The actual score difference has filter
w = Pᵀ C⁻¹ P δ. With exact templates its isolated signal margin against
the rival, including cost, is wᵀδ/2. This holds also when the competing
response is zero. The smooth offset and observed noise contribution
are measured in the same units. The fit depends on the original noise.
These ratios are neither significances nor measured selection rates.
The highest scoring distant rival is selected after observing scores.

[Separation table](../generated/P6_arc_separation.md). In these views
the nearest competing position is physically difficult to distinguish
even with known means and optimal linear weights. The no-halo and
distant comparisons have much more contrast on the full crop. Some
is outside the used support. Even within support, the frozen filter
extracts much less than the ideal linear contrast. It also guards
against uncertainty that the ideal comparison ignores. Recompute
with `python scripts/s3_arc_separation.py` at 18f25f4 and
`python scripts/s3_arc_separation_report.py` from f33f7d5.

## D-359 — what is lost after choosing the pixels?

Given subtraction P, take the noise covariance PVPᵀ. Whiten Pδ by
this covariance. Its norm is the best linear separation accessible
after subtraction, by the same inequality as D-358. Equivalently,
orthogonally project V⁻¹ᐟ²δ onto the row space of PV¹ᐟ². Check the
two calculations by direct solve and QR. This optimum ignores
reconstruction bias. Compare signed offsets before suggesting any
use. The source-only map has different rows and need not lie between
the joint projection and the fixed score.

[Squared separation budget](../generated/P6_arc_projection_gap.md).
Every reported class of rivals shows a larger gap from joint projection
than from final weighting in every paired view. For the no-halo
comparison the omitted support accounts for the largest mean share.
The noise-optimal rule loses every observed center versus no-halo
comparison. Its larger ideal separation does not protect it from
reconstruction offsets. Do not use this rule as a detector. The
budget is specific to the chosen ordering and squared linear contrast.
It is not a measure of physical light, probabilities or information
retained by the image in general.

Recompute with `python scripts/s3_arc_projection_gap.py` at 312d197
and `python scripts/s3_arc_projection_gap_report.py` from 605e90f.

## D-360 — which pixels are available?

The squared linear separation from D-358 adds across independent
detector pixels in the simulator. Optical mixing occurs before the
independent noise draws. A guard excludes neighboring pixels to avoid
sharing the same pre-blur light with a fit. Split the unused contrast
by region and check the actual support of the truncated blur matrix.
Define eligible as no overlap with fit pixels under this numerical
operator. Eligibility is not statistical independence of the source
or a guarantee of useful signal after subtraction.

[Pixel partition](../generated/P6_arc_footprint.md). Recompute with
`python scripts/s3_arc_footprint.py` at ac2db9a and
`python scripts/s3_arc_footprint_report.py` from ce00e1b. Shared
means contact with multiple groups among target, opposite and
the union of side sectors. Optical contact is tested on the
original truncated detector operator. A different PSF could change
the partition. Extra contrast is much greater for testing presence
than for discriminating neighboring positions on these views.

## D-361 — enlarge the scoring area without changing the exterior

D-338 chose a limited number of pixels by overlapping rays. D-360
suggests including every pixel with disjoint optical support from
the exterior. With the fit frozen, the target covariance must agree
with the corresponding principal block of the larger covariance.
Use the same finite change and subtract the predicted exterior
contribution over the whole enlarged region. Compute the quadratic
score once on the union. By the Schur complement, the whitened
squared norm of a fixed physical change cannot decrease on adding
pixels. A higher norm therefore supplies a consistency check only.
The signed response, paired controls and winner locations decide
whether this helps in practice.

[Enlarged score results](../generated/P6_arc_eligible.md). The joint
area increased projected power and preserved the nearest signed term
relative to both target-only references. It raised many control peaks
and the nearest trial still never won. A rise in a local peak is not
an alarm count. The same sites and streams recur across checks. Do
not deploy or recalibrate. Run `python scripts/s3_arc_eligible.py`
at 2a8492f only in a separate checkout with no output present. The
completed archive survived interruption. The report was replayed,
without running the producer again, using
`python scripts/s3_arc_eligible_report.py` at 197b90a.

## D-362 — an extra signal and an extra positional clue are different

In a joint Gaussian score the difference between enlarged and target
scores is the score from the added pixels conditional on the target.
This follows by factoring each density into a marginal and a conditional.
D-337 checked that identity for smaller selections. The simulation terms
split by linearity, including the change in the template cost. A constant
added to every trial can raise an alarm score but cancels from location
rankings. Use the discrete uniform grid mean for a reproducible split.
The original fit and covariance are still uncertain. A centered score
would require fresh calibration and cannot change the winning position.

[Conditional contribution report](../generated/P6_arc_increment.md).
Replay with `python scripts/s3_arc_increment.py` at b5c6b46. The added
signal favored the nearest trial over the observed winner in these
views. Smooth mismatch and noise can reverse that preference. The
rival was selected on the enlarged image, which biases this contrast.
These are repeated development inspections without a blind search.

## D-363 — is a shared pattern misleading the location estimate?

[Erler et al.](https://arxiv.org/abs/1809.06446) constrain spatial
filters to reject known contaminating patterns in cluster imaging.
Here the pattern is estimated from the image and may contain actual
halo information. This test asks how much we lose by excluding it.
It makes no assumption that the mean is a measured reconstruction error.

Order the residual and every template with the target pixels first
and whiten with the lower Cholesky factor of the permuted covariance.
The second block then describes the added pixels conditional on the
target. In that block let u be the normalized average trial template.
Minimizing squared error over an unrestricted amplitude along u under
both hypotheses gives the projector P = I − uuᵀ. For residual r and
trial t the added log score is (Pr)ᵀ(Pt) − ‖Pt‖²/2. The target block
is unaltered. The profile can remove real contrast if nearby trials
differ in amplitude along u. Preserve the original wide map separately
for presence. This is a development ranking check with a fixed exterior
fit, no blind decision threshold and no new performance estimate.

[Profile result](../generated/P6_arc_common_mode.md). Reproduce
the table with `python scripts/s3_arc_common_mode_report.py` at
8c18d22. The producer `python scripts/s3_arc_common_mode.py` ran
at 74898da on the original development assets with the archived
exterior fits. It refuses an existing output. The unprojected
target and wide cubic scores, energies and component terms replayed.
The extra within-tolerance case coincided with an increased ranking
peak in its matched control. Removing the shared pattern reduced the
fixed-fit signal term relative to wide cubic in every nearby view.
That term measures response to an injected pattern at a fixed fitted
state. It cannot determine a detection probability.

## D-364 — limit on weakening the correction

For a unit vector u in the conditional block, minimize
‖r − t − au‖² + λa² over amplitude a. The optimum is uᵀ(r − t)/(1 + λ).
Subtracting minimized costs for the null and the trial gives the
wide score plus a fraction 1/(1 + λ) of the change to the profiled
score. The log score, including its cost, is affine in that fraction.
Simply scaling both projected vectors by a fractional projector
would give a different parameterization. We include both limiting
scores. A strict winning interval is the intersection of the
pairwise positive margin intervals on the unit segment. Checking
every trial permits an intentionally optimistic view-specific
upper bound without fitting a parameter.

[Penalty bound](../generated/P6_arc_common_bound.md). Replay with
`python scripts/s3_arc_common_bound.py` at 668b102. All line
intersections use rational values of the stored floating point scores.
This does not eliminate rounding in the original simulations. A
strict winner persists on an interval by continuity. At the control
maximum, any increasing tied line excludes every positive strength.
Otherwise all initially lower lines remain below the maximum for
a sufficiently small positive step. The finite collection of controls
then admits a common step exactly when every control admits one.
No strength recovered the nearest trial on these stored maps.
This restriction says nothing about a different nuisance direction.

## D-365 — predict grid errors from the rest of the galaxy

[Vegetti and Koopmans](https://arxiv.org/abs/0805.0201) model source
structure and lens perturbations jointly. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
show why a source model can mimic substructure. In [D-295](../generated/P6_arc_origin_shift.md)
moving a finite source grid changed some winners. Here the question is
whether its variations tell us the direction and size of a mistake on
pixels the predictor cannot see. A translated finite grid also moves
its boundary. This does not isolate interpolation alone.

Let E denote exterior pixels, H the eligible pixels and A the original
joint exterior prediction operator. Use the D-361 covariance C = LLᵀ.
For each grid phase k form the blurred source design B with fixed
deflections. Solve (B_Eᵀ V⁻¹ B_E + prior) z = B_Eᵀ V⁻¹ y_E with the
same signed coefficients as the source part of D-361. Write F_k y_E
for B_H z. Keep A and its lens contribution fixed. Whiten the changes
L⁻¹(F_k − F_0)y_E. Their span equals that of the mean-centered
predictions. For an orthonormal basis Q and a simulation component v
measure ‖QᵀR(v)‖² / ‖R(v)‖² with R(v) = L⁻¹(v_H − A v_E).
An isotropic rank r frame has expected fraction r / |H| by rotational
symmetry. Compare the components using the same random frames. These
geometric controls do not model correlated galaxy structure.

Alignment alone says nothing about the sign of the needed correction.
Predict a signed error b = L⁻¹(mean F_k − F_0)y_E. On controls compare
squared errors before and after subtracting b from L⁻¹(y_H − A y_E)
and from L⁻¹(μ_H − A y_E), where μ is the noiseless control mean.
The latter includes propagated exterior noise. For injections propagate
the known halo change alone through the same frozen operator for
diagnosis. Subtract its dot product with the existing nearest whitened
template from the old signed term. This test omits changes in fitted
geometry, weights and templates. It cannot replace a paired replay.

[Development result](../generated/P6_arc_grid_error.md). Refit
predictions sometimes improved controls. The predicted variation
also aligned with the actual simulated perturbation. The stricter
paired gap and signed error checks failed. The fitted source grid
and its boundary move together, and the fitted state depends on
exterior noise. The post hoc repeat table groups streams by galaxy
and site to show whether a favorable sign repeats. The same selected
images occur across these tests. There is no blind detection result.

Use the existing archive with
`python scripts/s3_arc_grid_error_report.py`. For a full development
replay with pixels outside the exterior blanked before the forecast,
add `--verify-masking`. This requires local development assets and git
history. The archive came from `python scripts/s3_arc_grid_error.py`
at 9b68459 with the inherited D-361 seed and settings. The producer
refuses an existing output. The archived configuration records the
source offsets, random reference settings and parent hash.
