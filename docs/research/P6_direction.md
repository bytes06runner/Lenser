# Is the detector looking in the wrong place?

These are development experiments on simulated lenses with galaxy light
from Hubble COSMOS. The simulation tells us where it put each halo.
Only the diagnostic gets to use that information. See the
[location study](P6_sensitivity.md) for the mass convention and placements.

## What could hide the signal?

A small halo changes where the light lands. To first order the brightness
change is minus the source gradient dotted with the halo deflection,
integrated through the optics. A small error in reconstructing a bright
edge can produce a similar pattern. The same image must constrain both
the background galaxy and the main lens.

[Nightingale et al.](https://arxiv.org/abs/2209.10566) found that changing
the host mass model changed which candidates survived in Hubble data.
[Minor et al.](https://arxiv.org/abs/2011.10629) show why the halo
concentration matters even at fixed mass. [Minor](https://arxiv.org/abs/2408.11090)
found that integrating over the area of each pixel affected the evidence
in a particular lens. A denser grid of possible halo centres changes
a different part of the calculation. [Adam](https://arxiv.org/abs/2608.18224)
quantifies information lost to flexible galaxy and main-lens models
for an unresolved population. Individual halo recovery needs its own
test. See the [joint fit references](P6_joint.bib), [profile references](P6_sensitivity.bib)
and [paper bibliography](../../paper/refs.bib).

## D-234. Give the detector the answer for diagnosis

The [direction experiment](../generated/P6_direction.md) reuses the
[image pair study](P6_conjugate.md). Compare the simulated noiseless
image change with the predicted change. Hold the fit to the noisy
no-halo image fixed, whiten by its estimated noise and remove directions
explained by small changes to the main lens. Alignment is the cosine
between the remaining vectors. Response measures how much of the true
change the final unit filter sees. Error measures the difference between
the noiseless no-halo image and the reconstruction along the same filter.

Nearest uses the closest grid point. Exact moves the nominal halo to
the injected centre. Profile also supplies the true concentration and
truncation. Finite uses the full deflection on the fitted galaxy there.
Smooth blurs the fitted source before evaluating the nominal gradient at
the true centre. Actual supplies the simulated noiseless change itself.

The score columns use a separate reconstruction of each noisy injected
image. Exact coordinates improved alignment, yet no random-area score
at the supplied location cleared the original cutoff, even with the
simulated change as template. That cutoff was calibrated for an image
search. This exercise cannot measure the sensitivity of a targeted
search with independently known coordinates.

## D-235. Correct the scoring objective and test the grid separately

Let r be the whitened residual, t the predicted unit-strength change,
L the main-lens derivatives and B the source derivatives including their
prior scale. Hold these matrices fixed. Minimising over lens adjustments
a and source adjustments b gives the local quadratic objective

$$
F(y)=\min_{a,b}\tfrac12\big(\|y-La-Bb\|^2+\|b\|^2\big).
$$

For Q the orthogonal projector off the columns of L, eliminating a
first gives residual Q(y-Bb). Solving the remaining normal equations
gives the adjusted direction and the change in loss

$$
p=Qt-QB(I+B^\top QB)^{-1}B^\top Qt,\qquad
F(r)-F(r-t)=r^\top p-\tfrac12 t^\top p.
$$

Both scores divide by the larger of unity and the mean squared residual.
The previous surrogate used the unit direction along p and the template
response along it. Substitution shows that it multiplies the change in
loss by \((t^\top p)/(p^\top p)\). The multiplier can change with location.
It can reverse the winner even in a noiseless example. The correction
matches this local objective. It leaves the forward physics untouched.
It does not perform a full nonlinear refit or compute Bayesian evidence.

The [fresh test](../generated/P6_refined.md) crossed each score with each
grid resolution. We inserted intermediate radii and angles, keeping
the original positions. Separate negative galaxies fixed the cutoff
for each whole-image maximum before evaluation. Each detector sees
only a noisy exposure. The galaxy selection excludes all earlier
location cohorts. Earlier unrelated classifier work used the same
development pool. No trained classifier enters this comparison.

The finer grid brought more guesses near random targets. It also raised
the cutoff. No method passed the random-placement goal. For sharp
edges the interval includes a loss and a gain. Most hits also have
alarms on their independently noisy no-halo companions. Keep the old
reference for comparisons. No candidate advances.

## D-236. How much of the signal is left?

The [post-hoc calculation](../generated/P6_signal_budget.md) holds the
D-234 negative reconstruction fixed and supplies only the noiseless
change d as input residual. Let h be its component along a unit filter.
For any amplitude A and variance divisor V at least unity, the original
score satisfies

$$
(Ah-A^2/2)/V = (h^2-(A-h)^2)/(2V) \le h^2/2.
$$

With a freely chosen direction the largest such bound is half the
squared norm of d. Restricting the direction to be orthogonal to L
replaces d by Qd. Then examine individual filters formed from the true
change and from the nominal template at the true position. Each obeys
the projection bound. Neither bounds all possible source adjustments.

The sharp fall in these bounds points to overlap between the halo signal
and what the main lens and galaxy can explain. The old cutoff is only
a common reference. Noise, model mismatch and refitting can raise the
observed score. Changing the allowed fits would change false alarms too.
This is no physical limit on halo detection.

Next, use spent galaxies to compare how well different parts of the
arcs constrain the main lens. Fit outside a candidate region, predict
inside and check the prediction on halo-free images. Account for optical
blur across the boundary. Test any improvement with fresh calibration
before interpreting detections. Lowering the old cutoff on these images
would give an unreliable comparison.

## Replay

Run from the repo root in the project environment. The last check needs
the local COSMOS cache. [Independent checks](../audits/P6_direction_review.md)
describe its scope.

```
.venv/bin/python scripts/s3_direction_report.py
.venv/bin/python scripts/s3_refined_report.py
.venv/bin/python scripts/s3_signal_budget.py
.venv/bin/python scripts/s3_refined_check.py
```
