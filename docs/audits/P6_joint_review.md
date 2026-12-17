# Independent numerical and physics checks of the joint search

This is an exploratory methods review within P6. No method advances to the
sealed evaluation. No comparison with another project's model is implied.

| Question | Evidence | Review |
|---|---|---|
| Does the light respond to deflection with the correct sign? | [Model](../../src/lenser/joint_light.py) and [tests](../../tests/test_s3_joint.py) | PASS. Checked the radial derivative at fixed Einstein radius, knot centres, lens coordinates, optical projection and detector control. Numerical differences reproduce the analytic derivatives. |
| Is the comparison paired? | [Joint run](../../results/p6/s3_joint_v1.json) | PASS. Independent recomputation from saved maxima and truth reproduced the matched calibration budgets, balanced slopes, group comparisons and paired intervals. The review also regenerated a development negative from each view. |
| Is small-halo recovery established? | [Paired intervals and counts](../generated/P6_joint.md) | FAIL. A position gain can coexist with an interval touching zero for flagged recovery. The lower-mass improvement cannot be attributed to the knot gradients. |
| Is the source transfer reliable? | [Hubble morphology run](../../results/p6/s3_joint_cosmos_v1.json) | FAIL. The independent check verified the source IDs, pairing, unchanged thresholds and false flags. Every COSMOS image landed in the high residual band. Both apparent joint successes on twins had flagged negative companions. |
| Does changing the source recipe establish robustness? | [Sampling and source variation](../../results/p6/s3_joint_stress_v1.json) | UNCLEAR. The reconstructed placement and variation draws, balanced slopes and paired intervals agree. The change in position gain is inconclusive. The finer fit has no cutoff. |

## Limits on interpretation

- A review of the screen found that it does not require an advantage over
  the host-only template. Much of the large-mass recovery also appears
  with that template. Credit the joint fit comparison as a whole.
- A small tail of the negative score distribution sets the thresholds.
  The independent delete-one calculation agrees with the public sensitivity
  range. A single calibration omission can change the magnitude of the
  larger-mass recovery. This check does not measure full calibration uncertainty.
- Parameter bounds can invalidate local linear approximations. A pooled
  convergence rate can hide problems within a single view. The public
  tables report fit limits and bounds by mass and source. No case was removed.
- The small-mass successes need particular caution. The negative companion
  can already have its maximum at the injection location. A quiet twin
  checks its flag, not whether that maximum has moved.
- Numeric within-split indices recur across development runs. The base seed
  is part of the random stream identifier. The overlap check uses image,
  lens and source content as well.

## Simulation-only response audit

Independent replay regenerated all D-204 and D-205 scene views. The hashes,
fitted residuals, signed projections and summaries agreed. The reviewer
checked the nuisance projection by singular value decomposition. See the
[response table](../generated/P6_joint_signal.md). Model error here also
includes fitting noise. A large absolute mismatch can reinforce the halo
or cancel it. This check uses the known position. It cannot establish a
detection limit or a cause unique to clumpy sources.
