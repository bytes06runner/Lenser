# D-394 · Independent check of fitted strengths

A separate calculation using the raw D-387 terms without project
imports matched the nearby unit and profiled wins, ties, feasible
margins, control changes and each signed range in the
[table](../generated/P6_arc_source_alignment.md). The reviewer
checked trial hashes, exposure pairing, primal and dual objectives,
the null and unit bounds, and invariance to positive rescaling.
The observed ties at 135499/113 are all-zero fitted maps.

The common rival is stronger after profiling. Its larger penalty
allows a pairwise reversal at sufficiently large shared strength.
These statements involve different optimizations. Gains at
38709/210 come from repeated conditional maps on one mean image.
No detection probabilities follow from the control peak comparison.

Replay from the repository root with the thread limits in the handoff.

```sh
.venv/bin/python scripts/s3_arc_source_alignment.py
```
