# Can a single blend of the archived corrections satisfy the safety requirements?

D-350 · [D-343](P6_arc_bank_error.md) · [D-349](P6_arc_mean_gain.md) · [Method](../research/P6_arc_bank_error.md)

One set of nonnegative weights for every site, offset, exposure and scene. The unchanged score can take any remaining weight. Each condition requires a nonnegative change in the favorable direction. Control checks use just the original peak. Passing these necessary conditions would not establish localization.

Conditions | Rows | Corrections not ruled out
---|---:|---
frozen | 6 | self
paired | 6 | self, low, high, mean_only, soft_low, soft_high
control | 16 | unchanged only
frozen + paired | 12 | unchanged only
frozen + paired + control | 28 | unchanged only

## Elimination steps with all conditions

Each row has no favorable component remaining. Minimum loss is per unit weight among the newly excluded corrections. Exact signs use the archived values.

Galaxy, stream, site and check | Excluded | Minimum loss
---|---|---:
135499 A 113 frozen | low, high, mean_only, soft_low, soft_high | 0.00019759561
38709 A 210 paired | self | 0.1684163

This is a bound on these saved maps only. It excludes neither new estimators nor rules that depend on the image. No weights were trained or used for decisions.
