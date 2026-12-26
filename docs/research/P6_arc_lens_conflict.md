# D-418 · Which part of the fit changes the conflicting bounds?

## Fixed comparison

[D-417](P6_arc_lens_bound.md) found incompatible inequalities with
the original fit on 135499/114 B. Studies of [source systematics](https://arxiv.org/abs/2502.18571)
and [smooth lens complexity](https://arxiv.org/abs/2310.10714)
motivate separating the prediction and filter. Both depend on the
fit, so a swap is an accounting exercise. It cannot identify the
true source of a physical error.

Use exactly the D-417 inequalities on the same development roster.
For each fit test H_d + u M_pf versus u C, with p supplying the
predicted image, f the full smooth filter and d the direct filter.
All three labels range over control and injected fits. Hold the
actual no-halo control score C fixed before scaling. Normalize each
projection with its own filter energy. Never renormalize a sum.

The main comparisons require d = f. CI changes the prediction from
II, IC changes the filter. Reproduce both D-417 endpoints. With
d held at I or C, compare the feasible intervals at the same p,f.
When f differs from d the hybrid is only a component check and
has no interpretation as a single fitted filter. Construct every
map before using labels, check all original endpoints against D-416,
and retain exact strict bounds plus the separate maximum-gap check.

For each combination report the simultaneous nearby interval for
the nearest and control rules, each exposure pair alone and each
nearby galaxy omission. Include both-pair results for all disks
individually. Show the binding competitors and margin for 135499/114 B
and the intersections across all nearby directions. Use the D-417
numerical and tie rules. Compare directions of feasibility changes,
including any dependence on d. An interval without a robustly positive
minimum gap cannot count as a pass. No selection of a fraction, tuning,
new observations, score replacement or access to the holdout.
