# Can repeated images distinguish a halo from galaxy light?

## Why the earlier detector could point to an edge and still miss the halo

A small deflection across a steep brightness gradient changes the observed
light. A galaxy model that misplaces that same gradient can produce a
similar residual. In the [earlier alarm experiment](../generated/P6_repeat_detection.md)
most successful edge alarms had a companion alarm even after removing
the halo and redrawing the noise. That is a reason to check the fit,
without assuming every false alarm has the same cause.

[Cyr-Racine, Keeton and Moustakas](https://arxiv.org/abs/1806.07897)
explain how a change in background light must be consistent across its
multiple images. [Minor](https://arxiv.org/abs/2408.11090) found that
integrating over pixels and modelling multiple arcs mattered for a
particular lens. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
show how an inadequate source can mimic a mass perturbation in a cluster.
These motivate the test. None supplies a numerical cutoff for Lenser.
See [the additional reference](P6_conjugate.bib) and
[earlier records](P6_joint.bib).

## A test on one exposure

The method fits a lens and nonnegative galaxy light to one noisy image.
Every detector pixel is traced back to the source plane. Different image
regions can represent the same part of a galaxy, sometimes with a reversed
orientation. We estimate orientation from the sign of the determinant of
the fitted ray map's derivative. Opposite signs and mutual nearest source
coordinates define possible matches. We reject neighbours that are too
close on the detector or too far apart in the source plane. Angular
distances in that plane are expressed in units of the detector pixel
scale. Matching is approximate. A pair can mix different source features
under different magnifications or optical blur.

For a candidate pair i and j, take the difference in residual flux after
subtracting the predicted light, divided by the quadrature sum of the
estimated noise levels. Apply that operation to the lens derivatives and
to each halo template after modelling the optics. Remove the span of the
lens derivatives from the differenced data and templates. For projected
residual r and a unit-strength template t, score the reduction in loss

$$
G(t)=\sum_k \left[\rho(r_k)-\rho(r_k-t_k)\right],\qquad
\rho(x)=\frac{\nu+1}{2}\log(1+x^2/\nu).
$$

The heavy tails limit the influence of extreme pixels. The fitted lens
and source use the same image. Pair errors are correlated, so this is
a ranking rule. Each method gets its own cutoff from the maxima on
different halo-free development galaxies. Injected coordinates and the
halo-free companion are used only for evaluation. Failed fits remain in
the denominator.

The scrambled comparison preserves the selected pixels on both sides
but rolls one list by half its length. This can change the separation
and flux differences. It tests whether preserving correspondence helps
under this scoring rule. The weighted reference uses the previous
whole-image filter. The matched-versus-weighted comparison changes
the weighting, loss and pixel selection together.

The COSMOS galaxies here were excluded from earlier location comparisons
by identifier, including their calibration groups. They belong to a pool
used for older classifiers. No trained classifier or externally fitted
weights enter this comparison. These are simulated lenses with Hubble
galaxy shapes. The detector has no access to the generator's lens model.

## Which part of the signal is lost?

[Detection table](../generated/P6_conjugate.md) · [Signal and false-alarm audit](../generated/P6_arc_replay.md)

To isolate a physical limit, use the negative fit and calculate the
difference between the simulated noiseless images with and without a
halo. Apply the negative fit's noise weights throughout. This deliberately
uses knowledge unavailable in an observation. It measures loss in the
chosen statistic, not a limit on what a telescope can measure.

For whitened data the coefficient vector for a pair is proportional to
the noise scales of its pixels, with opposite signs, and has unit norm.
Pairs share no detector pixels. The resulting rows are orthonormal, so
the Euclidean length cannot grow. This step drops unpaired pixels and
the common component of each pair. Fitting flexible lens terms projects
out another subspace. Both steps can remove genuine halo signal.

Compare the remainder to the error in the halo-free fit along exactly
that same direction. The diagnostic uses the true perturbation, while
the blind detector has to approximate it from fitted light and a discrete
search grid. It is possible to pass this diagnostic and still miss a
halo. A coarse template, noisy images and a high threshold can all
contribute. The comparison does not isolate those causes.

The tighter match is a post hoc check on the same groups. We also
test a synthetic fold with exact point matches and a separate blurred
example with unequal magnifications. Matching the central ray does not
guarantee equality of pixel averages. No observations of real subhaloes
or model selection on sealed images are involved.

## Retaining both components

The first comparison discarded the part of the signal common to paired
pixels, as well as every unpaired pixel. D-232 uses a separate cohort to
test whether preserving that information helps. Write x and y for the
whitened residuals and a and b for their detector noise scales in flux
units. Replace just these two entries with

$$
\frac{1}{\sqrt{a^2+b^2}}
\begin{pmatrix} a & -b \\ b & a \end{pmatrix}
\begin{pmatrix} x \\ y \end{pmatrix}.
$$

Apply the identical rotation to the derivatives and halo templates.
The transform is orthogonal, so it preserves the sum of squares, angles
between templates and the amount of signal left after a linear lens fit.
The projection can still lose information. An ordinary squared-error
score would be unchanged. Here each coordinate contributes a Student
loss separately. A joint fluctuation can be concentrated in one
coordinate and downweighted. The same can happen to a genuine halo.

The [second comparison](../generated/P6_arc_basis.md) uses the same
loss without rotation and with one side of each pair scrambled. These
are checks against attributing a change in detection to geometry when
it could be due to the choice of loss. The primary comparison is
against the earlier weighted filter on the very same images.

## Reproduction

Run from the repo root. Public reports use saved records. The optional
pixel and score audit requires the local rendering environment and COSMOS
files. No data are fetched by the commands.

```sh
.venv/bin/python scripts/s3_sensitivity_report.py results/p6/s3_conjugate_v1.json
.venv/bin/python scripts/s3_arc_report.py
.venv/bin/python scripts/s3_sensitivity_report.py results/p6/s3_arc_basis_v1.json
.venv/bin/python scripts/s3_basis_summary.py
.venv/bin/python -m pytest -q tests/test_conjugate.py tests/test_s3_sensitivity.py
.venv/bin/python scripts/s3_basis_check.py
```

The earlier pixel audit also regenerates the attenuated signal and
tighter controls. Use a new output path with `scripts/s3_arc_replay.py`.
See the [independent review](../audits/P6_conjugate_review.md).

## Interpretation

The difference-only method produced fewer false alarms than the weighted
reference on its own cohort. The paired test left appreciable uncertainty.
It missed the random-area targets and had fewer located edge alarms than
the reference. Tighter centre matching did not recover the missing hits.
The true-signal replay shows losses at both differencing and projection.

Keeping all components restored information before the projection, but
the [cross-galaxy rankings](../generated/P6_basis_summary.md) were close
to chance. The resulting score missed the detection target on the second
cohort. Neither method advances. The low ranking means that shifting one
global threshold is unlikely to be sufficient. It does not establish that
other tests cannot recover these halos.

A useful next diagnostic would compare the true simulated halo displacement
with the best matching fitted template, including its direction after lens
projection. Compare exact positions with the blind grid separately. This
can distinguish an inaccurate light or lens reconstruction from a search
grid that skips the signal. Keep the truth-assisted diagnostics out of
any deployable detector, and use new groups for any subsequent comparison.
