# What do other views tell us about a faint disturbance?

[Previous experiment](P6_direction.md) · [Uncertainty check](../generated/P6_arc_prediction.md)

## Physical premise

A strong gravitational lens can show the same patch of a distant galaxy
in several places, sometimes with opposite orientation. A feature in
the galaxy must be compatible with every view after deflection, pixel
integration and blur. An extra mass can deflect the rays differently
in each view. Its influence can extend outside a proposed search region.

[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) describe regularised
source inversion. [Vegetti and Koopmans](https://arxiv.org/abs/0805.0201)
jointly consider the source and deflecting mass.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how source
modelling can produce a false candidate in a cluster.
[Adam](https://arxiv.org/abs/2608.18224) examines the loss of information
from flexible models for an unresolved population. Here we study
individual simulated haloes. None of those studies provides a detection
threshold for this setting. See the [grid](P6_grid.bib),
[joint](P6_joint.bib) and [paper](../../paper/refs.bib) references.

## D-241. A masked diagnostic

Repeat the matched exterior fit on the same Hubble COSMOS source
morphologies with simulated lenses and independent noise. Supply the
simulated random-area centre to each exposure. The hidden pixels and
optical guard remain excluded throughout reconstruction. Brightness,
detector noise, mask geometry and fit hashes are checked against D-240.

Let E map source-grid deviations to visible pixels and P to hidden pixels,
with both matrices including the exterior brightness scale. The mapping
includes deflection, subpixel integration and the blur kernel. Let D
difference adjacent brightness nodes, w denote the inherited smoothness
width, and N denote the diagonal noise variance. At the fitted lens use

$$
H=E^\top N_E^{-1}E+D^\top D/w^2,
\qquad C=N_P+P H^{-1}P^\top .
$$

The prior leaves constant brightness unpenalised. The exterior data
must constrain it. We solve the sparse linear system and check its
residual without adding a diagonal penalty. The matrix C describes
local uncertainty under this brightness prior. It does not describe
the repeated-sampling variance of the fitted mean. The solution can
hit bounds, so this Gaussian approximation is a diagnostic.

For the finite predicted change d from the nominal truncated halo,
the exterior reconstruction can absorb a change in light. The
predicted remaining change in the aperture is

$$
t=d_P-PH^{-1}E^\top N_E^{-1}d_E .
$$

For patch residual r, the fixed score is
\(t^\top C^{-1}(r-t/2)\). The directional score Z divides
\(t^\top C^{-1}r\) by \(\sqrt{t^\top C^{-1}t}\).
Both hypotheses share the null covariance. For a negative image the
predictive loss includes the log determinant, so excessive variance
is penalised. The mean prediction stays fixed in this comparison.

- **Shared** uses the same source coefficients in every view.
- **Split** gives each sign of the fitted ray Jacobian independent
  source deviations before blur. The underlying reconstruction stays
  shared. Multiple views can have the same sign.
- **Free** fixes nodes at the brightness boundary.
- **Joint** adds unpenalised lens derivatives and disregards lens bounds.
- **Diagonal** drops the off-diagonal terms of the shared covariance.
- **Fixed** keeps shared uncertainty but ignores exterior halo absorption.
- **Noise** reproduces the previous exterior score.

Overlap counts the fraction of hidden source interpolation weight
that is also reached by an exterior ray of opposite orientation.
Arbitrarily small optical weights can count. No observations are
screened out on that basis. All comparisons are exploratory.

## D-242. Remove the location hint

The [initial diagnostic](../generated/P6_arc_prediction.md) found a
ranking gain for the joint model in a secondary comparison. Negative
predictive loss with a shared source improved relative to noise alone
but remained higher than when splitting the orientations. The overlap
proxy often saturated. This does not support rejecting low-coverage
regions. Every galaxy remains in the test.

The [blind comparison](../generated/P6_arc_search.md) uses separate
calibration and evaluation galaxies, excluding the previous location
groups. Other classifier research has used the broader development pool.
Each image is passed to the detector by itself. The detector does not
receive the supplied-position diagnostic, its fits or the true change.

For each search point, apply the nominal halo deflection to every ray
through the common reconstructed galaxy. Integrate and blur to obtain
the finite change t. Whiten both t and the residual r using the same
noise weights. Let A contain derivatives of the full image with respect
to source and lens, x the fitted parameters, and H the gradient penalty
matrix padded with zeros for the lens. For local adjustment b minimise

$$
F(y)=\tfrac12\min_b \left(\|y-Ab\|^2+(x+b)^\top H(x+b)\right).
$$

This keeps the penalty on the adjusted galaxy. Setting
\(K=A^\top A+H\) gives \(b_0=K^{-1}(A^\top r-Hx)\).
Writing \(g=t^\top(r-Ab_0)\) and
\(q=t^\top (I-AK^{-1}A^\top)t\), the gain is

$$
F(r)-F(r-t)=g-q/2.
$$

Divide by the larger of unity and the global mean squared residual.
The secondary direction score uses g divided by the square root of q
and the square root of that variance adjustment. This is a search
statistic. Only whole-image calibration sets its cutoff. This scan
uses a common source and a common lens for all views. Unlike the
targeted diagnostic it fits all pixels and evaluates every candidate
on the grid. Gradients are local and the adjustment does not enforce
the original bounds. See the [bound audit](../generated/P6_arc_bounds.md).

## D-243. Repeat the earlier comparison

After archiving the blind maps, the [targeted repeat](../generated/P6_arc_repeat.md)
uses the blind evaluation scenes with the random-area position supplied
to both exposures. It checks the previously selected ranking contrast
on different galaxies. It is a distinct experiment from finding a halo
without knowing where it is. The two analyses share the same evaluation
galaxies and should never be pooled as independent replications.

## D-244 and D-245. Do the candidate fits respect physical bounds?

At every joint alarm we reconstructed the original winning template
with an independent application of the optical operator. Explicit
squared losses reproduced the local gain. Both adjusted fits had
negative source values. Some lens parameters also crossed their
bounds. The unconstrained local adjustment is a mathematical score,
not a physically admissible reconstructed galaxy.

The [constrained refit](../generated/P6_arc_bounded.md) fixes the
same candidate and constrains the same quadratic in both hypotheses.
The parameter interval is the original box translated by the current
fit. Diagonal scaling of the parameters improves conditioning without
changing the objective. To check the minimiser, write G for the
positive definite objective Hessian and g for the gradient at a feasible
point. At an active lower bound remove any positive gradient component.
At an active upper bound remove any negative component. Call the
remainder p. The dropped gradient has nonnegative inner product with
every feasible displacement. Minimising the remaining quadratic over
all displacements therefore bounds the possible improvement by
\(p^\top G^{-1}p/2\). The larger of the two loss gaps divided by the
common variance adjustment bounds the absolute score error. This is
a numerical check conditional on the linearisation and the linear
solve, not a bound on error in the physical model.

The bounded scores increased even on the selected no-halo images.
A rise is possible because both losses increase when imposing
constraints, but the no-halo loss can increase more. These comparisons
are conditional on the original alarms. They do not determine which
candidates a constrained search would select or its false-alarm rate.

## Decision

The improvement in supplied-position joint ranking did not repeat on
new galaxies. Neither method recovered the random-area targets in the
blind test. The adjusted uncertainty reduced average predictive loss
compared with detector noise alone in both cohorts. Separating the
orientation deviations reduced mean loss further. This concern about
overconfident sharing matters even where geometric overlap is high.

Use no score here as evidence of a real astronomical subhalo. Next
check why high scores persist at the same galaxy locations without
an injection. Compare how the no-halo fit models the main lens and
bright galaxy features there, keeping physical bounds in both fits.
Recalibrate before testing a changed detector. The final sealed data
remain untouched.

## Reproduce the tables

Run the committed scripts against the archives. No instrument data
or retraining is needed to reconstruct the tables.

```
.venv/bin/python scripts/s3_arc_prediction_report.py
.venv/bin/python scripts/s3_arc_search_report.py
.venv/bin/python scripts/s3_arc_prediction_report.py --repeat
.venv/bin/python scripts/s3_arc_bounds.py
.venv/bin/python scripts/s3_arc_bounded.py
```
