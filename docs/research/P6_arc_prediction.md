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
