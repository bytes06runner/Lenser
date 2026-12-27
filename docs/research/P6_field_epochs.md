# D-442 · Internal CANDELS sky coverage

## Schedule locked before counting

Use the [existing CADC snapshot](../../data/manifests/cadc_hst_d441.json)
and frozen D-437 roster only. No retrieval. The
[Rodney et al. survey table](https://ntrs.nasa.gov/api/citations/20150010729/downloads/20150010729.pdf#page=3)
gives mean MJDs for each pair and identifies interlocking AEGIS
halves. Follow the [programme schedule](https://arxiv.org/abs/1105.3753)
and the archived [EGS](https://www.stsci.edu/hst-program-info/visits/?program=12063)
and [UDS](https://www.stsci.edu/hst-program-info/visits/?program=12064)
visit records. The [config](../../configs/p6_s3_field_epochs_v1.yaml)
fixes the epoch centres, programme IDs and visit exceptions.
The date distribution, visit identifiers and incomplete exposure
counts in the archive were inspected first. No source coverage
in these programmes was computed to choose boundaries.

Match spring observations within each year in EGS. Match the
November and winter visits in UDS. Never pair different EGS
halves. Require both endpoints of an exposure within a quarter
of the separation from exactly one published mean. Require every
visit to stay on the same side within a block. Fail on ambiguous
dates or repeated raw roots. In UDS the official visit report
marks 5K failed and EK its replacement. Drop the former even if
calibrated metadata are present. Record incomplete visits rather
than guessing missing exposure coverage. Use available single
frames for this geometric screen.

## Estimand

For a given field, block and band take the union of individual
exposure footprints in each period, then the intersection of
the periods. Report each side, overlap and union across matched
pairs by distinct candidate centre. Also require both filters in
the same block as a diagnostic. Raw and calibrated rows must
agree. Compute inward clearance to spherical edges of each
exposure separately. The extra margins are illustrative, chosen
before counting, without a claim about stamp size. Measure lost
coverage by dropping each observation set as a pointing proxy,
retaining every alternative pointing. These losses need not add.
Compare the primary result with D-441 on the same parent roster.
No independence relative to the combined image or qualification
of physical sources follows. Preserve the [stopping rule](P6_D442_plan.md).
