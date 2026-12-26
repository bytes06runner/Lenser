# D-424 · Weighted signal length or pattern alignment?

## Frozen matched replay

[D-423](P6_arc_lens_pairing.md) isolated the change within each
exposure. D-420 kept the cross product q and template energy E but
did not store the signal energy D for every weighting. Recover that
missing scalar for each exposure and covariance using only the same
development inputs and the same D-420 exterior reconstruction.
Reproduce the keys, masks, identifiers, all template energies and all
projection rows. No new draws, fitting choices or changed algorithm.
Use the existing short local batches. Stop on any mismatch.

[Normalized overlap](https://arxiv.org/pdf/gr-qc/0612100#page=6)
separates response length and shape in matched filtering. This is
a mathematical analogy across applications. [Erler et al.](https://arxiv.org/abs/1809.06446)
discuss spatial templates and contamination. [D-376](P6_arc_template_strength.md)
used a related angle on different data. Here K is the fitted
covariance. For hidden direct injection h and transferred pattern t,

    D = hᵀ K⁻¹ h
    q = tᵀ K⁻¹ h
    E = tᵀ K⁻¹ t
    r = q/√E = √D × (q/√(E D))

Require finite positive powers, Cauchy–Schwarz and agreement of a
triangular whitening with a direct solve. Check the resulting cosine
against explicit normalized vector products. Reject undefined
directions. No truth in a search decision. Evaluate the pooled
identity using means of D, E and q, equivalent to stacking exposures
with a common scale. A scalar length shared across all trials cannot
change their direct ordering. Check this against the original maps.
Both length and angle depend on the fitted weighting, even though the
actual signal and trial pattern stay fixed during a block switch.

## Reading rules

Use the D-423 groups, contexts and switches. Primary is nearby III
B to J. Split each exposure response into length and cosine effects
by averaging both switch orders. Multiply these effects by the mean
of the two D-423 exposure weight vectors and sum over exposures to
recover the D-423 response effect. Verify it and keep the separate
weight change. Independently split the pooled direct target and
direct gap into length and alignment, checking every trial and the
strongest rival including zero. Report both orders, signed and mean
absolute effects, individual declines, galaxy omissions and competing
locations. Stable magnitude requires agreement over both paths,
the mean and every omission within a context. Check the direct
cosine at the true nearest trial against the best rival and report
unchanged full wins and matched control clearance. Separate the
contribution to score changes from a persistent wrong location.
No threshold, chosen scale, training or holdout.

## [What the replay shows](../generated/P6_arc_lens_norm.md)

In nearby III, switching both uncertainty terms changes the target
mostly through weighted signal length. This also holds within the
exposures after accounting for the change of exposure weights.
The nearest margin is more sensitive to alignment. Both magnitude
orderings survive the omissions and the alternate paths in this
comparison. Direction is less consistent. In particular the average
target change reverses sign depending on the remaining galaxy.

A drop at the target need not make its location less competitive.
The direct gap improves in most of the pairs with a declining
target. At 135499/114 the direct competitor at 29 still beats the
nearest trial at 30 on both pairs. This happens before adding
the smooth error. Elsewhere nearby the isolated signal picks the
nearest trial but the full map loses it. See the individual rows.
Neither switch is an improvement in nearest wins.

The angle measures alignment in a fitted metric. It is sensitive
to pixel weighting even with fixed physical templates. A location
that aligns better than the nearest grid point need not indicate
incorrect halo physics. The injected position lies off grid.

## Reproduction

Use a clean checkout at bd83e4c with the original D-420 local
development inputs in place and all new output paths absent.
The [producer](../../scripts/s3_arc_lens_norm.py) checks the original
draws, fits and projections. Never replace an existing result.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_lens_norm.py "$batch" || exit 1
done
```

For archive-only verification use the same thread limits with a
checkout containing the [report](../../scripts/s3_arc_lens_norm_report.py)
and full history. It verifies the power files at 7d8ec0e.

```sh
.venv/bin/python scripts/s3_arc_lens_norm_report.py | diff -u docs/generated/P6_arc_lens_norm.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_norm.py
```
