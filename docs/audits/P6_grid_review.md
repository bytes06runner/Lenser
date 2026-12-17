# Source-grid development review

The independent checks support the implementation. Both searches missed
the lower-mass recovery criterion. All results describe simulated lenses
with observed background galaxy shapes. No sealed test images were used.

## Checks

- [First comparison](../generated/P6_grid.md). Independent replay confirmed
  the calibration counts, image pairing, position and detection counts,
  conditional intervals and galaxy separation. The source and detector grids
  have different effective flexibility even with equal coefficient counts.
- [Follow-up](../generated/P6_grid_update.md). Independent recomputation
  reproduced all paired intervals and counts. The new galaxies are disjoint
  from the calibration and first comparison IDs. No repeated lens, source or
  image hashes were found against these earlier runs. The injection parameters
  match between the galaxy and its smooth twin. Earlier cutoffs were unchanged.
- [Numerics](../../tests/test_s3_grid.py). Explicit least squares with
  penalty rows reproduces the profiled score. The projected optical operator
  agrees with direct integration. With source position equal to sky position
  minus deflection, the response has a negative gradient sign. Independent
  finite differences through the padded grid and optics agree away from
  cell boundaries.
- [Replay](../../scripts/s3_grid_report.py) checks the parent hashes, compares
  calibration cutoffs and recomputes the summaries from the public records.
  The figure shows marginal intervals. Use the paired tables for contrasts.

## Limits

The equal alarm budget applies to pooled calibration views. It does not
guarantee equal alarm rates in either view or on a new population.
Resampling holds the cutoffs fixed. An interval that collapses when both
methods miss every injection cannot rule out differences on new groups.

The updated response passed the observed false-alarm guard. It did not
improve lower-mass recovery or establish a larger-mass advantage over
the source grid. The local gradient update holds the initial nuisance
derivatives fixed. A full nonlinear refit remains an open test.
