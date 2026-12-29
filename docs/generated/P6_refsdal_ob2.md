# D-468 · Refsdal OB2 metadata inventory

[Decision](../research/P6_D468.md) · [Review](../audits/P6_D468_review.md) · [Archived projection and receipts](../../results/p6/s3_refsdal_ob2_v1.json) · [Field](P6_refsdal_ancestry.md)

ESO-VLT-U2 / XSHOOTER · programme `295.D-5014(A)` · OB `1230949` · `Refsdal_S1S2_2` · start 2015-06-15T23:18:57 UTC. The programme-night tally and OB lookup agree on 35 unique records. The release fields predate 2026-12-29 UTC. The replay uses 27 metadata responses (1,301,896 bytes of payload).

## Science frames

Each row groups the arm files by template and offset. All are OBJECT frames. The UVB, VIS and NIR columns give the timestamp portions of ESO IDs starting with `XSHOO.`. Exposure times and calibration links can differ by arm.

Pair | Offset along slit (arcsec) | UVB | VIS | NIR
--- | ---: | --- | --- | ---
1 | 3.605599 | 2015-06-15T23:25:42.277 | 2015-06-15T23:25:47.438 | 2015-06-15T23:25:50.661
1 | -3.493654 | 2015-06-15T23:46:15.236 | 2015-06-15T23:46:20.447 | 2015-06-15T23:46:23.903
2 | 3.511045 | 2015-06-16T00:09:06.678 | 2015-06-16T00:09:11.819 | 2015-06-16T00:09:14.960
2 | -3.251790 | 2015-06-16T00:29:41.218 | 2015-06-16T00:29:46.378 | 2015-06-16T00:29:49.531

Total exposure time in seconds — UVB 4736, VIS 4340, NIR 4800.

## Nominal slit geometry

[Kelly et al., Table 2](https://arxiv.org/pdf/1512.09093#page=3) reference 11:49:35.511 +22:23:44.65 J2000. Header ADA POSANG -108.2° gives PA 108.2° east of north. VIS slit 1.2x11 arcsec, half-width 0.6 arcsec. Commanded throw 7 arcsec, jitter width 0.5 arcsec. Common along-slit interval length from header offsets alone 3.901 arcsec.

Positions below are nominal offsets from the paper coordinate in arcseconds. Positive across follows PA + 90°. Motion residual is the norm of the difference between the header sky offsets and the pointing change from the last acquisition. It checks relative motion only.

VIS ID | Along | Across | Motion residual
--- | ---: | ---: | ---:
XSHOO.2015-06-15T23:25:47.438 | +5.123 | -2.040 | 0.010
XSHOO.2015-06-15T23:46:20.447 | -1.981 | -2.054 | 0.025
XSHOO.2015-06-16T00:09:11.819 | +5.026 | -2.046 | 0.017
XSHOO.2015-06-16T00:29:46.378 | -1.729 | -2.023 | 0.008

For acquisitions we project the recorded slit pixel through the nominal CD/TAN coordinate system. The last column tests the alternate pixel origin.

Acquisition ID | Filter | Along | Across | Across if zero-based
--- | --- | ---: | ---: | ---:
XSHOO.2015-06-15T23:24:41.356 | `z_prime` | +1.009 | +5.750 | +5.573
XSHOO.2015-06-15T23:25:10.476 | `z_prime` | +1.237 | -1.681 | -1.857

Atmospheric corrector MODE / SWSIM combinations across science headers — AUTO/T. None of these offsets measures delivered throughput or a missed target.

## Shared visible-arm calibration ancestry

Acquisition and attached flexure IDs in the first Raw2Master reply — XSHOO.2015-06-15T23:24:41.356, XSHOO.2015-06-15T23:25:10.476, XSHOO.2015-06-15T23:22:14.938, XSHOO.2015-06-15T23:22:31.410.

All 8 CalSelector replies agree on the requested science pair within each template. Main branches are marked complete and certified. Auxiliary statuses are retained separately.

- Raw2Raw — 71 shared non-science IDs across pairs. Non-science IDs per reply — 71. Uncertified auxiliary categories in the first reply — ACQ_IMAGE, AFC_ATT_VIS.
- Raw2Master — 17 shared non-science IDs across pairs. Non-science IDs per reply — 17. Uncertified auxiliary categories in the first reply — ACQ_IMAGE, AFC_ATT_VIS.
- Intervening LAMP,AFC frames — 12. Linked by the returned VIS trees — 0.
- Response `M.XSHOOTER.2017-02-22T16:11:07.126` · slit 5.0x11 arcsec · standard EG274 V11.03 · OB `200213847`. Raw parents confirmed by the response header and standard table — XSHOO.2015-06-16T04:46:46.481, XSHOO.2015-06-16T04:51:08.643.

No dated historical reduction receipt is inferred from these associations.

Retain field block `ADP.2016-06-14T14:10:28.148`. Exact X-shooter OB token among field MUSE observation IDs — False. Anywhere in the frozen MUSE links — False. Different identifiers cannot certify independent errors or create new hosts. No image or spectrum was read.
