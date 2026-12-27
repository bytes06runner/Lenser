# D-449 · Can the independent reference be validated?

**Blocked pending new evidence.** The [D-448 calculation](P6_field_centroid.md)
propagates supplied limits. The missing input is an independently
validated reference for extended neighbours in each field. No data
acquisition, fitting, source assignment or detector work is authorized by
this document. Do not repeat the coverage counts.

## First decision before any acquisition

Look for a specific public calibration or reproducible instrument response
description that can test whether Webb measurements even constrain the
Hubble detection light. Document both fields separately. Check passbands,
spatial resolution and gaps with allowed line and continuum spectra. A
null direction that changes the centre enough to matter defeats a single
colour conversion. A bounded feasible set may still work. Require
evidence for the permitted spectral and spatial family and independent
uncertainty in the transfer. Reject unsupported cases. If a verified
equivalent direct reference emerges, apply the same end-to-end requirements.
Keep the [D-446 evidence checklist](P6_D446_plan.md) in force.

## What a future validation would have to demonstrate

- Freeze the target centroid, correspondence labels, exclusions, frame
  solution, uncertainty budgets and validation margins before reading
  outcomes. Reserve distinct alignment, development and validation groups.
  Keep connected exposures, overlapping pointings, boundary neighbours,
  shared calibrations and repeat objects together. Document any residual
  dependence. Verify coverage and release ancestry for each pair.
- **Known input check.** Inspired by [DES Balrog](https://arxiv.org/html/2012.12825),
  insert extended pairs upstream of the operations under test. Independently
  define the noiseless Hubble light and reference components. Exercise
  unequal colours, clumps, close blends, brightness, size, background,
  masks and field edges. Use a separately constrained placement transform
  so its errors cannot cancel in recovery. Compare with the original
  uninjected background. Replay detection, deblending and frozen selection
  on the recovered images. Injection tests alone validate only the
  assumed scene and instrument family.
- **Real transfer check.** On reserved real extended neighbours require a
  separately calibrated reference or external bound for the target, with
  no Hubble answer used to choose a Webb hypothesis. Check directional
  bias, outward displacement and simultaneous coverage by field and
  predeclared stratum. Evaluate false matches, missed neighbours,
  merges, splits, swaps and quarantine separately. Include faint rejected
  rows and true neighbours that fell outside the measured search. Use a
  truth roster independent of the matches. Retain all outcomes in the
  denominator and require useful coverage as well as safety.
- **Risk accounting.** For correctly corresponding components under the same
  selection and population, let E be the catalogue error,
  R the reference error and D their difference. Then
  $P(\|E\|>b+r)\le P(\|D\|>b)+P(\|R\|>r)$ by the triangle
  inequality without assuming independence. Apply the same inequality
  to maxima of the respective norms across the same block. Marginal
  coverage of a single pair cannot certify a block. Account separately for correspondence and transfer
  failures. Reference uncertainty does not vanish when the two agree.
  Bound the chance of *any* unsafe exclusion across the complete
  neighbourhood graph. One possible validation unit is the maximum
  outward error over an entire independent search block, treating an
  unsafe alias split as a failure. Combine upper risks conservatively
  over deployment blocks and fields, with simultaneous confidence
  limits. Separate deployment risk from confidence in its estimate.
  Require representative independent blocks or a validated treatment
  of dependence. Repeated placements on one shared mosaic do not
  supply independent frame trials. If effective replication, transfer, or
  calibration coverage is insufficient, retain the stop.

Only independent evidence in both fields could reopen [source identity](P6_D437_plan.md).
No change to its original screen or [independent group target](../generated/P6_field.md).
Keep the holdout sealed.
