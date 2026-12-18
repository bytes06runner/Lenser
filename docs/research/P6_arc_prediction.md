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
