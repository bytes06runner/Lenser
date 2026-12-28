# D-457 · Can more smooth controls protect genuine hits?

[Assumptions](../research/P6_comparison_power.md) · [Audit](../audits/P6_comparison_power_review.md) · [Generator](../../scripts/s3_field_comparison_power.py)

Illustrative joint pass probability at least 95% for the core only, conditional on the specified population effects and assumptions. Geometry groups 267, paired evaluation groups 1010, smooth alarm cap 10%. No measured gains.

Sufficient geometry win probability 69.7871%. Sufficient Native paired nearest gain 25.0642 percentage points. Each rival needs an ideal gain of 20.0642 points plus the adverse calibration penalty and any increase in the empirical cutoff.

Smooth groups | Strict rank | Loose rank | Candidate cost coefficient (pp) | Rival cost coefficient (pp) | Local unit slopes (pp) | Same extra groups to evaluation (pp)
---:|---:|---:|---:|---:|---:|---:
70 | 1 | 20 | 9.9885 | 31.7805 | 61.8331 | 61.8331
140 | 4 | 28 | 9.4449 | 18.5575 | 48.0666 | 61.5015
280 | 13 | 47 | 7.8607 | 12.4413 | 40.3662 | 60.9261

Multiply each cost coefficient by its own justified upper slope. The last two columns illustrate sufficient ideal gains for local unit slopes at the positivity cutoff only. No slope has been validated. Values are rounded for display. The counts exclude training, model selection and the remaining gates. No design was adopted.
