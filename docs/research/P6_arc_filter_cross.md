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

## Interpretation

[Full tables](../generated/P6_arc_filter_cross.md) · [Audit](../audits/P6_arc_filter_cross_review.md)

Predictive weighting leads variation in the signed projections across
the galaxy summaries. It also explains most of the changes in direction
between banks. Some depend on which swap is made first, so the reversal
verdict is mixed. The same disk can get better in both banks by different
amounts. When other disks get worse, the balance can change the sign of
the mean even with no individual reversal. This happened for the supplied
rays. The post hoc omissions show that none of the galaxy reversals
survives every omission. These comparisons share their images.

A large difference between weight matrices in this calculation says
nothing about which is more accurate in a new exposure. Both pattern
banks could share a bias. We did not measure an injected halo, a
full score, a false alarm rate or a localization improvement.

## Reproduction

With the existing development assets and [thread settings](../HANDOFF.md),
run the producer at 1774c4b in a clean checkout without its output.
The report at 831224f reads the committed archive including the parent
chain and adds the omission check. Existing results are never replaced.

```sh
.venv/bin/python scripts/s3_arc_filter_cross.py
.venv/bin/python scripts/s3_arc_filter_cross_report.py
```

## D-370 proposed · Which uncertainty term changes the weights?

Use the same controls and keep each D-368 residual and D-369 raw
contrast fixed. Recover the additive blocks in `arc_block.predict`.
The held measurement block is the diagonal of the held variances.
The source block is the source-only predictive covariance less the
measurement block. The lens block is the additional covariance after
projecting out the source. This ordering is conditional on the source
model. The lens block can also change when the source changes.

Cross the blocks from both fits in every combination. Check symmetry,
positive semidefiniteness of each component within numerical tolerance
and positive definiteness of every total. Never silently repair a failed
matrix. Replay the native totals and all D-369 endpoints. For each
fixed pattern, compare main effects and interactions on signed vectors
before squaring. Keep changes of energy separate. Preserve all offsets,
anchor and disk exceptions, galaxy means and omission checks. Specify
routing and near-tie handling before running. These hybrid uncertainty
budgets cannot calibrate the detector. Require independent exposure
checks, retained response on paired injections and evaluation at a
fixed false-alarm budget before any deployment claim.
