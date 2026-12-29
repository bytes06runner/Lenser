# D-471 · Numerical prerequisite

**BLOCKED** · 7.17 s · accelerate · NumPy 2.1.3 · SciPy 1.16.3.

[Registration](../../configs/p6_s3_d471_numerics_v1.yaml) · [Record](../../results/p6/s3_d471_numerics_v1.json) · [Method](../research/P6_D471_numerics.md)

The old log contained 87 warnings at 15 locations. The fixed panel compared 182 products with 7,503,730 scalar results. Projection ranks covered 0 through 28. Maximum absolute score discrepancy 1.6931e-15. Leaders matched on fixed inputs — True.

Warnings below use a fresh catch for each product. Their frequency cannot be compared directly with the earlier log.

| Original location | Products | Products warning | Maximum absolute difference |
|---|---:|---:|---:|
| arc_null.py:29 | 7 | 7 | 7.4506e-09 |
| arc_null.py:30 | 7 | 7 | 1.2224e-09 |
| arc_null.py:32 | 7 | 7 | 0.00036621 |
| halo_scan.py:19 | 58 | 55 | 0 |
| halo_scan.py:20 | 58 | 49 | 0 |
| halo_scan.py:24 | 29 | 29 | 0 |
| inference_gate.py:48 | 2 | 2 | 2.2737e-13 |
| inference_gate.py:49 | 2 | 2 | 2.2737e-13 |
| joint_light.py:32 | 2 | 2 | 2.2737e-13 |
| positive_refit.py:106 | 2 | 2 | 2.9802e-08 |
| positive_refit.py:109 | 1 | 1 | 0 |
| positive_refit.py:110 | 4 | 4 | 1.8626e-09 |
| positive_refit.py:111 | 1 | 1 | 0 |
| positive_refit.py:93 | 1 | 1 | 1.1369e-13 |
| positive_refit.py:94 | 1 | 1 | 9.0949e-13 |

## Fit status and fault controls

SciPy returned success and exhaustion statuses [1, 0] for least squares and [0, 1] for L-BFGS-B. The probe stops before any science score.

| Case | Reached operator construction | Expected | Passed |
|---|---|---|---|
| continued_limit | False | False | True |
| detector_first_limit | True | False | False |
| detector_last_limit | True | False | False |
| flexible_limit | False | False | True |
| initial_limit | False | False | True |
| nonzero_null | False | False | True |
| rigid_limit | False | False | True |
| slope_limit | False | False | True |
| source_first_limit | False | False | True |
| source_last_limit | False | False | True |
| valid | True | True | True |
| valid_no_components | True | True | True |

Injected optimizer return values are deliberate negative controls. They describe no historical fit.

| Injected fault | Reached operators | Projected norm finite | Passed |
|---|---|---|---|
| fun_nan | False | N/A | True |
| fun_neginf | False | N/A | True |
| fun_posinf | False | N/A | True |
| jac_nan | True | False | False |
| jac_neginf | True | True | False |
| jac_posinf | True | True | False |
| x_nan | False | N/A | True |
| x_neginf | False | N/A | True |
| x_posinf | False | N/A | True |
