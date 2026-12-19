# Angular model comparison checks

## D-297

A separate code review checked the sign of the ray substitutions
and the interaction. The fixture recovers an exactly representable
host and checks additivity for a general angular field. Combined
coefficients agree with the D-296 bounded reference. Interpret the
signed quantities only along the same selected directions.

## D-298

The new deflection derivatives are checked by finite differences of
the potential and a separate forward brightness calculation. A dense
least-squares fixture checks both residual gains. In each exposure
the projected scores computed using singular vectors are checked
against a QR decomposition and differences of squared residuals.
The expanded span cannot increase template energy. The original arm
reproduces the D-292 design score arrays. The same solver handles
each exposure without access to its partner.

Before calibration the review identified a missing explicit link
to the design replay, the need to preserve fit failures and the risk
of accidentally recomputing cutoffs after the test. The runner now
checks all design maps, binds the design record, compares stamp lists
across stages and saves the thresholds in the calibration record.
An individual fit exception blocks comparison and produces an
incomplete record. A hard process failure can still interrupt the run.

Calibration and evaluation must have matching code fingerprints.
Image hashes and foreground fit digests must reproduce the historical
development records. Selections use unique source IDs, seed paths,
exposure hashes and stamp hashes. These checks detect exact duplicates.
They do not establish independence from all prior classification work.

## Statistical readout

Both methods use the same calibration resample and the same paired
evaluation resample in each iteration. The resampling of calibration
and evaluation is independent. Recompute both cutoffs with a floor at
zero. Count strict exceedances. Repeated indices can create ties.
A separate review of the analysis code checked the signs, cutoffs,
discordance test and paired resampling. The empirical false alarm
guard does not establish a bound on the population false alarm rate.
A difference interval with no discordances cannot show equality.

## Decision check

An independent recount reproduced the control order statistics,
paired counts and the [failure breakdown](../generated/P6_arc_modes_diagnose.md).
For the [score changes](../generated/P6_arc_modes_margin.md) the reviewer
checked the winning index, separation, score at the original site,
reselection term and cutoff change. The added hit used the same mass
and site. Its score fell. The reduction in the calibrated cutoff more
than offset that decline. The expanded search lost nearby winners and
gained none. The data fail the required positive lower gain and
no-extra-false-alarm conditions. Keep the comparison exploratory.
