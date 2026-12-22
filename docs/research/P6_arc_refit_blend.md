# D-408 · Can averaging the new reconstructions rescue localization?

## Development question frozen before calculating blends

[D-407](P6_arc_exterior_repeat.md) changed the exterior noise and
found an isolated win when a prediction and filter were taken from
different refits. Reversing the pair lost the win. The same clean
target underlies both. This follow-up was motivated by that observation.

[Zackay and Ofek](https://arxiv.org/abs/1512.06872) combine matched
measurements with exposure-specific filters for point sources.
Our residuals share source structure, trials and hidden light.
We cannot assume independent information, add detection significance
or apply their optimality result. [Minor](https://arxiv.org/abs/2408.11090)
shows why changing image integration can alter substructure inference.
Combining existing scores leaves the image model unchanged, so this
test can rule out a narrow remedy without ruling out changes in physics.

## Fixed comparisons

Use the pinned D-407 development terms. Keep O out. For each endpoint
compare AA and BB individually with their equal signed mean, the
symmetric mean of AB and BA, and the mean over all fresh cells.
Repeat with equal weight on both endpoints. Average signed values
before clipping. A win requires a unique positive maximum at the
nearest trial. Track no-halo maxima, positive controls, signed target
changes and the margin over the strongest rival including zero.
Count disks in the full and nearby groups. Show every site and
galaxy, preserving the overlap and dependency warnings. These are
clean-target diagnostics on selected disks. The blends use no labels
to set their weights.

## Upper limit within this family

Let each row of X be one signed trial map. Each combination w is
nonnegative, sums to unity and applies across the entire disk.
Make one column of G for each rival k with entries X[j] − X[k]
within each row. Include the column X[j] for a zero rival.
With the true nearest index j known only in this diagnostic,
maximize min(Gᵀw) over w. For any distribution p on rivals,

    min(Gᵀw) ≤ wᵀGp ≤ max(Gp).

Find both simplex witnesses by linear programming, recheck the
actual lower and upper values and reject a wide gap. Only a positive
lower bound beyond numerical tolerance certifies a possible win.
A negative upper bound rules out a win. Keep boundary cases separate.
Report weights, binding rivals and bounds. No fitted weights are
proposed for use on unknown images.

Test matched maps across endpoints, then enlarge the set with both
crosses. Separate full injected maps from direct held response and
paired injection minus control. The last two require simulator truth.
A direct term omits the effect of exterior light on the estimator.
A paired contrast includes changes to the fit, noise amplitude and
filter. Neither is a deployable correction.

If even the matched bound fails, stop tuning averages on these sites.
If only an asymmetric enlarged set works, require an image-only
selection rule before any promotion. If the direct term also fails,
check the physical pattern, transfer and grid under a fixed filter.
If only the total fails, isolate the shared smooth residual. No new
draws, scoring changes or access to the holdout.

Also bound the exposure-symmetric subset by replacing each swap
orbit (AA with BB or AB with BA) with its mean before optimization.
Declare numerical uncertainty within 1e-8 times the maximum absolute
entry of G or unity, whichever is larger. Use this tolerance for
the scaled primal-dual gap as well. Fixed maps retain D-407 ties.

## [Results](../generated/P6_arc_refit_blend.md)

All fixed combinations missed the nearest location. Even choosing
the weights with the answer in hand fails for every matched full map
family, as well as for the enlarged family when exposures are treated
symmetrically. Permitting asymmetric crosses admits a win on 38709/210.
Its certificate uses only the BA direction already seen in D-407.
The data give us no reason to prefer that direction in a new image.

[D-392](P6_arc_source_hull.md) bounded an earlier family of maps
from the original measurements. Here the inputs are newly fitted
independent exterior draws and the target is clean. Neither result
excludes redoing the inference jointly, using spatially varying
weights or changing the physical forward model. A direct-only
block at 135499/114 deserves closer inspection. The nearest point
can lose even if its strongest competitor is very close to the halo.

Replay from the [D-407 archives](P6_arc_exterior_repeat.md) with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/s3_arc_refit_blend_report.py`.
