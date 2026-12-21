# D-395 · Exposure exchange review

An independent calculation with numerical arrays from the raw
development archive reproduced the nearby counts of either and
both orders, both symmetric fitted rules and separation from
matched controls at 38709/210. The reviewer also recovered the
predictor, source geometry and lens covariance assignments in
every individual win. See the [table](../generated/P6_arc_source_exchange.md).

The scoring function receives the measured unit score and penalty.
It reconstructs the linear term and checks profiled scores against
the direct sum of simulated terms. Each complementary pair is used
once. Tests cover exchange invariance, shared rescaling, null and
control ties, and a case where independently maximizing strengths
changes the answer. The common-strength score is bounded above by
the average of the individual maxima at each location. This ordering
does not imply an ordering of the winning locations.

Replay with the handoff thread limits.

```sh
.venv/bin/python scripts/s3_arc_source_exchange.py
```
