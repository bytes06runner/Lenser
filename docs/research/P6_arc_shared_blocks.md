# D-405 · What part of the covariance moves the peak?

## Motivation and protocol before replay

[D-404](P6_arc_shared_transfer.md) isolated the weighting effect on a
common positive residual. [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493)
study regularization in lens inversion. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
examine degeneracy between source and lens structure. A source term
can depend on the assumed lens. These blocks describe a fitted
uncertainty model. None is independently observed physical noise.

Use the D-404 masks, geometry, templates, raw data and exterior fits.
Preserve both template contexts. Recover the [D-386](P6_arc_anchor_covariance.md)
decomposition within each exposure fit using the original conditional
solve. Let M be the held measurement variance diagonal, S the source
covariance conditional on the lens and L the additional covariance
from the lens increments. Check C = M + S + L, symmetry, finite
entries and positive semidefinite blocks to D-370 precision.

The [exterior fit](../../scripts/s3_arc_exterior_warning.py) defines
M once from the same detector variance for both bases. Verify its
identity. Swapping M then has zero effect by construction. This says
nothing about whether M is accurate. Cross S and L in each pattern
context. Use N or C for each block, first S then L. Require the
unswapped endpoints to reproduce all D-404 components, energies,
orders and ties in their respective template context. Recompute
energies even when only covariance changes. Verify whitened and
direct component products. Keep direct held noise separate.

Apply D-404's conditional effects, interactions, signed target
contrasts, full-grid RMS, paired checks and omission tests within
each context. For the fixed contrast follow each NN covariance
rival within that template. Also average each block's signed
contribution over both template contexts before calculating RMS.
Require the combined S and L contributions to recover the D-404
signed mean weight effect for every trial. Check this independently
from the saved projections. The interaction is reported separately.

Primary comparison is the combined RMS lead on each observed nearby
injection. Show both pattern contexts, controls, all disks and the
same comparisons without direct held noise. Keep disagreement with
the nearest margins visible. Diagnose sensitivity only. Before
changing any weight require independent exposure calibration on the
same positive residual. Avoid inferring absolute uncertainty from
a contrast of two weight models. No shrinkage or deployment here.

## Reading the [report](../generated/P6_arc_shared_blocks.md)

The lens increment leads on the pooled nearby injections, but leaving
out galaxy 38709 reverses that ordering. The source term leads at
135499/113. At 135499/114 the grid magnitudes are close and the
lens term has the larger effect on the current rival. The change in
the paired target projection there remains negative in every cell.

At 38709/210 the source switch helps against the original rival
with Native lens uncertainty and hurts slightly with Cubic lens
uncertainty. The lens switch changes which rival leads. The deficit
grows further when the competitor can move. Both the fixed-rival
interaction and the change in competitor matter. These findings hold
in both template contexts. No crossed map earns a nearest win.

The source term conditions on the lens, and the lens increment
includes its coupling to source fitting. The common measurement
diagonal cancels in the block swap, yet it still affects every
inverse. A larger change in the lens term does not imply a larger
absolute lens error. Do not tune a universal weight multiplier.

## Reproduction

The producer at 6e057ec saved [per-fit products](../../results/p6/s3_arc_shared_blocks_v1.json)
at 8a49410. Its inherited cells and factors describe D-404. The
block_order field describes the D-405 keys. For example, NCN
uses the Native pattern, Cubic conditional source block and Native
lens increment. Within each pattern the [CSV](../generated/P6_arc_shared_blocks.csv)
columns select source then lens. For regeneration use the thread
limits in the [handoff](../HANDOFF.md) and full Git history.

```sh
.venv/bin/python scripts/s3_arc_shared_blocks_report.py
.venv/bin/python scripts/s3_arc_shared_blocks_report.py --maps
```

Only run the [producer](../../scripts/s3_arc_shared_blocks.py)
in a separate clean checkout of its original commit with the
development inputs and an absent destination.
