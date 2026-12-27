# D-446 · Evidence needed before calibration can resume

**Blocked on independent calibration evidence.** Do not rerun
the coverage counts or infer a radius from them. Do not begin
a fit, loosen the study design, acquire images or open the
holdout. The [mathematical check](../generated/P6_field_identifiability.md)
and [external coverage](../generated/P6_field_transfer.md) explain
why extra frames alone cannot resolve this.

## First useful evidence

Look for a documented, independent astrometric reference or
calibrated uncertainty product for the same extended-source
measurement in each field. Record the release, filters, detection
definition, shared inputs, coordinate frame, per-source covariance
or justified upper bounds, coverage, rights and validation
population. Determine whether any reference reuses the original
exposures or the same alignment solution. A different catalogue
name is insufficient. Verify applicability before proposing a
bounded transfer. Current work authorizes no additional downloads.

## Required checks before an empirical study

- Specify what point on the galaxy is measured. Keep filter,
  PSF, extraction, masking and deblending definitions consistent.
  Measure relative displacement separately from absolute frame bias.
- Reserve separate alignment and validation objects. A star can
  constrain a frame solution. Extended galaxies with independently
  measured centres are needed to validate morphology and blending
  errors. Include brightness, size, structure, crowding and edge
  strata and keep shared pointings together.
- Specify which covariance terms are externally constrained and
  why. Include cross-coordinate and cross-visit covariance, shared
  registration and uncertainty in calibration. Recheck rank under
  plausible violations. Validate the full combined-image estimator
  and selection on the same combined image. Report bias, coverage
  of predicted error regions, false associations and missed matches
  on reserved controls. Freeze criteria before inspecting outcomes.
- Verify transfer separately in both fields. If unavailable,
  quarantine unsupported cases and retain the stop. Never
  substitute infrared repeatability for F814W morphology.
- Only after independent validation reconsider the
  [identity procedure](P6_D437_plan.md), stamp overlap, content
  duplication and the original [group target](../generated/P6_field.md).
  No proposed galaxy is admitted by this design document.
