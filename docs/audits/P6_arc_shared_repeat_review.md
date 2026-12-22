# D-406 · Independent review of fresh hidden noise

**Scope.** The [test](../generated/P6_arc_shared_repeat.md) varies
only the measurement noise of the hidden pixels. Both fitted filters
score the same hypothetical mean exposure. It cannot predict the
response to refitting the visible light.

- Static review checked the simulator variance, optical masks, input
  pins, signs, mean-energy normalization and the common noise draw.
  Multiplying the pooled weights by pixel variance preserves the
  covariance between the fitted projections. The producer checks
  every gap against a direct calculation from pixel weight differences.
- A separate reviewer read the archived means and covariance matrices
  without importing project code. The replay reproduced all conditional
  simulation rows, fixed-rival comparisons, targets and summaries.
  Pixel-space covariance construction received code review and internal
  checks. The reviewer did not independently regenerate the pixel data.
- The report uses the original positive-refit r peaks as control
  targets. These can differ from the D-398 z anchors. Injections
  use the previously recorded nearest trial. Cases without a positive
  control maximum have no target.
- A separate check formed a matrix with rows equal to target minus
  rival unit vectors and the target unit vector for positivity.
  Applying it directly to the covariance and mean reproduced the
  tightest conditions and log bounds without the simulation root.
  Tests cover equal directions, opposing filters, invalid covariance,
  deterministic ties, absent targets and probability underflow.

No new galaxies, independent exterior fit, threshold decision or
holdout evaluation. These bounds apply to the specified simulation
law and frozen search grid. No weights were changed.
