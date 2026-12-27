# D-433 · Can distinct arcs predict each other's residuals?

## Before scoring

Follow the [build sheet](P6_D433_plan.md) and the
[locked settings](../../configs/p6_s3_arc_detail_v1.yaml).
[D-317](../generated/P6_arc_fixed.md) motivates checking residuals
rather than assuming an exact lens. D-335 through D-337 used angular
windows and partner scores. D-365 perturbed grid origins. D-398 and
D-402 supply the cubic and signed machinery. Here we add a field of
correlated source detail to a conditional prediction, not to a halo
score. [Karchev et al.](https://arxiv.org/abs/2105.09465) incorporate
pixelation in a Gaussian process model. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
discuss degeneracies with potential perturbations. [Ray-guided
grids](https://arxiv.org/abs/2606.30620) motivate placing basis
centers where rays actually fall. We use a fixed low-rank kernel
approximation. We do not reproduce any of these fitting procedures.

### Roster and views

Use every D-407 A and B exterior draw, both matched scenes on
every disk. Verify pinned inputs, mask, source, draw and compact
exterior hashes. No O fit or historical prediction enters a fold.
Within the original exterior E, form diametrically opposite strips
in the inherited annulus. Use the half-circle of equally spaced
axes from the inherited angle count. Bound the transverse distance
by the detector search step times the specified factor. Require
the truncated blur footprint to be wholly on its own side of
the dividing line. Maximize the smaller count, then the total,
then take the earliest angle. Remove both views and all pixels
sharing their pre-blur support from E to obtain F. Check separation
against the original hidden mask. The two sides define views
geometrically, without assuming parity. A side may cross a
critical curve. Overlap is assessed separately.

Fit only on F. The solver receives a compact vector. Verify it
is unchanged after poisoning everything else. Fit the null lens,
refit positive cubic light, recompute the shot proxy from the
masked initial light and propagate joint signed lens and source
uncertainty as in D-402. Both reserved views receive a common
positive mean and a noisy covariance K given F. This is a working
approximation to uncertainty from a nonlinear fit. Keep the base
fixed in every arm. Swap donor T and validation V once, using
the same F fit. Neither direction conditions on any observation
twice. Evaluate all reserved pixels, even without a partner.

### Source model and support

Compute the source coordinates of every subpixel using only
the fitted smooth lens. Use an isotropic squared exponential
kernel with length equal to the inherited source step in arcsec
and rms equal to the adopted sky standard deviation in counts.
These are resolution and noise anchors, not optimized values.
Place inducing points on blur-weighted source centroids of reserved
pixels, starting farthest from their mean, then farthest from the
current set. Stop at the specified covering radius. Resolve ties
in detector order. Use the Nyström factor K_ray,Z K_Z,Z^(-1/2)
on the retained eigenspace and apply the original pixel integration
and blur. Call the resulting factor B. This models residuals
conditional on F only, without refitting F.

Measure partner support independently of the kernel. Deposit each
normalized blur footprint on the original linear source grid and
take the largest histogram intersection with a pixel across the
divide. Count pixels meeting the overlap floor. For an exposure to
qualify, the minimum covered fraction across **both** directions
and **both** scenes must meet the view floor. Require the specified
fraction of qualified exposures on each disk. Report coverage even
when the gate fails. Do not remove poorly covered folds. Empty masks,
invalid covariance, failed fits or missing draws stop the analysis.
No replacement or adaptive relaxation.

### Prediction and decision

Native has covariance K. Shared adds B Bᵀ. Unshared adds the same
diagonal blocks, with independent coefficients on the two sides.
Only cross-view detail differs. For each arm with added factor L,
report the joint effective degrees of freedom tr[Lᵀ(K+LLᵀ)⁻¹L].
Native has zero additional degrees of freedom. All arms condition
on the noisy T residual once using the Schur complement in the
build sheet. Check a low-rank update against direct conditioning
and test the zero-amplitude limit. No ground truth enters scoring.

Report per-pixel mean squared error in counts squared and negative
Gaussian log density in nats per pixel, including the log determinant
and normalizing constant. Lower is better. Average equally across
directions, draws, scenes, disks within galaxies and galaxies. Report
by direction, scene, galaxy and leave-one-galaxy-out. Primary is the
entire roster. Require both metrics lower for Shared than both
alternatives overall and under every omission by more than the
configured tolerance times max(1, absolute comparator, absolute
Shared). Require paired coverage too. Draws reuse scenes. No
independent significance claim. No tuning, original hidden scores
or sealed data. If this fails keep Native. Only a pass motivates
a separate D-429 style finite injection and localization test.

## [Finding](../generated/P6_arc_detail.md)

Keep the existing detector. Sharing the field reduced average
squared error slightly relative to independent fields. Removing
40818 reversed the gain against both comparators. The shared
model also gave worse predictive log density than independent
fields overall and after every galaxy omission. The large log
scores warrant checking the error model. A better log density
could come from wider uncertainty alone.

The overlap requirement failed on 38709/167. Other disks from
that galaxy did pass. These are opposite strips, which may cross
a critical curve. They are not known images of identical source
pixels. The overlap calculation drops mass outside the finite
grid, while the Gaussian kernel extends beyond it. This is a
conservative support diagnostic and a reason to examine coverage
before attributing the failure to the physics. None of the poor
matches were removed.

The observations here reuse the D-407 simulated exterior shot and
sky draws. A matched injection shares standard-normal draws with
its control but its shot term can differ. Overlapping disks and
reciprocal folds do not provide independent replications. The
experiment cannot determine halo retention or localization.
The rule for opening a separate development localization test
failed. No change to the live score, no holdout access.

## Reproduce

Use the original local development inputs in a clean checkout at
780a6e3 without D-433 results. Run a single batch at a time. The
producer refuses to overwrite archives. The inherited steps411
field describes parent history.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_detail.py "$batch" || exit 1
done
```

For archive analysis use full history including 6f406f1 and the
[report](../../scripts/s3_arc_detail_report.py) at 660abbe or later.
The last command requires local simulation inputs to rerun the
[masked fit check](../../scripts/s3_arc_detail_check.py).

```sh
.venv/bin/python scripts/s3_arc_detail_report.py | diff -u docs/generated/P6_arc_detail.md -
.venv/bin/python -m pytest -q tests/test_arc_detail.py
.venv/bin/python -W error::RuntimeWarning scripts/s3_arc_detail_check.py
```
