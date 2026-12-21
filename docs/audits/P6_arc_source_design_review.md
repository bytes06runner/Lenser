# D-387 · Verification of the source uncertainty calculation

[Results](../generated/P6_arc_source_design.md) · [Plan](../research/P6_arc_source_design.md)

An independent design review identified the exterior peak as part
of the source matrix. The complete design therefore includes its
normalization. The covariance uses linear hats even though the
trial templates use cubic interpolation. The replay rebuilt the
hat design from rays and blur, checked fitted counts, compared
prior matrices and fixed grids, and used the original templates.

The replay checked the source covariance in fractional units against
a count-unit solve assembled from propagated measurement and prior
terms. Whitening agreed with direct solves. An additional replay
recovered every D-386 full covariance block digest and verified the
exterior peaks and variance hashes. No matrix was clipped.

A code review led to checks on ties, switch orders, scalar extrema
and closure per context. The initial report failed when checking
a scalar maximum as a vector. The corrected report uses a length-one
array and a regression test. The measurements were unchanged.

A separate calculation using only numerical libraries and the
archived files reproduced the original rankings, all-pair leads,
signed changes and extrema. Control signal terms vanished. This
independent analysis checked scores. The raw matrices require the
separate development replay. No fresh-galaxy claim follows.

```sh
.venv/bin/python scripts/s3_arc_source_design_report.py
.venv/bin/python -m pytest -q tests/test_arc_source_design.py
# Optional local matrix audit with the original development inputs
.venv/bin/python scripts/s3_arc_source_design_check.py
```
