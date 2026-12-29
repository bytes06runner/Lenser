# D-468 · Independent review of Refsdal OB2

**PASS for exposure identification, relative pointing and present
visible-arm association links. BLOCKED for independently calibrated
foreground light and geometry.**

[Evidence](../research/P6_D468.md) · [Numerical inventory](../generated/P6_refsdal_ob2.md) · [Rights](../data_cards.md#d-468--eso-refsdal-observing-metadata)

## Checks and corrections

- **Observing physics.** A reviewer reconstructed the nod direction,
  spacing, jitter and common nominal length from the science headers.
  The observing sequence and visible slit angle agree with the paper.
  The discrepancy between the acquisition filters and the written
  description remains unresolved. The published coordinate need not
  describe the true slit centre. Keep relative motion separate from
  absolute registration.
- **Coordinate calculation.** A separate reviewer used Astropy WCS
  on the acquisition header fields. Projecting the slit pixel under
  both indexing conventions reproduced the tabulated offsets to the
  printed precision. The alternate origin does not reconcile the last
  acquisition with the published point. Astropy and the direct tangent
  calculation share the same nominal header. This checks arithmetic
  only. The same reviewer checked ESO's general access and reuse terms.
- **Reproducibility and dependence.** A reviewer independently grouped
  the science and acquisition rows, checked the VIS sibling sets in
  both association modes, and matched the response header's raw parents
  to the standard-star records. The shared non-science IDs and auxiliary
  flags matched. The intermediate flexure exposures are not linked by
  the returned trees. The reviewer identified the software simulation
  flags and requested a cross-check of pointing against relative offsets.
  Both checks are in the archive. The same reviewer reproduced the
  report byte for byte from the committed projection and local cache.
- **Decision.** All reviewers kept the photometry gate closed. The final
  wording distinguishes commanded object positions from actual illumination
  and allows independently justified clean regions within the observations
  if future evidence supports them. No reviewer inspected image or spectral
  samples. No physical validation of the component split occurred.

## Provenance and scope

Start at `4c12641`. The [producer](../../scripts/s3_refsdal_ob2.py)
at `9f59596` reads cached metadata and the [manifest](../../data/manifests/d468_ob2_v1.yaml).
The [immutable result](../../results/p6/s3_refsdal_ob2_v1.json)
at `dc284ba` records the query parameters, response hashes, byte counts,
selected header fields, direct calibration categories, dependency unions,
branch flags and the computed checks. The [reader](../../scripts/s3_refsdal_ob2_report.py)
at `8f29290` verifies the pinned archive, producer, manifest and D-466
links before rendering. No stochastic calculation was used.

- A synchronous schema lookup timed out. We used the earlier cached ESO
  table definition and the successful asynchronous [TAP service](https://archive.eso.org/tap_obs/).
  The locator query checks a small sky box around the published position.
  Only the matched OB is followed. Cross-check its raw rows with a
  separately grouped programme-night query. These queries share the same
  database. Read release dates as fields, never as proof of file access.
- The [HTML headers](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:25:47.438)
  and [association XML](https://archive.eso.org/cms/application_support/calselectorInfo.html)
  supplied the metadata. No data-file links were followed. A preliminary
  VOTable format check is excluded from the replay payload. The standard
  lookup retains only the exact response parents. No standard was
  assigned by time proximity. Full raw replies remain in the ignored
  local metadata cache. The committed projection supports offline
  arithmetic and link checks. It cannot independently verify the archive
  service or recreate discarded header fields.
- No changes to earlier configs, sealed data, model files or previous
  results. Local checks included the isolated baseline suite, [new
  tests](../../tests/test_s3_refsdal_ob2.py), downstream failure fixtures,
  parent replays and repository checks. The focused network test was
  disabled. No GPU or external outreach.

## Offline replay

Use a full checkout with project dependencies. The last command also
requires the original local metadata cache and makes no network request.

```sh
.venv/bin/python -m pytest -q tests/test_s3_refsdal_ob2.py tests/test_s3_refsdal_ancestry.py tests/test_foreground_share.py
.venv/bin/python scripts/s3_refsdal_ob2_report.py | diff -u docs/generated/P6_refsdal_ob2.md -
.venv/bin/python scripts/s3_refsdal_ob2_report.py --cache | diff -u docs/generated/P6_refsdal_ob2.md -
```
