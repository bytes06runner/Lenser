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
