# Can a small halo explain light that the galaxy alone cannot?

[Earlier light grid](P6_grid.md) · [Numerical review](../audits/P6_positive_review.md) · [Results](../generated/P6_positive.md)

## Evidence behind the test

In the [earlier diagnostic](../generated/P6_joint_signal.md) the model's
error often exceeded the projected low-mass signal. A search can therefore
produce a high score by compensating for a bad galaxy model.

- [Ephremidze et al.](https://arxiv.org/abs/2502.18571) found that an
  inadequate source representation could mimic a substructure detection
  in a cluster lens. This motivates checking image pairs with identical
  background galaxies and a known injection. Their cluster measurements
  do not set a detection limit for this experiment.
- [Nightingale et al.](https://arxiv.org/abs/2209.10566) examine how
  modelling choices affect candidates in Hubble images. Here the foreground
  lens changes under both hypotheses. The circular angular terms in the fit
  still approximate the elliptical modes in the simulations.
- [Minor](https://arxiv.org/abs/2408.11090) shows why subpixel integration
  can matter in a particular lens. We hold the earlier integration rule
  fixed and check the optical operator and its transpose numerically.
- [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) motivate regularising
  source inversions. We choose a fixed smoothness scale before evaluation.
  [O'Riordan](https://arxiv.org/abs/2509.02660) studies a collective
  signature from faint halos. Here we require a single object at a known
  simulated sky position, with the position hidden from the method.

The [ML4SCI DeepLense project list](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html)
includes reconstruction and classification. This experiment tests a
specific spatial detection rule. No head-to-head ranking follows from
those projects or the cited studies. Paper records are in the
[joint bibliography](P6_joint.bib), [grid bibliography](P6_grid.bib)
and [project bibliography](../../paper/refs.bib).

## What changes

Let s be a grid of nonnegative source brightnesses in units of the
observed peak. At a trial sky position p, rays land at

$$
u=\theta-\alpha(\theta;b)-h\,d_p(\theta).
$$

Here b describes the main deflection and source shift. The term d is
the earlier truncated halo deflection field. The multiplier h is
nonnegative. It is a template strength, since changing physical halo
mass would also change the scale radius. For the no-halo fit h is zero.
Minimise

$$
Q=\tfrac12\|W(B A(u)s-y)\|^2+
  \tfrac{1}{2w^2}\sum_{i\sim j}(s_i-s_j)^2.
$$

The matrix A interpolates brightness at the ray positions, with zero
padding. B integrates into detector pixels and blurs the image. W uses
the earlier fixed per-image noise weights adjusted for peak normalisation.
The sum visits horizontal and vertical neighbours once. The source
gradient is discontinuous at interpolation cell boundaries. The bounded
optimiser seeks a local solution. We do not integrate over a prior.

The search ranks the original sky grid at the fitted no-halo light
distribution. At this step only the local lens derivatives are projected
out. Refit the light and lens at each shortlisted position, starting
from the same null solution, with the same continuation budget as the
no-halo fit. Retry the no-halo solution from the best candidate after
removing its extra deflection. Use the best null cost. Divide the square
root of twice the positive cost reduction by the initial residual RMS,
floored at unity. A zero-strength winner receives zero. The score is
calibrated empirically on complete image searches. It has no Gaussian
significance interpretation.

## Fairness and scope

The reference, preliminary ranking and final refit all see the same
images. The reference comparison changes several things together,
including source resolution, positivity and regularisation. The
preliminary ranking separates out the effect of the final optimisation.
Both new steps can miss positions. The shortlist places a ceiling on
recovery. We retain failed fits and report a further check that withholds
their decisions.

Use [GalSim COSMOS](https://doi.org/10.5281/zenodo.3242143) under CC BY
4.0 as described in the [data cards](../data_cards.md). The observed
galaxy stamps are processed before simulated lensing, blur and noise.
The no-halo companion shares the noise draws with its injection. Each
fit uses only its own image. Smooth copies share the same foreground and
injection, and receive the COSMOS cutoffs. Random positions are uniform
in area inside the search annulus. All outcomes are exploratory, within
the development population. These are not detections in the sky.

## Reproduction

Run the private [CPU launcher](../../kaggle/jobs/p6_s3_positive/launch.py)
at its recorded revision with the verified COSMOS files, or run the
script at the pinned revision with a fresh output path. The public
report uses saved search records and requires no telescope downloads.

```sh
.venv/bin/python scripts/s3_positive.py results/p6/s3_positive_repeat.json
.venv/bin/python scripts/s3_positive_report.py
.venv/bin/python -m pytest -q tests/test_s3_positive.py
```
