# D-386 · Common-image weighting review

[Protocol](../research/P6_arc_anchor_covariance.md) ·
[Report](../generated/P6_arc_anchor_covariance.md) ·
[Archive](../../results/p6/s3_arc_anchor_covariance_v1.json)

## Scope and verification

The development replay checked exposure, mean, mask and trial
identities against D-385. It reconstructed the fitted covariance
from its components and checked positive definiteness of the sums.
Direct solves and triangular whitening agreed. The inverse-difference
identity checked each single-component score change. The report
records the largest discrepancy and conditioning.

An independent code review checked the decomposition, signed
terms, switch orders and recovery of the parent allocation. Review
identified a gap in regional test coverage. Regression tests now
exercise moving maxima, missing regions and the control maximum.

A separate calculation without project imports recovered the D-385
maps and winners from the archive, checked nested contrast closure,
and recomputed pairwise leads, regional shifts and control maxima.
It also checked the fixed winner pairs against full-grid selection
after exchanging S alone. The archive stores scores and diagnostics.
The independent calculation could not repeat the raw matrix solves
from those fields alone.

## Interpretation

The nearby nested lead for S holds for injections and controls.
Retain the lens-led fixed A context at 38709/210 and the distinct
control maximum result at 135499/114. Conditional source uncertainty
depends on the fitted lens. The decomposition cannot uniquely blame
a physical component. Repeated views share galaxies and the hybrid
scores need not correspond to any joint fit. No detector promotion,
new validation sample or holdout use.

## Reproduce from the archive

```sh
.venv/bin/python scripts/s3_arc_anchor_covariance_report.py
.venv/bin/python -m pytest -q tests/test_arc_anchor_covariance.py
```
