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
