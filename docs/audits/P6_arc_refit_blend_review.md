# D-408 · Independent checks

- Code review verified the signed averages, swap orbits, positivity
  constraint, free margin variable, dual sign, normalization,
  scaling and nested families. The direct term depends only on
  the filter. A follow-up assertion requires identical direct bounds
  when the swapped predictions are allowed. Binding rivals are listed
  separately because an active constraint can have zero dual weight.
- A separate arithmetic review used archived development inputs and
  no project imports. Fixed comparisons, aggregate rows and all
  certificate verdicts agreed. Fraction arithmetic independently
  checked the simplex witnesses. After adding the binding column,
  the existing table values were compared with their earlier output.
- The [limits](../generated/P6_arc_refit_blend.md) concern a common
  vector of weights over an entire disk of signed maps. Choosing
  weights per position or averaging after clipping changes the problem.
  The nearest position comes from simulation truth. Never select
  weights for a real search from this calculation.
- Independent recalculation confirmed all binding sets. The final
  replay also checks single-map and single-rival bounds and enumerates
  the lower envelope for two-map cases. The report stayed byte-identical.
