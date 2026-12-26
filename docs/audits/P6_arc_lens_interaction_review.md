# D-421 · Independent checks

A separate calculation used the D-420 raw projections and
[geometry](../generated/P6_arc_refit_radius.md) with the standard
library, without project imports or access to the D-421 report.
It reproduced the primary fixed-rival decomposition, reopening costs,
selection effect, direct response counts, omission results, limiting
competitors and common intervals. The independent count used strict
signs. Its primary declines agree with the report at replay tolerance.

A static reviewer checked the algebra, control and scaling rules.
The review prompted explicit exact rival labels alongside the
tolerance-based labels and absolute direct changes alongside signed
averages. The reviewer checked the revised [tables](../generated/P6_arc_lens_interaction.md)
against the earlier bounds and found the inherited rows unchanged.
All displayed interval decisions agree with the independent
maximum-gap calculation.

Unit tests cover changing competitors when scores add exactly,
a gain in full margin despite a weaker direct response, exact and
near ties including zero, and the separate component substitutions
under both measurement choices. The report regenerated identically.

The score interaction includes the effects of matrix inversion and
normalization. A change of rival can affect a margin even if the
scores add exactly. The isolated halo score is simulation-specific.
These are checks on previously examined images, with no independent
galaxy validation, new fit or holdout access.
