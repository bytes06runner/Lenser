# D-388 · Separating the lens mapping from the brightness unit

The [D-387 condition](P6_arc_source_design.md) was met. The
[earlier control analysis](P6_arc_fit_noise.md) rescaled source
operators. Here we retain the native peak variation and evaluate
score differences across both injected and no-halo searches.

For the unit-peak map U, the fractional design is pU. Substitution
in the source covariance cancels the leading factors of p when
the prior is replaced by P/p² in counts. Fixing p while exchanging
the fitted rays therefore isolates the mapping inside S. This
includes translations relative to the finite pixel grid and their
interpolation effects. It does not isolate an error in a physical
lens parameter. The joint predictor, held variance and incremental
lens covariance can have their own dependence on the same lens.

## Reading the [results](../generated/P6_arc_source_scale.md)

The mapping led over the peak in nearby injections and controls,
including both switch orders. The peak alone did not change the
nearby injected winners from either fit. Geometry alone changed
the winner starting at A in each case, yet selected B’s winner
only at 135499/114. The average signed effect favors B’s trial
over A’s while reducing the advantage of candidates within the
tolerance. Neither fit defines the correct answer.

Next check which of these directions survives fixing each context
separately. Keep observed scales and precisions within the archived
range and distinguish inner from outer interactions.
