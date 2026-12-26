# D-422 · What weakens the direct score?

## Analysis frozen before reading the contrasts

[D-421](P6_arc_lens_interaction.md) found that the direct target
sometimes weakens even when its location still wins. [D-376](P6_arc_template_strength.md)
looked at different fits and a different score. [Despali et al.](https://arxiv.org/abs/2111.08718)
study how image quality and configuration change lens sensitivity.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) explain why
a smooth model can absorb a perturbation. Changing weights can also
change a projection without changing the physical halo.

Read only the D-420 development projections, using earlier archives
for verification and coordinates as in D-421. Retain all pairs and
disks. Fix the light prediction, transferred pattern and measurement
term in each context. Primary is the nearby III comparison B to J.
Check the B to S and B to L switches and alternate contexts. Exclude
the synthetic additive map because it has no unique energy.

For each trial form Q = mean(q), N = 1 / sqrt(mean(E)) across paired
exposures, then z = Q N. Split direct and smooth rows before scoring.
Compare the two replacement orders and average marginal effects
as in [Chen et al.](https://arxiv.org/abs/2207.07605). With subscripts
for baseline and destination, the contributions are

    projection = (Q1 − Q0)(N0 + N1)/2
    normalization = (N1 − N0)(Q0 + Q1)/2

Check both paths and the sum on every trial and component. The
projection includes the inverse covariance. It is not a pure test
of pattern shape. A positive common template factor a multiplies Q
by a and divides N by a at both endpoints. This leaves even the
split unchanged, correcting the wording in the handoff. Scaling
only the destination changes the split but leaves the score fixed.
Check common scaling and half and double destination scales. Keep
the actual physical scale primary. Do not select a factor.

Use D-421 exact strongest competitors including zero and average
exact ties. Report effects on the isolated halo target, direct
gap and full gap with separate smooth contributions. Track the
cost of reopening all competitors. Check every endpoint, clearance
of the fixed matched control, and all original margin changes.
Count direct declines beyond D-419 tolerance, including which
component is more negative on such examples. Show both paths,
mean absolute contributions, signed effects, per-pair results and
galaxy omissions. Average pairs per disk and disks per galaxy before
averaging galaxies equally. Call an absolute lead stable at native
scale only across orders, order average and omissions. This is a
sensitivity calculation. No tuning, new fits, detector change or
holdout access. A weakened score does not measure physical light loss.

## Reading the [tables](../generated/P6_arc_lens_scale.md)

At the archived physical scale the weighted projection has the
larger mean absolute contribution to the primary direct target
change. It leads in every nearby decline on the joint switch.
The average signed target change is positive nearby but reverses
when one of the nearby galaxies is omitted. A mean gain can coexist
with several declines. The inverse norm partly cancels the mean
direct margin gain against the old rival. For the full margin, the
largest positive signed contribution comes from the smooth projection
and reopening rivals costs part of that gain.

The template stays fixed across this switch. The weighted projection
can change because the metric changes. It cannot identify an error
in the physical shape. Doubling only the destination template swaps
the assigned driver in every nearby decline without changing any
endpoint. This reflects the units chosen for artificial intermediate
products. Neither a scoring defect nor a physical signal loss follows.
Keep the detector unchanged. Separate within-exposure responses from
the relative energy weights of the exposures next.

## Replay

The [report](../../scripts/s3_arc_lens_scale_report.py) verifies the
D-420 archive at `88d3d45` and replays D-421. Use a checkout with
full Git history and the project environment.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_scale_report.py | diff -u docs/generated/P6_arc_lens_scale.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_scale.py
```
