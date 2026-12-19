# Why can a simulated galaxy with no halo trigger a search?

[Previous experiment](P6_arc_modes.md) · [Fixed peak tables](../generated/P6_arc_tail.md) · [Checks](../audits/P6_arc_tail_review.md)

## Motivation

[He et al.](https://arxiv.org/abs/2202.10191) showed that a simplified
mass model can produce false positives for some viewing directions.
[Nightingale et al.](https://arxiv.org/abs/2209.10566) tested the
sensitivity of inferred candidates to the mass and light models in
Hubble imaging. [Nightingale and Dye](https://arxiv.org/abs/1412.7436)
examined systematic effects from discretizing a reconstructed source.
Those explanations can coexist. Our test asks which interventions
change a specific false signal in simulated arcs with COSMOS sources.

## D-301. Freeze the question before replacing components

Use the no-halo controls either detector flagged during D-298
calibration. Include the controls that set the thresholds as separate
boundary cases. Each method keeps its original winning mass, location
and projected template h. Hold the noisy image y, weights W, fitted
translation, normalization and padded optical operator fixed.
Use the simulated mean μ solely for diagnosis.

For an image prediction p define the signed error along the template

    C(p) = hᵀ W (μ − p).

The original score is the sum of the direct noise contribution
hᵀ W (y − μ), the smooth mismatch C(p) and the cost −‖h‖²/2.
All contributions have identical score units. A negative value pushes
against this template. A large negative change can pass through zero,
so inspect magnitudes and full-image errors as well.

Define E, P and F by fitting nonnegative source light to μ with,
respectively, exact rays, an annular bounded approximation to the
exact deflections, and the inferred rays. N fits light to y with
the inferred rays. The table breaks C(N) into the following terms.

| Column | Contribution | Interpretation |
|---|---|---|
| Light grid | C(E) | Residual with supplied mapping, including smoothing and positivity |
| Lens family | C(P) − C(E) | Cost of this particular approximation along h |
| Fit vs projection | C(F) − C(P) | Effect of using the inferred mapping instead of the projection |
| Light refit | C(N) − C(F) | Response of the light fit to this noise realization |

This is an ordered accounting identity. The projection fixes the
isothermal slope and minimizes deflection error over an annulus.
It need not minimize image error. F also allows slope variation.
The terms do not isolate an optimizer error or establish a unique
causal allocation. Noise also influenced the lens, weights, chosen
site and template.

## Cross-checks with the same directions

Repeat the noisy light fits at each mapping with wider support at
unchanged spacing and finer spacing at unchanged physical extent.
The coefficient of the gradient penalty stays fixed. Changes in
available degrees of freedom and boundary smoothing remain possible.
For each ray the sum of its interpolation weights can fall below
unity near or beyond the source grid. Average the deficit using
positive simulated light and detector throughput. This measures
geometric coverage. It is neither missing observed flux nor a
probability that the halo is real.

The continuous-source check restores the fitted coordinate origin
before evaluating the simulator's brightness field. Exact rays and
this field must recover the independent noiseless simulator crop.
This checks consistency with the simulated telescope only. Real
telescope errors and generalization to new galaxies remain open.

## D-302. Does the objective identify the difficult images?

[Loss ranks](../generated/P6_arc_tail_loss.md) use the original
D-298 smooth light fit shared by both methods. The objective is half
the squared noise-weighted residual norm plus half the squared norm
of the penalized brightness differences. It can increase with source
structure, noise or poor lens geometry. An actual halo can also raise
it. We inspected these ranks after seeing the alarms. A correlation
cannot justify discarding high-loss galaxies.

## Reproduction

With the archived calibration file, its history and the producing
environment, rebuild the reports from the repository root.

```sh
.venv/bin/python scripts/s3_arc_tail_report.py
.venv/bin/python scripts/s3_arc_tail_loss.py
```

The underlying control replay also requires the licensed local COSMOS
stamps. The producer refuses to replace a result. Use a separate clean
checkout at the producing commit for a numerical replay.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
caffeinate -i .venv/bin/python scripts/s3_arc_tail.py --workers 3
```

## What changed

For every strict alarm under either method the largest positive term
was the change from the projected to the inferred mapping. The
projection used simulated deflections. This is evidence that the
inferred rays deserve attention. It gives no recipe for recovering
them from an observed image. Supplying the true rays still left
brightness-fit errors. The controls exactly at the cutoffs had
different patterns, including substantial source and family terms.

Widening the source lattice changed little. Finer spacing reduced
the absolute smooth mismatch at each flagged peak, but much larger
changes followed the supplied projection. The continuous light
replay agrees with the simulated crop. This rules out a mismatch
between these implementations at those settings.

The flagged controls also occupied the highest ranks of the fitted
light objective. The association was weaker outside the extremes.
Selecting a preferred reconstruction by a common light objective
is worth testing. Removing high-cost images would conceal failures.

## D-303. Can we correct the fit from the image alone?

[Image-only restart comparison](../generated/P6_arc_starts.md).
The stronger result from substituting a supplied approximation gives
a reason to revisit how the lens fit starts. A slightly more expressive
initial source can leave the joint fit near an unfavorable solution.
The earlier [angular check](P6_arc_modes.md) had already shown that
adding directions alone can remove useful information.

Retain the original starting point. Also initialize the same solver
from the rigid and flexible preliminary fits, before adding small
light components. A circular alternative starts at the existing
light-weighted radius. Each start can fit the same final lens and
nonnegative brightness grid. For each candidate fit, recompute
brightness on the padded detector grid. Choose the lowest penalized
objective with stable ordering. The identical observations,
normalization and weights enter all fits. The search receives only
the selected reconstruction. The reference is scored separately.

The largest spurious scores fell on every previously flagged image,
even after searching all locations again. Their smooth predictions
also moved closer to the simulated means. The original method's
cutoff-setting control produced a higher maximum. These selected
examples show that some severe failures are avoidable using image
information alone. They give no estimate of a false alarm rate.
The selection rule changes the distribution of maxima. Reusing
the previous cutoff would invalidate the comparison.

## D-304. Can this erase an injected signal?

[Paired design check](../generated/P6_arc_starts_pairs.md).
The original D-298 design galaxies were separate from the selected
negative controls. They were examined during earlier development.
Fit each image independently, keeping the rule fixed. The previous
exposure hashes, fits and original maps must match. A positive
nearby gap means the best candidate close to the supplied site beats
all distant candidates. The difference at the paired site also
includes independent noise, changes in the fitted lens and selection
on the injected image. Neither quantity measures detection probability.

To reproduce the reports from archived outputs, run

```sh
.venv/bin/python scripts/s3_arc_starts_report.py
.venv/bin/python scripts/s3_arc_starts_pairs.py --report
```

For a numerical replay use the individual producing revisions, the
same thread limits and local stamps as above, with empty destinations.

```sh
caffeinate -i .venv/bin/python scripts/s3_arc_starts.py
caffeinate -i .venv/bin/python scripts/s3_arc_starts_verify.py
caffeinate -i .venv/bin/python scripts/s3_arc_starts_pairs.py
```

Every peak distance stayed the same. The nearby advantage worsened
on the first design galaxy, improved slightly on the middle one and
was unchanged on the last. The paired controls still included a peak
stronger than the nearby positive winner. Leave the original method
as the reference. No evidence here supports a recovery improvement.

## D-305. Where the search still goes wrong

[Location contrasts](../generated/P6_arc_starts_gap.md) use the
original and restarted fits saved in D-304. For each best nearby
and best distant pair, reconstruct both signed scores. Subtract the
distant terms from the nearby terms, keeping each pair fixed across
fits. Report a second comparison when the selected template changes.
The injection contribution is the simulated change in mean counts
projected onto the inferred template. It is conditional on a fit
that has already seen the injected exposure.

That contribution favoured the nearby candidate on every design
galaxy. On the first miss the smooth reconstruction term pulled
hardest toward the wrong location. On the other miss direct noise
was the larger adverse term. On the successful location the injection
term overcame an adverse smooth contribution. The narrow margin and
strong paired control warrant caution. These are descriptions of
selected peaks on individual simulations.

Rebuild the contrast table with

```sh
.venv/bin/python scripts/s3_arc_starts_gap.py --report
```

The numerical producer is the same command without the report option.

## D-306. Do the locations survive a noise swap?

[Crossed results](../generated/P6_arc_starts_swap.md) complete the
old D-293 design with the unchanged restart rule. Within a stream the
control and injection share standardized random draws. Shot noise
amplitude follows the respective mean light. The fitting procedure
does not receive the stream identity or the other image.

After changing streams, the nearby guess moved from the last design
galaxy to the middle one. In the latter case the restarted search
chose the same nearby site in the control. On the first galaxy the
control site persisted across streams, while the injected image
missed in both. No galaxy had a nearby injection winner under both
streams. The restart left the nearby versus distant classification
unchanged from the reference in every comparison.

The results support keeping alternative starts as a diagnostic for
severe reconstruction errors. They do not establish improved
localization. The next experiment should test whether fitting the
smooth lens away from a candidate arc and predicting the withheld
arc from its other distorted images can reject these repeated peaks.
Compare this change with the earlier [context study](P6_arc_context.md)
and control the effect of removing pixels. Keep sites fixed for that
diagnostic. Do not use a simulated companion to veto an observed peak.

Rebuild the table from the archives with

```sh
.venv/bin/python scripts/s3_arc_starts_swap.py --report
```

The numerical producer uses the same command without the report option.
