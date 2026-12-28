# D-465 · Which references link to the saved observations?

[Evidence and rights](../research/P6_D465.md) · [Independent review](../audits/P6_D465_review.md) · [Observation keys](../../data/manifests/d465_references_v1.yaml) · [Archive](../../results/p6/s3_identity_reference_v1.json)

The [linked graph](P6_frame_links.md) has **586 blocks**. Geometry needs **185** independently eligible groups. The distinct union of the listed keys touches **146** blocks. 440 have no hit on those keys. This is a screen of named references only. Broader catalogues have no assigned count.

Reference | Match to frozen metadata | Distinct blocks
--- | --- | ---:
[MAGNUS](https://arxiv.org/html/2510.23863v1#S2.T1) | 19 of 35 exact ESO cube IDs | 18
[MAGNUS subset](https://arxiv.org/html/2510.23863v1#S3.T2) | 16 of those cubes also touch a Hubble exposure in a listed ACS/WFC F814W programme for the same named field | 15
[Swift-BAT](https://arxiv.org/pdf/2107.04213#page=3) | 1 of 1 HST programme keys | 60
[GOALS](https://arxiv.org/pdf/1303.3977#page=4) | 1 of 1 HST programme keys | 32
[MUSE-ALMA Haloes](https://arxiv.org/pdf/2211.16517#page=7) | 1 of 5 MUSE programme keys | 1
[PHANGS nebulae](https://www.eso.org/rm/api/v1/public/releaseDescriptions/235#page=1) | 8 of 9 MUSE programme keys | 18
[Cluster atlas](https://arxiv.org/html/2009.09784#S2.T2) | 16 of 18 MUSE programme keys | 32
[MUSE-Wide](https://arxiv.org/html/1811.06549) | 0 of 5 MUSE programme keys | 0

The programme rows include every intersecting product under each listed programme, even unrelated pointings. An adjacent Hubble programme match does not identify the exact Hubble input to a publication.

Programme rows alone touch 140 distinct blocks. Adding only the MAGNUS subset gives 144. Adding all exact MAGNUS cubes instead gives 146, a shortfall of 39 even if each such block supplied a group. Every union counts a block once.

Across 313 Hubble programmes the largest reach is 60 blocks (15444). No programme is an independent unit by itself.

## Exact MUSE links

Published field | ESO cube | Block representative | Adjacent Hubble exposures in listed programme
--- | --- | --- | ---:
A1063 | ADP.2017-03-28T12:46:01.331 | ADP.2016-06-17T16:14:33.503 | 92
A1835 | ADP.2019-01-02T09:51:36.335 | ADP.2018-04-10T08:33:37.217 | 6
A370 | ADP.2017-06-06T13:13:38.674 | ADP.2016-06-17T13:12:32.757 | 92
BULLET | ADP.2017-03-24T12:23:57.159 | ADP.2016-06-15T10:33:02.848 | 4
LAB1 | ADP.2017-03-28T12:26:19.431 | ADP.2016-06-17T17:23:06.502 | 0
MACS0257 | ADP.2019-11-25T09:40:00.922 | ADP.2017-10-06T16:02:25.108 | 3
MACS0416 | ADP.2017-03-24T16:19:17.624 | ADP.2016-06-02T12:06:23.072 | 96
MACS0416 | ADP.2019-10-09T11:36:01.797 | ADP.2016-06-02T12:06:23.072 | 96
MACS0940 | ADP.2019-01-02T09:02:39.474 | ADP.2017-03-21T10:22:19.550 | 6
MACS1149 | ADP.2017-03-24T16:26:09.634 | ADP.2016-06-14T14:10:28.148 | 0
MACS2129 | ADP.2017-03-27T15:26:07.717 | ADP.2016-06-24T11:29:32.908 | 6
MACS2214 | ADP.2020-03-30T10:35:44.574 | ADP.2017-10-11T08:56:15.895 | 6
MS0451 | ADP.2017-06-07T07:24:11.988 | ADP.2016-07-27T12:09:19.892 | 6
NGC1052 | ADP.2018-12-20T09:53:26.537 | ADP.2018-09-08T01:00:45.371 | 76
RXJ1347 | ADP.2019-01-02T09:51:36.307 | ADP.2016-07-11T14:22:26.419 | 12
RXJ2129 | ADP.2017-12-14T12:30:03.217 | ADP.2016-10-07T12:29:59.981 | 0
RXS0437 | ADP.2021-04-29T08:02:29.347 | ADP.2020-02-20T15:47:45.624 | 3
SDSSJ1029 | ADP.2019-08-30T07:41:35.874 | ADP.2019-03-25T19:10:22.965 | 6
SMACS2131 | ADP.2019-11-25T09:40:00.887 | ADP.2018-10-09T20:59:21.605 | 3

The representative is the smallest cube ID in the connected block. The last column counts exposure links for that row. Rows may share exposures. No galaxy membership, non-detection rate or localization score can be inferred.
