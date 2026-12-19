# Review of smooth-scene and joint decision experiments

## Scope

This is a development review. No sealed images were accessed. The
reported pairs use real galaxy light as input to simulated lenses.
The detector receives a single image. Simulation parameters are used
to generate injections, establish labels and check rendering.

## Fixed and learned corrections

- [D-259](../generated/P6_arc_null.md) passed independent mathematical
  review. The projected noise norm and template energy differ by the
  regularization cost. An augmented least-squares calculation checks
  the score and an explicit basis calculation checks residual scaling.
  All earlier reference fits and maps matched. Shared noise reuses the
  normal draws and changes the shot-noise scaling. Guarding can reduce
  both nuisance peaks and true responses. It has no nominal Gaussian
  interpretation.
- [D-260](../generated/P6_arc_background.md) passed independent
  coefficient, split and outcome verification. A separate ridge
  implementation checks grouped training and prediction. The risk
  estimate on the cutoff split measures average prediction loss.
  Locations compete through a maximum, so that loss is a poor proxy
  for discovery. The bootstrap excludes model fitting uncertainty.
- [D-261](../generated/P6_arc_mass.md) passed independent replay of
  pairing, angular scaling and outcomes. At fixed redshift and
  concentration both characteristic and truncation radii vary with
  the cube root of the parent mass. The deflection at the scale radius
  varies with its square. Inverting the angular conversion checks each
  new parent mass. The control keeps the original search template.
  A null result here cannot define a sensitivity limit.

## Joint decision and sparse hits

- [D-262](../generated/P6_arc_choice.md) passed independent replay of
  the gradient, scores, thresholds, group counts and primary paired
  interval. The catalogue replay reproduced the first eligible draws
  and emitted an identical report. The cutoffs are recomputed on each
  calibration resample. Training uncertainty is outside this interval.
  The training, cutoff and trial galaxies are distinct within this
  experiment. The earlier classifier pool overlaps by design.
- [D-263](../generated/P6_arc_choice_diagnosis.md) was checked from
  the saved fits. The margin signs, medians, resampled bounds and
  partition of misses agree. Positive margin changes can coexist
  with a winning peak outside the tolerance.
- [D-264](../generated/P6_arc_chance.md) passed independent numerical
  integration in polar coordinates and exhaustive enumeration of
  alarm overlaps from the raw records. Both methods that located a
  small injection did so on the same galaxy. The reference assumes
  the target position is independent of the selected peak. It does
  not estimate a survey false-alarm rate.

Replay with `scripts/s3_arc_choice_report.py --verify-catalog`,
`scripts/s3_arc_choice_diagnosis.py` and `scripts/s3_arc_chance.py`.
The comparison failed its improvement criterion. Keep the sealed
evaluation closed.

A separate nearest-neighbour tree built from the archived grid
reproduced the [D-266 coverage check](../generated/P6_arc_choice_diagnosis.md).
Every injected position has a candidate inside the scoring tolerance.
The proximity check leaves physical template mismatch unresolved.
