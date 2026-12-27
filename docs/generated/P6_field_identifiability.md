# D-445 · What can repeated positions tell us?

[Derivation](../research/P6_field_identifiability.md) · [Review](../audits/P6_field_identifiability_review.md) · [Exact operators](../../results/p6/s3_field_identifiability_v1.json)

Design mathematics only. Order from left to right · early, late, later A, later B. Internal allows only early–late covariance. Within pairs also allows covariance between the later visits. Nullity counts unresolved parameter directions.

Measurements | Error model | Unknowns | Rank | Nullity | Individual variances identifiable
---:|---|---:|---:|---:|---
2 | internal | 3 | 1 | 2 | none
2 | uncorrelated | 2 | 1 | 1 | none
2 | unrestricted | 3 | 1 | 2 | none
3 | internal | 4 | 3 | 1 | none
3 | uncorrelated | 3 | 3 | 0 | early, late, later A
3 | unrestricted | 6 | 3 | 3 | none
4 | internal | 5 | 5 | 0 | early, late, later A, later B
4 | uncorrelated | 4 | 4 | 0 | early, late, later A, later B
4 | unrestricted | 10 | 6 | 4 | none
4 | within pairs | 6 | 5 | 1 | none

For the within-pairs case, increase both internal variances and their covariance by a small common amount. Decrease both later variances and their covariance by that same amount. Every difference variance stays fixed. No observed position or halo scores entered this analysis.
