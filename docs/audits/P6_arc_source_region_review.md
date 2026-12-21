# D-401 · Feasible region review

A standalone numerical review using the D-398 archive recovered
the [region table](../generated/P6_arc_source_region.md), including
the paired coordinate limits, area, square radius and center,
the lack of a common equal-fraction solution, and infeasibility
against all controls. Both implementations checked constraint
order and direct profiling at an interior witness.

The reviewer also identified a short explanation. For cubic fits,
beating the rival at 135499/114 needs more retained smooth error
than is allowed for 135499/113 to beat the no-halo peak at 40818/162.
The code independently searched every pair of inequalities and
recovered that pair. For native fits the competing constraints
come from the same image. The separation holds at both endpoints
and therefore over the full interval of retained noise.

This bound depends on the common score scale, fixed operators,
available competitors and shared fractions. It cannot determine
a population false alarm rate. The extra requirement on reflected
noise adds no independent evidence once the all-control case fails.

```sh
.venv/bin/python scripts/s3_arc_source_region.py
```
