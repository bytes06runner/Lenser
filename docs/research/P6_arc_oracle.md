# Can the search find small halos if the galaxy and lens are known?

[Previous comparison](P6_arc_factor.md) · [Oracle](../generated/P6_arc_oracle.md) · [Restoring reconstruction](../generated/P6_arc_restore.md) · [Light intervention](../generated/P6_arc_absorb.md) · [Response correction](../generated/P6_arc_transfer.md) · [Lens rejection](../generated/P6_arc_suppress.md)

All results are exploratory. The same previously examined D-277
simulation pairs appear throughout. COSMOS identifies the source
galaxies. The lensed scenes, halo labels and noise are simulated.
A nearby location is the highest scoring candidate falling within
the existing tolerance. A candidate always wins, even when every
score favours the no-halo prediction.

## D-288. What the grid can do

[Despali et al.](https://arxiv.org/abs/2111.08718) studied how halo
sensitivity varies with position, the source and the observing setup.
Here the question is narrower. Could the D-267 grid localize the
simulated halos under favourable assumptions? Supply the simulated
light and smooth lens, keep the fixed concentration and truncation
of the templates, and search all positions and masses. Withhold
injection coordinates from the search. The simulated deflection
includes the main lens, shear and angular terms. Integrate the light
on the padded detector grid, blur it and convert to exposure counts.

For predicted pixel mean m the simulator variance V(m) is the absolute
mean plus sky variance. Its independent shot and sky terms are Gaussian.
For actual mean u the expected log likelihood up to a common constant is

    −½ Σ [log V(m) + (V(u) + (u − m)²) / V(m)].

Compare each candidate with the smooth prediction. The grid wins
nearby on every full crop, both in the original exposures and in the
maps of expected scores. The latter are averages before picking a
winner. For robustness, draw fresh noise on each existing injected
mean. Use the same draws for both pixel selections. The full crop
wins nearby more often than the window union on each galaxy, with
the largest change on the middle one. This comparison isolates pixel
selection within the supplied-model likelihood. The earlier D-277
conditional predictor used a different score. Noise draws share the
same scene and cannot increase the number of independent galaxies.

## D-289. What the fit changes

[Vegetti and Koopmans](https://arxiv.org/abs/0805.0201) discuss
reconstructing the background and deflecting mass together. Here
we separate the steps. Refit a nonnegative, regularized source at
the supplied deflection, keeping the estimated source translation.
Freeze that light across the scan. On most scenes this already changes
the maximum to a distant location. Estimating the lens from the same
exposure also changes the fitted source. Every full-fit winner misses.

Combine the full lens and the exterior lenses by averaging candidate
log ratios before ranking. Each fit uses a separate light map estimated
on all pixels. This is a heuristic consensus with dependent inputs.
It does not integrate over a probability distribution of lenses. A
large spurious response can dominate the average. The consensus fails
the location check and stays outside the main detector.

## D-290. A direct test of absorption

Let B be the simulated smooth mean, I the injected mean and N the
noise in the observed injection Y. Fit brightness to B and I, then
to B + N and Y. In each pair the trial scan scores Y and keeps the
translation, deflections, weights, normalization and regularization
fixed. These inputs were estimated using Y. Even the clean comparison
retains that dependence. B + N has the injected shot variance and
requires simulation truth. It is distinct from the archived control.

If s is the weighted injected change and h the weighted change of
smooth prediction, alignment is s·h / (s·s). The residual energy ratio
is ‖s − h‖² / ‖s‖². These measure fit response in image space. No
photons disappear. Including the injection in the light fit reduced
the nearby-minus-distant gap in every paired comparison. The fitted
light changes both the baseline and the candidate patterns. The
winner can also change. This experiment therefore quantifies the net
effect of changing the source-fit target at fixed geometry.

## D-291. Predicting the pattern after fitting

[Pueyo](https://arxiv.org/abs/1604.06097) models signal subtraction in
exoplanet imaging. The transferable idea is to pass the small signal
through the subtraction procedure. Our operator comes from the
regularized source fit. Let A be its weighted light matrix restricted
to positive nodes and P the corresponding principal submatrix of the
gradient penalty. Freeze the binding nodes, optics, geometry, scale
and pixel weights. For a finite candidate change t the residual
pattern after the local response is

    q = t − A (Aᵀ A + P)⁻¹ Aᵀ t.

Compare the raw pattern t and the transferred pattern q with the
same weighted residual r using r·q − q·q / 2. This is a reduction in
squared residual cost. The residuals are correlated. Neither this
score nor the D-289 likelihood is on a common significance scale.
Unlike D-259 this step uses the padded physical bank, positivity
support and residual pattern norm. It leaves lens adjustments for
a separate comparison.

The transfer closely tracks the known injected change in the scalar
checks. The estimated-lens arm moves the final case inside tolerance.
Its maximum still favours the smooth image. The other locations move
farther away. This offers no evidence of improved blind detection.

## D-292. Rejecting small changes in the smooth lens

Calculate the derivatives of the padded image at the fitted source
with respect to smooth lens parameters, including translation. Pass
each derivative through the source response used for the halo bank.
Subtract the least-squares projection onto their combined span from
both residuals and templates, then compare the squared costs again.
This allows signed local changes even near parameter bounds. It
can remove a true perturbation that resembles a smooth lens change.

Check the source approximation by subtracting each selected pattern
from the image, refitting the nonnegative source and measuring the
actual residual change. This checks finite vectors, including the
true injected change after ranking. The known changes agree closely.
One selected candidate in the first pair has materially higher error.
A pattern being accurately propagated through this source fit does
not imply that it represents the true halo.

The final galaxy now has a nearby positive maximum, but the matched
control has a stronger peak at another location. The first galaxy
selects the same wrong template in both exposures. Keep the baseline
unchanged. As [Gross and Vitells](https://arxiv.org/abs/1005.1891)
illustrate for a search over unknown parameters, selecting the largest
response changes the relevant null comparison. Here the whole search
would need independent negative calibration.

## D-293 and D-294. Noise and false locations

The [swap](../generated/P6_arc_swap.md) applies both original noise
streams to the same smooth and injected means. The random standard
normal values are shared within each stream. Shot amplitudes change
with the image. Every exposure gets a new fit. This is different
from transplanting an additive residual in D-290.

For each winner, project the error in the smooth prediction, the
injected change and the noise onto the same transferred, lens-adjusted
pattern. Include the negative half squared pattern norm. This adds
up to the actual score. At the strongest original negative peak,
the smooth mismatch and noise point in the same direction. That
location wins on an injection using the same noise stream, even
though the injection contribution is negative there. For the first
galaxy, the same false location wins on both no-halo exposures.

[Combining repeated exposures](../generated/P6_arc_agreement.md)
by candidate average or the smaller common score gives a nearby
maximum only for the middle galaxy. Averaging switches which galaxy
looks successful. It does not increase the number of nearby winners.
Repeated exposures also differ from separate arcs in one exposure.

## D-295. Source grid placement

[Nightingale and Dye](https://arxiv.org/abs/1412.7436) studied
discretization in source inversion. Here we test sensitivity using
[translations of the source grid](../generated/P6_arc_origin_shift.md).
Keep all smooth deflections fixed and move the brightness nodes relative
to those rays. Refit the light and recompute all response operators.
Averaging is specified over the original and shifted phases. These
are repeated fits to the same image and not independent exposures.

Averaging across origins loses the only nearby winner. The false
location in the first scene persists. A favourable single grid shift
on another scene cannot justify choosing that shift after seeing the
results. No method in this sequence replaces the reference.

## Decision and next falsifiable question

The physical bank works under supplied light and geometry on this
small example set. The direct light intervention, the noise swap and
the sensitivity to source coordinates show why an apparent improvement
on a single exposure can be misleading. Further selection among these
variants on the same pairs would reuse their answers.

## D-296. Is the smooth lens flexible enough?

The [fixed-direction control test](../generated/P6_arc_geometry.md)
keeps the old no-halo peak and weighted template. The light fit is
repeated for each mapping, retaining translation and detector weights.
Project the simulated rays onto the bounded angular basis at isothermal
slope over the annulus. Compare this approximation with the fitted
and exact rays. The projection uses the true deflections. It is not
a fit to an observed image. The ray error weights bright regions by
detector throughput and positive source intensity. Brightness gradients
and the ability to reconstruct the source can matter separately.

The projection reduced the brightness-weighted ray error in each
comparison. Yet the signed contribution to the largest false peak
changed little until the exact deflection was supplied. On the first
galaxy the exact rays still left a positive contribution. The
approximation minimizes one ray-distance objective in a restricted
family. It is possible that a different fit within the family would
do better. None of these substitutions repeats a blind search.

## Next comparison

[Paugnat and Gilman](https://arxiv.org/abs/2502.03530) distinguish
circular and elliptical angular perturbations in lens modelling.
Their quasar flux-ratio result does not give a sensitivity threshold
for these extended sources. On the existing controls, separate the
approximation of the smooth ellipsoid from the perturbation basis.
Hold the D-293 control directions, fitted translation and weights
fixed. Substitute each component in turn and compare its signed
contribution and ray error. Keep the simulator's exact family as a
diagnostic only. If an effect persists across streams, test a
physically constrained alternative inferred from the image without
using supplied parameters or the companion exposure. Before any
expansion require separate development controls to calibrate the
complete search and a paired test on disjoint previously used
galaxies. Preserve D-265 exclusions and the sealed holdout.

## Reproducing the tables

From the project root with the existing environment, development
records and producing commits available, run the following commands.
They read the archives. The original runs regenerated the paired
images, verified their hashes and wrote separate versioned results.
Each archived record contains the seed, parent hashes, configuration,
package versions and producing commit. Recreating numerical results
requires the licensed COSMOS inputs and separate clean output paths.

```sh
.venv/bin/python scripts/s3_arc_oracle.py
.venv/bin/python scripts/s3_arc_restore.py
.venv/bin/python scripts/s3_arc_absorb.py
.venv/bin/python scripts/s3_arc_transfer.py
.venv/bin/python scripts/s3_arc_suppress.py
.venv/bin/python scripts/s3_arc_swap.py
.venv/bin/python scripts/s3_arc_agreement.py
.venv/bin/python scripts/s3_arc_origin_shift.py
.venv/bin/python scripts/s3_arc_geometry.py
```

[Review](../audits/P6_arc_oracle_review.md) · [Additional references](P6_arc_oracle.bib)
