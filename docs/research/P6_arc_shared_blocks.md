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
