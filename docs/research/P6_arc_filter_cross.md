# D-369 · What makes the halo comparisons disagree?

[Original plan](P6_arc_fit_noise.md) · [Control archive report](../generated/P6_arc_supply.md)

## Physical scope

[Hezaveh et al., section 3](https://arxiv.org/pdf/1601.01388#page=4)
treat uncertainty in the lens and source during a linearized subhalo
search. [Vio and Andreani](https://arxiv.org/abs/2107.09378) review
matched filters and the difficulties of interpreting peaks in a search.
Here we borrow the inverse covariance inner product. We do not assume
stationary noise or infer peak significance from a single projection.

Our pattern includes the predicted halo shape, its amplitude and
the part absorbed when fitting the exterior. The weights include
pixel correlations and uncertainty propagated from lens and light
coefficients by `arc_block.predict`. A swap changes the entire
predictive covariance. It cannot isolate camera noise. A combination
from different fits need not describe a realizable lens.

## Calculation specified before running

Only the previously inspected no-halo controls enter. For each disk,
keep the D-368 mean residual for each anchor and arm fixed. Restore
counts once with the common pixel scale. Recover the ordered template
differences U by multiplying the whitened differences by their own
lower factor. Check against direct exterior subtraction. For each
pattern b and weight c evaluate

`q_bc = (L_c^-1 r)^T (L_c^-1 U_b) = r^T C_c^-1 U_b`.

Use triangular solves on the left and a direct solve with the original
covariance on the right. Compare every native offset with D-368.
Archive all signed cells, inverse variance summaries, covariance
diagonal summaries, lens bounds and normalization peaks.
The signed cross term omits template cost and direct held noise.
A high value alone cannot establish a false alarm.

### How much does each ingredient change the projection?

Order cells AA, AB, BA, BB, with pattern first. Use the D-366 balanced
contrasts for mean, pattern, weights and interaction. The last is a
quarter difference of differences. Apply them to signed vectors before
averaging their squares over all noncentral offsets. Include zeros.
Report Padded, Rays, Centered and Light, plus each signed change from
Padded. Archive the remaining D-368 arms for replay only. Check closure
and that AA minus BB equals twice the sum of pattern and weight effects.
Interaction can affect the paths without entering that diagonal difference.

Compare only pattern, weights and interaction energies for variation.
A unique largest term must agree across all galaxy means and both
anchors for each row type. Summarize Padded and the paired changes
separately. A tie or disagreement is mixed. No pooled vote.

### When does the choice reverse the apparent benefit?

For each substitution use the change in mean squared projection from
Padded. Verify this equals the mean square of the signed change plus
twice its mean product with Padded. Average energies equally over disks
within a galaxy before comparing. Use the D-366 numerical tolerance
on compared energies throughout.

Only opposite strict changes for AA and BB are reversals. Attribute a
reversal to patterns if AB follows AA and BA follows BB. Attribute to
weights if AB follows BB and BA follows AA. Otherwise report mixed,
including a tied intermediate. Report tied endpoints separately.
Require a common explanation for every galaxy reversal across all
substitutions and anchors, or report mixed. If none reverse, say so.
Show disk exceptions independently. Do not interpret repeated disks
or anchors as independent samples. No detector promotion or changes
to the sealed evaluation.

### Post hoc sensitivity check

The initial report showed different reversal frequencies at the
disk and galaxy levels. Without changing the decision rule, list
every galaxy reversal with its constituent disk reversals. Recompute
each after dropping each disk in turn, keeping the same anchor and
substitution. Count strict reversals retained and unchanged attributions.
This is an influence check on repeated data, not a confidence interval.
