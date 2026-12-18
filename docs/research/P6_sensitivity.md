# Where to look for weak perturbations

[First cohort](../generated/P6_sensitivity.md) · [Local variance cohort](../generated/P6_local_variance.md) · [Review](../audits/P6_sensitivity_review.md)

## Physical motivation

A small halo deflects a ray. It changes the brightness most when it moves
the ray across a strong change in background light. Motion along a line
of equal brightness produces little change. The orientation matters.
[Koopmans, appendix A](https://arxiv.org/pdf/astro-ph/0501324)
relates brightness changes to a directional derivative. The detector
uses the reconstructed source and halo deflection, blurred by the optics.
A sharp edge in the observed image is only a convenient way to choose a
simulation location. It can also reveal a poor fit to the galaxy.

[Despali et al.](https://arxiv.org/abs/2111.08718) mapped how source
structure and data quality affect sensitivity. [O'Riordan et al.](https://arxiv.org/abs/2211.15679)
tested simulated Euclid observations by position. Their mass convention
and instrument preclude comparing their limits directly to these counts.
[Minor et al.](https://arxiv.org/abs/2011.10629) motivate varying
concentration. [Adam](https://arxiv.org/abs/2608.18224) studies how much
substructure information a flexible source can absorb. That analysis
concerns populations. Here the target is one simulated object.
See the [additional references](P6_sensitivity.bib) and [project references](../../paper/refs.bib).

## Experimental controls

Each development group uses a different Hubble COSMOS galaxy stamp as
background light in a simulated lens. These are synthetic lens observations.
The source pool was used in past classification work. No learned weights
are used here. Galaxy IDs exclude prior location experiments, including
their calibration groups and smoke checks. The later cohort excludes all
galaxies in the first. Development data alone determine the cutoffs.

- **Area** draws uniformly in the area of the search annulus.
- **Edge** rotates that point at fixed radius to the largest smoothed
  image gradient among the sampled angles. It preserves the parent halo
  mass, concentration, truncation and lens. The azimuth and distance to
  the critical curve can change. This is an intentionally favorable
  placement selected with noiseless light.
- **Compact** raises concentration at the area position, preserving
  pre-truncation mass and angular truncation radius. Enclosed mass after
  truncation may change. This tests a profile change at fixed parent mass.
- **Negative** omits the halo. Each image gets independent photon and
  background noise draws and its own fit. The detector sees one image.
  Negative companions enter the controls only after scoring.

## How the detector works

Model the galaxy without a halo. Let r be the noise-scaled residual, T the
image derivatives for the candidate deflections, L the lens derivatives
and B the projected source-light basis with the inherited prior scale.
The original nonnegative light fit remains fixed for this screen.
The local signed nuisance correction is a linear approximation.

Let Q remove the span of L. For each template t, choose c to minimise

$$
\|Q(t-Bc)\|^2+\|c\|^2 .
$$

Normalise the remaining vector Q(t−Bc) to unit length to get w.
The lens-only screen sets c to zero. The adjusted score is the dot
product of w with r divided by the residual RMS floored at unity.
The predicted response a uses the same dot product with t replacing r.
The weighted score is a times the adjusted score minus half the square
of a. This is a ranking at a fixed template strength. The fit uses the
same noisy image, so no Gaussian significance is assigned to this score.

The second comparison also computes a local variance estimate by smoothing
squared residuals with a Gaussian kernel tied to the instrumental blur.
Floor this variance at unity and divide r, T, L and B by its square root
before repeating the projection. This replaces the global RMS scaling.
A real perturbation can inflate the estimate and depress its own score.
Every method calibrates its maximum over all sky positions independently.

## How to read the tables

The halo-free forecast samples a fitted response map at the nearest
injection point for diagnosis only. The separately recorded physical
change uses noiseless images and the full detector field. Neither gives
a detection probability. The location control preserves the injected
alarm and substitutes the companion's best position. A quiet hit
also requires the companion to have no alarm. Noise alone can move
a peak or change an alarm. A small count of quiet hits warrants caution.

The comparisons are exploratory. No sealed images were opened.

## Position-only repeat

The initial cohorts suggested that guesses sometimes follow an injected
halo even when its score falls below the alarm cutoff. Before drawing
a separate cohort, D-228 fixed the original weighted score and the sharp
edge comparison. See [the decision](../decisions.md) and the
[repeat configuration](../../configs/p6_s3_position_repeat_v1.yaml).
For each galaxy, compare success with a halo and success without it.
Only discordant pairs contribute to the exact two-sided test. It asks
whether including a halo changes how often the maximum lands close to
its position. An image always has a maximum, even when it has no halo.

The extra comparison subtracts the corresponding control for random
placements and resamples both differences together at galaxy level.
This controls for a tendency to choose sharp features in any image.
It cannot make those placements representative of a survey.

## What changed

[Position-only repeat](../generated/P6_position_repeat.md) · [Detection results](../generated/P6_repeat_detection.md)

![Forecast and repeat outcomes](../generated/figures/P6_sensitivity.png)

The repeat met the criterion for locating an injected perturber near
a sharp feature. The excess over the negative control was larger at
edges than at random positions. Even after choosing a favorable location,
most peaks did not clear the alarm cutoff. Negative companions also
triggered alarms in most of the successful edge cases. At random locations
the improvement criterion failed. The new local variance rule also failed
in its own cohort. Keep the original filter for comparison.

The left panel shows the expected response to the fixed halo template
at each trial position on a halo-free observation. The example ranks in
the middle by median response. The right panel compares guesses with
and without injected halos. The smaller orange bars require both a nearby
guess and an alarm. A new experiment should test a score that discounts
persistent structure by using other images of the same background feature
within one lens. Any score must work without a reference observation.
Reserve new galaxies for its calibration and evaluation.

## Replay

Run from the repository root. The reports need only archived scores.
The pixel check also needs the original local COSMOS files and environment.

```sh
.venv/bin/python scripts/s3_sensitivity_report.py
.venv/bin/python scripts/s3_sensitivity_report.py results/p6/s3_local_variance_v1.json
.venv/bin/python scripts/s3_sensitivity_report.py results/p6/s3_position_repeat_v1.json
.venv/bin/python scripts/s3_position_repeat.py
.venv/bin/python scripts/s3_sensitivity_figure.py /tmp/lenser-sensitivity.png
.venv/bin/python scripts/s3_sensitivity_pixels.py
```
