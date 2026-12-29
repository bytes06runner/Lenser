# D-470 · Independent review of the Refsdal calibration record

**GO for the recorded ancestry. BLOCKED for sky registration.**
Close the branch. This was an internal, independent computational and
document review. There was no external expert adjudication.

[Decision and primary documentation](../research/P6_D470.md) ·
[Generated ledger](../generated/P6_refsdal_calibration.md) ·
[Archive](../../results/p6/s3_refsdal_calibration_v1.json)

## Independent checks

- **Instrument physics.** The reviewer compared the period manual,
  the Kelly observing description, programme acquisition headers,
  night log, mirror settings, QC record and optical model. The
  independent calculation reproduced the position-angle convention
  and each signed endpoint projection. R, r′ and z′ are separate
  options. The recorded setting is well supported. Which frame
  supplied the published seeing remains unresolved. The reported
  internal shifts differ even though the voltage fields agree.
  No signed sky residual follows from either.
- **Provenance.** The reviewer traced the raw pairs to the public
  product generations, matching flexure categories, original filenames
  and recorded checksums. The XML associations and historical master
  cards confirm the common lamp and the separate roles of the attached
  lamps. The nightly flux response matches the standard-star header
  and its original exposures. Duplicate logs, alternate reductions
  and spatial companions cannot be counted as independent observations.
  The actual data checksums of science arrays were never computed.
- **Uncertainty.** An independent reviewer checked the signed projection,
  common translation ambiguity and cross-covariance signs. The archive
  supplies neither joint signed bounds nor a defensible allowable
  range for extended-source throughput. The alternative question can
  test a separation at degraded resolution only. No parent field,
  light assignment, sample size or detector score is certified.

## Failure handling

The initial joins matched the records. Changes to working copies exposed
missing checks for dropped programme visits, flat fields, attachments,
calibration categories, response parents, extraction parameters and QC
scope. The producer now retains the complete TAP answers, traces
the historical recipe fields and distinguishes an explicit empty
response from an invalid QC reply. Early failed service requests have
no evidentiary weight. Only the selected successful replies and
documentation receipts are represented. The archive does not attest
to the completeness of private telemetry or earlier processing.

A second challenge removed or replaced individual flat fields while
adjusting counts. Membership in the broader raw association pool
was insufficient. The reader now compares against the exact historical
parent list in the immutable archive. The reviewer independently
rejected every single omission and alternative-pool substitution.
This check protects the saved record. Its external basis is the
[original master header](https://archive.eso.org/hdr?DpId=M.XSHOOTER.2015-06-17T11:42:24.470).
The archived measurements did not change.

## Offline replay

Use full Git history and the simulation environment. Producer
`4f149ef` refuses an existing archive. Archive `5beeea5`, reader
`8edd6c2` and lineage checks `c05a653`. The ordinary replay uses
committed metadata. The cache option additionally compares source
payloads, including reused D-468 headers, against local receipts.
It needs the original private cache. No network access is required.

```sh
.venv/bin/python scripts/s3_refsdal_calibration_report.py | diff -u docs/generated/P6_refsdal_calibration.md -
.venv/bin/python -m pytest -q tests/test_s3_refsdal_calibration.py tests/test_s3_refsdal_registration.py tests/test_s3_refsdal_ob2.py
.venv/bin/python scripts/s3_refsdal_calibration_report.py --cache | diff -u docs/generated/P6_refsdal_calibration.md -
```

Both replay modes reproduced D-468 through D-470. Focused regression,
repository hygiene, README generation, paper language and offline
bibliography checks passed. No change to the bibliography, frozen
weights, tags, training inputs or earlier results. The v3 holdout
stayed sealed.

## Portability follow-up

[Linux CI on the original checkpoint](https://github.com/bytes06runner/Lenser/actions/runs/52478511999)
failed the exact measurement replay during fixture setup. The same
archive reproduced exactly on macOS. A separate high-precision series
calculation isolated a rounding difference in the sine at the last nod
endpoint. The failure log did not print the Linux operand. We tested
this explanation by changing only the numerical comparison and adding
regression tests.

Reader `ab0c191` permits the immediately adjacent finite floating-point
value for a recomputed sine only. It still requires the byte-pinned
archive, exact angles, identical parent lists and exact other fields.
Tests check both directions of rounding, reject larger differences,
nonfinite values and changed angles, and recompute the projections
from the same radian arguments using decimal arithmetic. The rendered
table, provenance, scientific thresholds and branch decision are unchanged.

A separate numerical reviewer independently confirmed the last endpoint
rounding, unchanged displayed precision, rejection of truncated arrays
and the exact archive pin.
