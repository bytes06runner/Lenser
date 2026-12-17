# Calibration tail and paired shortlist checks

Post hoc audit by `scripts/s3_positive_audit.py`. The rows include the highest calibration scores through the cutoff, then every evaluation flag. The negative has no added halo. Strength is a multiplier of deflection, not a mass estimate. A flag requires a score strictly above the cutoff.

| Group | Galaxy ID | Score | Strength | At ceiling | Lens bound | Incomplete | Offset (arcsec) |
|---|---:|---:|---:|---|---|---|---:|
| Calibration | 179457 | 27.0692 | 4.0000 | True | False | False | — |
| Calibration | 175380 | 25.5547 | 4.0000 | True | False | False | — |
| Calibration | 6821 | 23.9279 | 4.0000 | True | True | False | — |
| COSMOS injected | 167132 | 24.1879 | 4.0000 | True | True | True | 2.188 |
| Smooth copy negative | 167132 | 27.6520 | 4.0000 | True | True | False | — |
| Smooth copy injected | 167132 | 27.1623 | 4.0000 | True | True | False | 2.169 |

## Are nearby proposals more common after injection?

Exact two-sided tests on the discordant galaxy pairs at every inspected shortlist length except the full grid. Holm adjustment covers the rows below. This does not cover earlier experimentation or method selection.

| View | Length | Gained | Lost | Raw p | Holm p |
|---|---:|---:|---:|---:|---:|
| COSMOS | 1 | 4 | 0 | 0.12500 | 0.25000 |
| COSMOS | 3 | 7 | 0 | 0.01562 | 0.07812 |
| COSMOS | 6 | 8 | 0 | 0.00781 | 0.05469 |
| COSMOS | 12 | 8 | 0 | 0.00781 | 0.05469 |
| Smooth copy | 1 | 4 | 0 | 0.12500 | 0.25000 |
| Smooth copy | 3 | 5 | 0 | 0.06250 | 0.18750 |
| Smooth copy | 6 | 6 | 0 | 0.03125 | 0.12500 |
| Smooth copy | 12 | 9 | 0 | 0.00391 | 0.03125 |

[Original comparison](P6_positive.md) · [Where positions were lost](P6_positive_positions.md)
