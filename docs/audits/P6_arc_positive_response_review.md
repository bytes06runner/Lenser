# D-411 · Brightness constraint audit

[Full report](../generated/P6_arc_positive_response.md) ·
[Methods](../research/P6_arc_positive_response.md) ·
[Cost pilot](../generated/P6_arc_positive_cost.md)

## What was checked

- The pilot reviewer checked the sign of the response, the normalization
  of source light, the gradient penalty, visible counts and the frozen
  noise weights. The full producer also checks the other exposure's
  identity, the smooth image digest and the cropped clean light.
- A separate mathematical review checked the active-set optimality
  conditions, the full precision solve, the finite response identity
  and the subtraction sign. The global source energy bound need not
  hold for individual hidden pixels. The fixed covariance comparison
  uses the bound in whitened coordinates.
- The scoring residual retains the original positive fit. The finite
  response calculation refines both endpoints. Changing the scoring
  residual simultaneously would confound the test. The true injected
  light is used solely for the simulation diagnostics.
- A report review identified the need to propagate optimization error
  into leader stability, control peaks and paired changes. The final
  report includes those checks, denominator guards, omitted galaxies
  and a shared producer fingerprint. The bounds cover numerical
  optimization at frozen geometry. They exclude modelling uncertainty.
- The pilot and full reports reproduced byte for byte from committed
  archives. An attempted batch launch failed the clean-tree guard
  after a documentation edit. It produced no numerical output. The
  batch was run from the same clean producer as all the others.

## Independent numerical review

An independent reviewer used standard-library Python without project
imports. Every table row agreed at displayed precision. The original
joint scores matched the archived D-407 trial grid. The reviewer
reproduced the sign reversal under galaxy omission, the unchanged
source-only leaders, the control increases and the ranking of the
mean absolute margin shifts. No search decision was ambiguous
within the specified optimization allowance.

## Scope

Only the stored projections and diagnostics can be checked from
the archive alone. Per-pixel vectors and active-set iterations would
require rerunning the producer. The original clean targets and
repeated galaxy identities limit generalization. The no-halo peak
comparison does not establish a calibrated false-alarm rate. No
change to the search or evaluation of the sealed holdout was made.
