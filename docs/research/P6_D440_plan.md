# D-440 · Can separate visits establish repeatable positions?

**Start with exposure provenance.** [D-439](../generated/P6_field_positions.md)
found no usable repeat measurements in the original tables.
The [Hubble Source Catalog release](https://archive.stsci.edu/blog/2026/10-Oct/hubble-source-catalog-releases-v4-0.html)
combines visit-based lists. That makes it worth checking.
It does not establish usable coverage of the AEGIS and UDS
candidates. No new catalogue rows, masks or images have been
retrieved for this proposal.

## Feasibility before transfer

- From public documentation identify a path from each individual
  detection to visit, instrument, filter, exposure identifiers,
  sky footprint, quality flags and coordinate frame. Establish
  the corresponding input lists for the [original mosaics](https://archive.stsci.edu/hlsp/3dhst).
  Distinct catalogue releases, object IDs or combined mean positions
  cannot establish disjoint inputs. Stop if lineage is untraceable.
- Keep the original field limits and frozen candidate roster.
  If feasible, specify the smallest metadata query, byte ceiling
  and exact columns for approval. Prior approval covers only the
  original detection tables and conditional masks. Do not fetch
  additional products under that approval.
- After approval require disjoint exposure IDs from the detection
  mosaic and between repeat sets. Exclude uncertain overlap. Preserve
  the distinction between independent pixel noise and shared reference
  frame errors. Prefer like filters and comparable resolution to
  avoid mistaking colour gradients or changing blends for motion.
  Report insufficient coverage before considering any new method.

## If the provenance check passes

Use separate alignment and validation objects. Check local shifts
and the scatter of registered differences by field, position,
brightness, extent and crowding. The covariance of a difference
is the sum of both covariances less the cross-covariance and its
transpose. Include uncertainty in the fitted transformation and
shared reference frame without counting it twice. A single
difference cannot determine both individual uncertainties.
Require justified bounds or independently calibrated uncertainties
for extended objects. Never apply a survey-wide precision value
as a galaxy-specific error. Validate missed matches and spurious
associations on reserved objects, including crowded controls.

Only validated position evidence permits reconsidering the
[footprint and blend checks](P6_D439_plan.md). Check remaining
authorization and bytes first. Preserve the [identity rule](P6_D437_plan.md)
and [group requirement](../generated/P6_field.md). Report unresolved
objects and the maximum possible eligible count. Stop if insufficient.
No detector scores, tuning, reassignment of retired galaxies or
holdout access. Record a handoff even for a negative result.
