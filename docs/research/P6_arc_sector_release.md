# Why can refitting reverse a simulated halo response?

[Signed changes](../generated/P6_arc_sector_split.md) · [Conditional releases](../generated/P6_arc_sector_release.md) · [Previous screen](P6_arc_sector_error.md)

[Koopmans](https://arxiv.org/abs/astro-ph/0501324) uses extended
arcs to probe perturbations of the lens potential. [Vegetti and
Koopmans](https://arxiv.org/abs/0805.0201) model source structure
and potential corrections together. Here the narrower question is
how a *null* fit moves when the simulated image changes. None of the
conditional fits is available to a blind search.

## D-329

Use identical D-328 validation pixels within each restored pair.
For residuals r and fixed injection direction t, accumulate the inner
product of t with the injection-minus-control change in r. Compute the
same quantity on the difference between successive residual columns.
Their sum recovers the final numerator. Divide only after pooling,
using the sum of tᵀt over the same windows. Sites overlap. Removing
one contribution tests sensitivity of the sum, without changing any fit.

The low pooled response in the final stream comes from cancellation.
The same windows can give large increments of opposite signs in the
other stream. The reference energy remains substantial. A small ratio
alone would be misleading evidence of a physically invisible halo.

## D-330

Each row uses that same t even when the prediction operator changes.
The first contribution compares control plus the noiseless brightness
change with the control at fixed control geometry and source. The next
adds the change in the simulated shot term with shared random draws.
The sum F still uses a frozen nonlinear reconstruction. The downstream
signed prediction always uses the current image and the opposite window.

Starting at the control optimum, reoptimize both observations on the
exterior using the control normalization, noise weights and source
penalty. Release lens coordinates (L), positive source nodes (S), or
both (J), keeping the halo amplitude zero. Contributions are L−F, S−F
and J−L−S+F. These describe conditional changes of the nonlinear
expansion point. The signed layer still allows local lens and light
changes in every arm.

Initially keep the predictive variance at the control value. Add the
change from recalculating it at each joint fit. The report also shows
the alternate decomposition with brightness variance updated in each
arm. The final remainder to the independently fitted D-328 endpoints
mixes starting point, normalization, weight and solver effects. Bound
flags refer to physical limits. Optimizer completion does not prove
a unique minimum. No pixels or sites were dropped to improve a result.

## D-331

[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) motivate
comparing regularized reconstructions by their evidence. Here the
comparison is local and conditional. Consider the predictions before
adjustment and after the D-281 self adjustment. On the **opposite**
sector let r be the unadjusted residual and h the predicted error,
both whitened with its covariance. The log likelihood ratio at equal
prior odds is hᵀr − hᵀh/2. The archive stores the mean alignment and
power, so multiply their corresponding combination by the donor
pixel count. Apply the logistic weight w to the validation sector's
self correction. Cross-sector dependence and earlier site selection
preclude treating this weight as a calibrated halo probability.

Compute each validation MSE as the baseline MSE minus twice w times
alignment plus w² times power. Interpolate raw residuals, then
calculate the same paired projections. No new nonlinear solve. This
bounds the adjustment in each image, but a change in w between
images can still change the paired difference sharply.

## Findings and limits

In the sharply attenuated stream of the last galaxy the largest
negative group contribution among the conditional releases comes
from lens movement. Source movement also matters. At one influential
window the light term is larger, while at another the cold-fit
remainder is larger. The other stream has a different interaction
and remainder. The direct shot **change** and predictive variance
change are small here. This experiment holds the background noise
draw fixed within pairs. It cannot rule out noise changing the fit
between streams, nor does it test all optical errors.

The independently initialized fit differs substantially from a shared
start in some groups. A matched control supplies information that
would be missing in real images. Never use its fitted geometry as a
feature. The measurements concern previously used simulation windows,
with no new positions searched and no threshold changes.

## D-332

[Bounded result](../generated/P6_arc_sector_mix.md) · [Scalar limits](../generated/P6_arc_sector_limit.md)

For a common correction weight w the control loss is a − 2bw + cw²,
where a is the original loss, b the mean alignment, and c the mean
power. For positive c, strict improvement over both endpoints requires
w to lie strictly between max(0, 2b/c − 1) and min(1, 2b/c).
With zero power the endpoints coincide and no strict improvement is
possible. The intersection is empty. Allowing each hidden window and
metric to choose its own clipped b/c gives an optimistic lower bound
on loss. It cannot demonstrate that another region predicts that choice.

## D-333 and D-334

[Assignment check](../generated/P6_arc_sector_guidance.md) · [Ray overlap](../generated/P6_arc_sector_rays.md) · [Audit](../audits/P6_arc_sector_release_review.md)

For a uniformly reassigned weight on the same group's control windows,
the expected quadratic loss is mean(a) − 2 mean(w) mean(b) +
mean(w²) mean(c). This identity needs no randomized approximation.
The alternate continuous rule fits the opposite region by minimizing
the same quadratic there, using the constrained optimum. The same
galaxy loses to reassignment in both streams under both rules.

An angularly opposite region is only a candidate for a second view.
Reconstruct the D-328 exterior and require its original fit digest.
For each region, sum the rows of the blurred source operator separately
for the two signs of the fitted mapping's Jacobian. Normalize by the
number of pixels times the peak scale, preserving loss of grid support.
Reverse the parity channels of one distribution and sum the smaller
mass in each corresponding bin. Multiply the D-331 weight by this
overlap independently for each image. The overlap measures common
ray coverage on the fitted grid. It is not a flux fraction, and a
same-parity pair can also contain shared information.

## Reproduction

From the repository root with the recorded environment and local
parent assets, regenerate the reports from the committed archives.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for report in split release_report mix limit guidance rays_report; do
  .venv/bin/python "scripts/s3_arc_sector_${report}.py" || exit 1
done
```

The only new numerical replays were
`caffeinate -i .venv/bin/python scripts/s3_arc_sector_release.py`
at `7ce66ed` and
`caffeinate -i .venv/bin/python scripts/s3_arc_sector_rays.py`
at `86c90a3`. Use separate clean checkouts with absent output paths
for replication. Do not rerun in the archive checkout. The matched
release replay ran slightly over the local time estimate. Split any
larger future diagnostic or use a private remote worker.
