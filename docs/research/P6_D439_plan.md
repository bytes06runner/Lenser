# D-439 · Resolve split detections before assigning physical sources

**Blocked at the source identity gate.** Do not rerun the earlier
field or magnitude screens, relax the sample requirement or use
the retired galaxies. [D-438](../generated/P6_field_ambiguity.md)
found a practical reason to target deblending. No access to
holdout data. No new image products were approved in the latest
catalogue-only instruction.

## Smallest useful next step

Obtain independent evidence for the existing rows, with the same
release identifiers. Prefer an existing table with centroid
covariance, segmentation membership and per-object footprint
bounds traceable to the original sky frame. The present photometric
tables contain none of those complete records. If that information
requires new products beyond the approved tables, confirm scope
and sizes before transfer. Do not retrieve a whole image survey.

- For a bounded check use the [MAST release](https://archive.stsci.edu/hlsp/3dhst)
  detection segmentation and coverage masks with their coordinate
  transforms. Require matching release and label conventions.
  Masks locate touching components and coverage gaps. They cannot
  by themselves establish whether components are one galaxy.
- Require a validated source-position uncertainty estimate from
  repeated positions or error ellipses for the relevant centroids.
  Account for differential registration, common offsets, dependence
  and coordinate units. Validate a match radius on independent
  alignment objects before applying the [identity convention](P6_D437_plan.md).
  If independence assumptions fail, use a justified bound with
  covariance or stop. Never choose a radius from the survivor count.
- Keep analysis blind to detector outcomes. Use all neighbors,
  including those outside the cap. Quarantine uncertain fragments,
  overlapping cutouts, edge failures and ambiguous associations.
  Carry connected physical groups through prior-use checks, twin
  matching, content comparisons and future assignment. Validate
  the same procedure on unflagged objects. Record reasons and a
  candidate-to-group ledger privately. Do not report group counts
  as independent before the optical shape, stamp, blur and noise
  requirements have also passed.
- Stop and report the shortfall if the group requirement cannot
  be met. If it can, lock disjoint groups and a geometry-only
  comparison under the [D-435 design](P6_field.md) before training.
  No change to the detector is authorized by these metadata checks.
