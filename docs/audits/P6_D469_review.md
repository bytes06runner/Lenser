# D-469 · Acquisition reference audit

**PASS for the bounded feasibility calculation. BLOCKED for absolute
registration.** [Decision](../research/P6_D469.md) ·
[Protocol](../research/P6_D469_protocol.md) ·
[Computed table](../generated/P6_refsdal_registration.md) ·
[Credit and licence](../data_cards.md#d-469--gaia-reference-geometry)

## Checks independent of the producer

- **Instrument.** The reviewer read the ESO filter, reference,
  corrected slit pixel, guide and acquisition sequence metadata. The
  reference-before-offset interpretation fits the documented convention.
  The guide direction is distinct. No filter substitution, measured
  displacement or recovery of missed light follows. The reference pixel
  can drift. Pinhole alignment alone cannot calibrate this transfer.
- **Geometry.** A separate calculation using Astropy WCS and the
  original header cards reproduced the projected membership and
  enclosure decisions in the nominal and padded footprints. The common
  candidates remain on the same detector side even if the pixel origin
  changes by a pixel. The extra padded candidate alone cannot support
  disjoint groups. This reviewer also checked the conditional throughput
  budget. There is no independently approved numerical allowance.
- **Reference provenance.** Another reviewer checked the D-468 hashes,
  Gaia request geometry, separate totals, unique IDs, positions, flags,
  missing entries and motion precision. The mirrored motion values
  agree when rounded to single precision. The review identified a
  risk of reusing an acquisition reference. The added proximity check
  uses propagated sky directions recovered from the printed-precision
  detector projection and the nominal FK5 telescope coordinates.
  An independent calculation confirmed the separation. We rounded it
  to avoid implying greater accuracy than the recorded pointing.
  It is descriptive only. Removing that candidate cannot rescue coverage.
- **Reproducibility.** Rechecking the producer, plan digests and archive
  found no change to the decision. Additional tests cover receipt
  corruption, shifted query, inconsistent totals, an altered mirrored
  direction with a matching payload hash and an independent rotated
  TAN projection. No tests require a live catalogue or image. Agreement
  checks transcription and arithmetic, not independent astrometric truth.

## Scope and failure handling

The protocol and manifest were committed at `41d46d1` before the query.
The bounding calculation uses the triangle inequality and the largest
TAN corner radius of each expanded rectangle. It bounds the projected
footprint, not true stellar positions. The membership margin is computed
before tabulation. The inherited tangent routine rounds angular offsets
before CD inversion. No near-edge decision depends on that rounding.

Synchronous archive failures, timeouts, a mirror error payload and
a query for a missing mirror column were excluded. ESA asynchronous
TAP gave the count and projection. The GAVO lite table omits the
reference epoch. Its copy checks common fields only. All astrometric
calculations use the ESA values. The [record](../../results/p6/s3_refsdal_registration_v1.json)
keeps the successful CSV payloads, request specifications, local UTC
receipt times and digests. The hashes bind this local record, without
an archive signature. Payload size excludes HTTP overhead, failed
requests and documentation. No acquisition or science samples were
transferred. The DR3 and EDR3 solutions cannot be counted separately.

## Replay

Use a full-history checkout and the simulation environment. Producer
`9380839` refuses an existing archive. Result `f42b3e6`, reader
`fcff370`, additional tests `3015717` and final reader `7b57b1b`.
The reader rechecks the
D-468 parent and the producer, then recalculates from saved records.
The cache option additionally checks the local ESO headers and Gaia
responses under the private logs directories.

```sh
.venv/bin/python scripts/s3_refsdal_registration_report.py | diff -u docs/generated/P6_refsdal_registration.md -
.venv/bin/python -m pytest -q tests/test_s3_refsdal_registration.py tests/test_s3_refsdal_ob2.py
.venv/bin/python scripts/s3_refsdal_registration_report.py --cache | diff -u docs/generated/P6_refsdal_registration.md -
```

The offline and local-cache replays agreed. Focused tests, README,
language and bibliography checks passed. The online bibliography
checker resolved the linked Gaia mission, release, astrometry and
Refsdal paper identifiers and titles separately. There is no new
entry in the paper bibliography or change to the paper results.
