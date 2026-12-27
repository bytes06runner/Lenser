# D-431 · Suppress disagreement between exterior predictions

## Protocol before running

[D-430](P6_arc_lens_path.md) excluded a line segment of precision
matrices. Test a distinct, singular change along one direction.
[Erler et al.](https://arxiv.org/abs/1809.06446) show how to impose
a zero response to an unwanted template in a matched filter.
[Alsing and Wandelt](https://arxiv.org/abs/1903.01473) project
sensitivity to nuisance parameters out of summaries. Here the
unwanted pattern is *estimated*, and it could contain the halo.
[Nightingale et al.](https://arxiv.org/abs/2209.10566) find subhalo
candidates sensitive to the assumed lens mass distribution.
Disagreement between source predictions cannot diagnose every
shared error of a lens model.

Replay every [D-429](P6_arc_lens_pool.md) scene with its own
exterior counts. Keep the disk, masks, trial grid, fitted covariance
K, original positive prediction μ and transferred Cubic template t.
Use the joint Cubic operator O. Form d = μ − O y_ext using the same
fit's exterior pixels. [D-402](P6_arc_exterior_warning.md) used an
exposure mean and tested a warning. Here the filter must ignore
any multiple of this particular per-fit discrepancy.

With the inverse K inner product, project before pooling exposures.

    u = t − d <d,t>/<d,d>
    q = <u,y_hidden − μ>
    E = <u,u> = <u,t> = <t,t> − <d,t>²/<d,d>
    score = mean(q) / sqrt(mean(E))

The amplitude q/E has unit response to adding t with the fit
fixed. The score responds by sqrt(E) on a single fit. Preserving
amplitude does not preserve sensitivity. Verify the energy identity,
orthogonality, equal projections under both predictions and agreement
with a direct solve. If d is zero keep t. Normalize nonzero d by its
maximum absolute entry before whitening to avoid underflow. Stop
on nonfinite inputs or retained energy at or below machine epsilon
times original energy. Report the minimum energy fraction over all
trials and both scenes, and the injection target fraction from sums
over each pair. These are model quantities.

Use all D-429 gates unchanged, including every control maximum,
nearby direct signal and lift, regional wins, new repeated nearest
recovery above control and galaxy omissions. Report individual
margins with fixed and reopened rivals. Score clean hidden counts
after noisy exterior fits. Injection truth is evaluation only.
Repeated pairs on selected simulations are dependent. No holdout,
threshold fitting, fresh training or changes to Native.

## [Outcome](../generated/P6_arc_lens_null.md)

Keep Native. The mean nearby gap improves under each galaxy omission.
Individual improvements are mixed. The average direct effect at the
target changes sign between omissions and some targets lose signal.
The difference between target scores in the injected and control
scenes also falls in some comparisons. No nearest win is recovered,
and some controls get stronger peaks. The filter can be insensitive
to the specified discrepancy while both predictions share a bias.
The next check is whether partial suppression could ever recover a
nearest win on these maps.

## Reproduce

With the local D-407 development inputs, in a clean checkout at
5bfd7e3 without the D-431 outputs, run sequentially. Never replace
an archive. The inherited steps411 field records parent provenance.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_lens_null.py "$batch" || exit 1
done
```

For archive-only verification use full history including 1c3f17a,
the [report](../../scripts/s3_arc_lens_null_report.py) from 09d308b
and the same thread settings.

```sh
.venv/bin/python scripts/s3_arc_lens_null_report.py | diff -u docs/generated/P6_arc_lens_null.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_null.py
```
