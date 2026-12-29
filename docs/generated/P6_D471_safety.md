# D-471 · Numerical safety guard

**PASS** for the fixed controls only. 9.47 s on accelerate at `1d484cb`.

[Registration](../../configs/p6_s3_d471_safety_v1.yaml) · [Method](../research/P6_D471_safety.md) · [Record](../../results/p6/s3_d471_safety_v1.json) · [Earlier failure](P6_D471_numerics.md)

Rejected as required before operator construction · 199/199. Previously missed controls · 5/5.

| Earlier control | Intercepted at | Operator calls | Passed |
|---|---|---:|---|
| detector_first_limit | optimizer status | 0 | True |
| detector_last_limit | optimizer status | 0 | True |
| jac_nan | raw.jac | 0 | True |
| jac_posinf | raw.jac | 0 | True |
| jac_neginf | raw.jac | 0 | True |

| Valid branch | Attempts | Operator calls | All fingerprints identical |
|---|---:|---:|---|
| all_attempted | 13 | 1 | True |
| empty | 5 | 1 | True |
| immediate_discard | 7 | 1 | True |
| retained_then_discard | 11 | 1 | True |
| worse_discard | 9 | 1 | True |

| Convex control | Status | Identical diagnostics |
|---|---:|---|
| least_squares | 1 | True |
| minimize | 0 | True |

Matrix warning events · 12240. Other warnings · 0. The count spans repeated fixed control paths with per-call capture.

Failures · none.

The branch checks use controlled optimizer returns. The convex checks use real optimizer calls. No galaxy fits, localization rates or device timings were measured.
