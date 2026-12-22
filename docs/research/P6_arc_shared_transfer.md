# D-404 · Pattern transfer or pixel weighting?

Follow the [research plan](P6_D404_plan.md) on the reused D-403
development scenes. Commit these choices before computing the crosses.
Keep the detector, archived results and sealed holdout unchanged.

- Use NN, CN, NC, CC in that order. The first letter selects the
  transfer in the halo template, the second the covariance. Use the
  same positive residual within each fit. Save raw component projections
  and energies for every fit and trial. Compare to both D-403 endpoints,
  including signed order, profile ties and component closure. The
  measured D-398 z is only a comparator and control anchor.
- Analyze signed r and r minus direct held noise separately. Require
  strict positivity and unique leadership with the inherited comparator.
  Keep each measured positive control peak in each basis as its own
  anchor. At injections use the inherited nearest trial. Report each
  fixed NN rival in a tie and the best moving rival. Include every
  disk in full-grid diagnostics even if it has no positive control.
- Calculate the plan's conditional effects, interaction and signed
  mean contributions. Take RMS over unordered trial pairs of each
  signed contribution after averaging the two switch orders. Aggregate
  by taking mean squared magnitudes across disks within each source
  galaxy and then across galaxies with equal weight before the root.
  Show every leave-one-galaxy-out comparison. Keep controls separate.
- Use observed nearby injections for the primary ranking. A consistent
  grid effect must lead on each such disk. Compare with competitor
  changes under both switches, opposing signs at fixed rivals, nearby
  versus all injections, paired signed changes and the matched controls.
  Treat differing ranks and interactions explicitly. No inference from
  trial counts. No tuning, significance claim or deployment.
- Verify against the [D-403 replay](P6_arc_shared_residual.md) and
  [prior covariance analysis](P6_arc_anchor_covariance.md). Use disjoint
  exterior and held optical support, unchanged grids and matched
  exposures. Check direct and whitened products independently.

## Reading the [comparison](../generated/P6_arc_shared_transfer.md)

Covariance leads the grid comparison on every nearby injection,
including when either represented galaxy is omitted. Weight changes
move more observed winners across the full injection set than pattern
changes. At nearby injections, either factor can change the positive
leader set. At 38709/210, changing the pattern at Native weights
removes the positive peak. Changing weights at either pattern yields
a different positive peak. The nearest point still loses.

The fixed NN rival shows a more favorable signed gap after changing
weights at each nearby injection in both pattern contexts. A smaller
deficit is insufficient. The paired change at 135499/114 is negative
and some control scores increase. Outside the nearby set, 38709/86
has a larger pattern contribution across the observed grid. There
is no positive measured peak there. Counting only positive leaders
would hide that sensitivity.

The [maps](../generated/P6_arc_shared_transfer.csv) include both
signed and profiled scores, trial indices and the unchanged signed z
comparator. No cell qualifies as a detector. A larger weight effect
points to a test of the covariance components. It does not show
that those weights are wrong.

## Reproduction

The producer ran at ed9a6b1. The report pins the [archive](../../results/p6/s3_arc_shared_transfer_v1.json)
at 02ede75. Use the [handoff](../HANDOFF.md) environment and full
Git history. The report needs only committed data. The last command
requires the original development inputs and writes no results.

```sh
.venv/bin/python scripts/s3_arc_shared_transfer_report.py
.venv/bin/python scripts/s3_arc_shared_transfer_report.py --maps
.venv/bin/python scripts/s3_arc_shared_transfer_check.py
```

Run the [producer](../../scripts/s3_arc_shared_transfer.py) only in a
separate clean checkout of its original commit, with the development
inputs present and the destination absent.
