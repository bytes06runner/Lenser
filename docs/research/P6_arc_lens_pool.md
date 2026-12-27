# D-429 · Use the same pixel covariance across exterior fits

## Before scoring

[D-428](P6_arc_lens_metric.md) found a large effect from changing
the fitted metric of a control. Test an intervention on each image
alone. [Linear pooling](https://arxiv.org/abs/2008.05854) studies
combinations of sample covariance matrices. [Besson](https://arxiv.org/abs/2006.14874)
examines mismatched filtering. Our inputs are fitted prediction
covariances from repeated noisy fits to the same underlying object.
They are dependent and can have different errors. Neither reference
establishes optimal weights or calibrated uncertainties here.

Use all original D-407 controls and injections, separately. Work
within one image and disk only. Retain the original Cubic prediction
and transferred template for every exposure. Let K_i be its fitted
covariance on the hidden pixels. Compare native K_i with

    K_pool = mean over the A and B exposures of K_i.

This arithmetic average is positive definite when each K_i is.
For any nonzero vector x the quadratic form is the mean of positive
quadratic forms. It minimizes the sum of squared Frobenius distances
to the inputs by completing the square. This does not make it a
prediction-error covariance of the mean. No division by the number
of draws beyond the average. Pool before solving. This differs from
averaging scores or precision matrices. No pooling between galaxies,
between control and injection, or across disks.

## Guardrails and readout

Check fit identities, masks, draw hashes, positive definiteness,
symmetry, permutation invariance and the original D-407 native
projections and energies. Compute the full score from the clean
hidden image minus the fitted prediction. Independently verify
against the smooth plus injected decomposition. Only the evaluation
can use an injection label, target location or the other scene.
Keep per-pair normalization, positive peaks, ties and signed
margins against all other trials and zero. The two pair scores
now share a metric. They cannot be independent replications.

Primary is nearby with the same roster as D-427. Report both pair
scores separately for every disk. Include nearest and regional
wins, paired control clearance, wins lost or gained, repeats,
control maxima including zero, target signed response to the direct
injection, paired lift and nearest margins. Report changes in
the full margin with both fixed and reopened rivals, separating
direct and smooth contributions. Check the algebra at every trial.
Average pairs within disks, disks within galaxies and galaxies
equally. Show all disks and galaxy omissions alongside nearby.

Carry this rule forward only if a new repeated nearby nearest win
clears the corresponding control on both pairs, no nearby nearest
or regional win is lost, no nearby signed direct target or paired
lift decreases, no control maximum increases anywhere, and nearby
mean margin improves with and without each galaxy. Use the D-419
tolerance for response changes. No tuning, selection among weights,
new training or holdout. Even a pass is only a reason for independent
development testing. These clean hidden targets omit detector noise
at the searched pixels and use previously selected disks.

## [Screen result](../generated/P6_arc_lens_pool.md)

Reject pooling. The nearby mean margin improves even after leaving
out each galaxy, yet the full winner never reaches the closest trial.
The change in the smooth residual contribution accounts for the gain
against the original competitor. The direct contribution opposes it.
Reopening the rivals reduces the gain further.

Every nearby signed direct target declines. The location within the
inherited radius is preserved where it previously won. This does
not ensure exact recovery. A control peak can rise even when an
injected margin improves, as on 38709/167 B. A larger control score
is a warning sign, not an estimated false-alarm probability.

These are repeated fits to the same simulated objects and a clean
hidden image. The results cannot support claims about new galaxies.
Before testing other weights, check whether any convex mixture of
the two **precision** matrices could recover the nearest location.
That question can be addressed from unnormalized archived products.

## Reproduction

Use a clean checkout at 70cb3b8 for the [producer](../../scripts/s3_arc_lens_pool.py)
with the original D-407 local inputs and no D-429 files in place.
Keep existing archives intact. The earlier steps411 field is inherited
provenance. Only the covariance changes in the new score.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_lens_pool.py "$batch" || exit 1
done
```

Use the same thread settings with full history and the
[report](../../scripts/s3_arc_lens_pool_report.py) at 4fafecb or later
to verify the archives at bfc1127.

```sh
.venv/bin/python scripts/s3_arc_lens_pool_report.py | diff -u docs/generated/P6_arc_lens_pool.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_pool.py
```
