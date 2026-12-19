# Can extra smooth structure separate a lensing halo from a poorly fitted lens?

[Earlier localization experiments](P6_arc_oracle.md) · [Shape test](../generated/P6_arc_shape.md) · [Blind comparison](../generated/P6_arc_modes.md) · [Audit](../audits/P6_arc_modes_review.md)

## Motivation

A broad change in the galaxy that bends the light can resemble a local
disturbance from a small halo. [O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
study false positives from angular complexity. [Paugnat and Gilman](https://arxiv.org/abs/2502.03530)
show why deformations around an ellipse and a circle can give different
lensing predictions. The latter study uses mock quasar flux ratios.
Neither work establishes which correction will help on these extended
simulated arcs. See the [earlier literature notes](P6_source_light.md).

## D-297. Separate the approximation errors

Use the same no-halo exposures as D-296. Separate the deflections into
the smooth ellipsoid including shear and the additional elliptical
angular modes. Approximate each with an ordinary least-squares fit
on the same annulus. Check that the combined projection reproduces
the bounded D-296 reference with no active bounds. With an active
bound the decomposition would not generally be linear.

If the approximation error in deflection is the exact field minus
its projection, adding that error to the exact source coordinates
gives the coordinates obtained from the projection. Apply this to one
component at a time. Keep the original fitted translation and refit
source brightness. Compare signed smooth-image residuals along the
original selected direction. The simulated components are diagnostic
inputs only. The hybrid mappings need not represent physically
admissible fitted galaxies.

On the first galaxy replacing the approximate host helped more in
both noise streams. On the last galaxy the angular substitution
helped more in both streams. Changing the host alone sometimes
increased the error. Improving one term along a selected direction
does not establish a lower false-alarm rate after a full search.

## D-298. A single-image candidate method

The baseline is the D-292 residual search. The expanded model adds
the next odd and even angular harmonics beyond those already in
the fit. It uses both orientations at each order. For polar coordinates
r and θ the potential at unit amplitude is

    ψₘ = r cos[m(θ − φ)] / (1 − m²).

The phases are zero and π/(2m). The image response is the negative
source brightness gradient dotted with the deflection ∇ψₘ, then
integrated, blurred and noise-weighted. The algorithm passes the new
directions through the same fitted-source response as the halo
templates. It removes the combined span of old and new smooth
directions from both data residual and candidate patterns. We then
rank each projected pattern by its reduction in squared residual
cost. No free coefficients are fitted to the simulated truth. This
is a local approximation, not a nonlinear refit of an exact elliptical
lens. Removing additional directions can also remove a genuine halo
signal. We check the remaining template norms.

## How the test is separated

The [settings](../../configs/p6_s3_arc_modes_v1.yaml) and selection
rule were committed before scoring. D-277 design images are excluded
from calibration and evaluation. The complete D-262 calibration group
sets separate cutoffs using each method's whole-search maxima. The
evaluation pairs follow the design prefix in the original archive
order, irrespective of scores. Each pair uses the same source, main
lens and observing setup, with independently drawn noise. The
estimator sees each image in isolation. A nearby maximum counts as
a hit only if it also exceeds the cutoff. We retain every galaxy.

This is a disjoint comparison inside an existing development archive.
Earlier experiments already studied these galaxies. A positive result
would require a further independent test. Neither the source-count
check in D-265 nor any of these experiments opens the sealed holdout.

## Why the model stays experimental

The [failure breakdown](../generated/P6_arc_modes_diagnose.md) shows
that on every expanded-search miss the best nearby candidate both
lost to a distant candidate and fell short of the cutoff. Lowering
the cutoff alone cannot fix the ranking. The [score changes](../generated/P6_arc_modes_margin.md)
show that the added hit kept the original mass and position. Its
score fell, but the control cutoff fell further. The expanded model
lost nearby winners and gained none. The lower bound on recovery
gain failed to clear zero and the control alarm count went up.

Keep the original reference and retire this evaluation group from
independent testing. The next diagnostic should hold the strongest
no-halo calibration peaks fixed and check the contributions from
source discretization, edge coverage and lens mapping. Keep the
thresholds locked. Any later claim of reliability needs separate
calibration and independent development galaxies after the D-265
history and content checks.

## Reproduce the readout

From the repository root with the producing commits, development
records and environment available, run the following commands. These
read the archives. They do not fit new images.

```sh
.venv/bin/python scripts/s3_arc_shape.py
.venv/bin/python scripts/s3_arc_modes_report.py
.venv/bin/python scripts/s3_arc_modes_diagnose.py
.venv/bin/python scripts/s3_arc_modes_margin.py
```

D-297 used the shape script with `--write`. The D-298 producer
is `scripts/s3_arc_modes.py` with stages `design`, `cal` and `eval`,
in that order. The numerical runs regenerated only historical
development images from the licensed local COSMOS stamps. Run
metadata records the exact revision, settings, seed and parent
hashes. Do not replace these versioned outputs.
