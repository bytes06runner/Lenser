# D-441 · Which individual exposures can provide new photons?

## Design and scope

The [D-440 rule](P6_field_visits.md) allows a conservative superset
of original inputs. [Skelton et al., Table 2 and section 2.1](https://doi.org/10.1088/0067-0049/214/2/24)
list the parent programmes for the [3D-HST detection bands](https://archive.stsci.edu/hlsp/3dhst).
Exclude the union of the reported AEGIS and UDS programmes in
both fields, including the UDS supernova observations. Every raw
exposure belongs to one programme. An exposure outside that union
cannot be one of those inputs, conditional on the published list.
Require acquisition after the publication year as an additional
conservative screen. This can discard useful earlier observations.
Passing either test alone is insufficient.

Check WFC3/IR in the original detection bands for a like-band
comparison. Use only public observation metadata from the
[CADC HST archive](https://www4.cadc.hia.nrc.gc.ca/en/hst/).
The search cones round the [original cap](../generated/P6_field.md)
outwards. Keep the [unchanged photometry cohort](../generated/P6_field_photometry.md).
The AEGIS query schema and programme mix were inspected before
this protocol was frozen. This is exploratory. No detector data.

Require a unique calibrated exposure with its matching raw identity.
Verify programme, band, acquisition times and finite footprint.
Collapse products of the same exposure. Group by programme and
[observation set](https://hst-docs.stsci.edu/hstdhb/2-hst-file-names/2-2-rootnames).
Do not infer distinct visits from filter rows. Test overlap by
placing each pre-existing bright object's centre inside the archived
spherical footprint. Report single and repeated coverage, including
same-band repeats in different sets. Treat a boundary as possible
coverage. No replacement or exclusion of objects from the roster.

A footprint permits a possible measurement. It does not guarantee
a usable centre, a stamp, valid pixels, registration, a complete
visit stack or independent errors. No combined catalogue product
inherits this screen. No change to the identity rule or detector.
Compare coverage with the frozen group requirement only for this
route. No images, masks, new object catalogues or holdout.

Additional diagnostic after seeing the programme lists, before
calculating source coverage. For a deliberately generous comparison
also count all same-band exposure footprints outside the parent
union regardless of date. Keep this separate from the primary
screen and never use it to qualify an object.

## Follow-up verification

Independent reviewers identified which programmes could supply
same-band repeats. Check those programmes against the archived
STScI visit windows. For each candidate and band, require different
observation sets with disjoint visit windows and individual exposure
times contained in their respective windows. Count a centre only
once across all pairs. Report unverified or failed checks separately.
Perform a leave-one-programme-out check of repeat opportunities.
This is an audit selected after the footprint counts. It cannot
measure galaxy positions or independently validate detector scores.

## Result

The [report and exposure ledger](../generated/P6_field_exposures.md)
identify later same-band visits in both fields. The archived
windows from [STScI for AEGIS](https://www.stsci.edu/hst-program-info/visits/?program=15103)
and [STScI for UDS](https://www.stsci.edu/hst-program-info/visits/?program=15363)
support the time separation for every repeated centre in this
screen. All same-band repeats in each field depend on a single
programme. Even including earlier non-parent exposures gives
insufficient direct repeats for a full per-object repeat design.

The verified property is nonreuse of input exposures under the
published programme inventory. We have no exact list of the
exposures accepted by the original reduction. We have no basis to
infer independent position errors, actual use of each pixel, valid
detections, or completeness beyond this CADC snapshot. A single
visit can contribute to multiple comparisons. Reference stars,
telescope calibration and reconstruction errors can be shared.
Nothing here certifies an HSC stack. A centre on a detector edge
may lack even a usable local stamp.

The group target governs the eventual detector experiment. It
does not specify a calibration sample size. This check rules out
requiring direct later repeat measurements for every group through
this route. Extrapolating a calibration from these sparse visits
across fields, magnitudes or blends would require independent
validation. Preserve the [D-437 grouping rules](P6_D437_plan.md).
No identities assigned. No model or sealed data access.

## Reproduce

The [CADC manifest](../../data/manifests/cadc_hst_d441.json) contains
the precise read-only TAP queries, parameters, counts queries and
digests. [STScI records](../../data/manifests/stsci_visits_d441.json)
pin the visit status pages. Transfer totals measure response bodies.
Use the archived files under `data/raw/cadc_hst_d441` and the
original local [photometry](P6_field_photometry.md). A live service
can reorder or revise records. Never substitute a new result for a
pinned file. No network access is needed for the report.

In separate clean checkouts at the producer revisions, before
their respective results exist, run the corresponding command.
Keep full Git history. Do not overwrite either archive.

```sh
# 84f12a0
.venv/bin/python scripts/s3_field_exposures.py
# 558f40d
.venv/bin/python scripts/s3_field_visit_check.py
# Current checkout, tracked records only
.venv/bin/python scripts/s3_field_exposures_report.py | diff -u docs/generated/P6_field_exposures.md -
```
