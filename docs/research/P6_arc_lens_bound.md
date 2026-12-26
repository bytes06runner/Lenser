# D-417 · How much smooth error can remain?

## Before calculation

[D-416](P6_arc_lens_freeze.md) suggests two obstacles. A smooth
residual can defeat a good direct location. At another site both
direct filters already prefer a close neighbor. Local sensitivity
varies across strong lenses, as discussed by [Despali et al.](https://arxiv.org/abs/2111.08718).
Here we calculate a deterministic feasibility interval on selected
simulations. [D-400](P6_arc_source_feasibility.md) varied direct
noise and smooth mismatch on earlier maps. Here the hidden target
is clean, the exterior draws are the D-407 repeats, and we compare
the injected fit against a frozen control fit.

Build all D-416 maps before loading target positions. For the original
II and control-frozen CC separately let H be the direct score, M
the corresponding smooth projection, and C the no-halo score. At
retained fraction u in [0,1] compare H + u M against u C. This
scales the smooth score in both scenes without changing the weights,
direct halo or trial positions. It is a hypothetical intervention.
No image-only method for doing this is assumed.

At nearest trial j require strict positivity and superiority to
every other trial k. For the control check additionally require
superiority to every no-halo score. Each constraint is affine.

    H_j + u M_j > 0
    H_j − H_k + u (M_j − M_k) > 0
    H_j + u (M_j − C_k) > 0

Use exact rational arithmetic on stored floating values to intersect
all the open half-lines with the closed domain. Retain boundary ties,
zero slopes and conflicting lower and upper limits. Identify the
binding positions, including zero. Check each result independently
by maximizing the minimum gap with a linear program. Flag maxima
within 1e-7 of zero as unresolved. Verify endpoints against D-416
with its own tie rule. Recompute both fits and each exposure pair,
intersect within disk and across all nearby disks, and omit each
nearby galaxy in turn. Include disks where the direct term fails.
Show both localization and the extra matched-control requirement.

Report infeasibility and narrow intervals without selecting a
fraction for later evaluation. If no fraction works, identify the
competing locations and whether the contradiction persists without
the control. No new fits, parameter selection or holdout access.

## [Findings](../generated/P6_arc_lens_bound.md)

No single fraction lets II win across all nearby patches. At
135499/114 B the nearest point must beat trial 29, which requires
more residual than trial 23 allows. The conflict persists without
the control constraint. Removing the entire residual is also
insufficient. The direct halo term already prefers trial 29.

Freezing both parts of the fit at the matched control gives a narrow
open interval shared across the nearby disks and both pairs. The
same two rivals on the same disk fix its limits. The interval
requires some residual to favor the nearest point. It is neither
an estimate of sensitivity nor a prescription for subtracting a
percentage of galaxy brightness. Omitting 135499 removes the II
contradiction. Only one nearby galaxy remains in that check.

CC needs both simulation access to the matched twin and knowledge of
the smooth and direct terms. No parameters were assigned to the
detector. Check which of the prediction and filter changes makes
the narrow range possible before considering an image-only method.

Reproduce from the project root at 4189731 with the [D-414 inputs](P6_arc_lens_cross.md)
at 25fb6ca and compare stdout with the generated file.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_bound_report.py
```
