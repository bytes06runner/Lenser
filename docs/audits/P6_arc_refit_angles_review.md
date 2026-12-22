# D-410 · Direction check review

A static review checked common-angle intersections, wraparound,
the cosine rule, ties, constant distances, paired heights and
the inherited inclusive boundary. It identified a potential roundoff
issue for an on-axis peak at exact equality. A regression test now
covers that case. The replay after the fix was byte-identical.

A separate reviewer used development positions and independently
reproduced the [observations and coverage](../generated/P6_arc_refit_angles.md)
including the maximum Cartesian grid discrepancy. The direction
coverage for the distinct repeat event is confined to Cubic at
135499/114. Its mean maps select the same trial in the injection
and control. A common reference direction cannot put that trial
both inside and outside.

This is a reference-position calculation. Varying a physical
perturber would also change the image, fit and score. No independent
position prior, detection probability or holdout claim follows.
