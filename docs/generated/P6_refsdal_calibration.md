# D-470 · Refsdal VIS calibration trace

[Decision](../research/P6_D470.md) · [Audit](../audits/P6_D470_review.md) · [Archived records](../../results/p6/s3_refsdal_calibration_v1.json) · [Nod geometry](P6_refsdal_ob2.md)

ESO programme `295.D-5014(A)` · OB `1230949`. The archive contains 42 additional receipts including documentation. The 6 night-log requests yield 1 unique payload covering 35 exposures. Each acquisition filter in this OB agrees across the instrument table, header and night log. These descriptions share an origin.

### Programme acquisition frames

ESO header | OB | Target visit | Wheel name, ID and slot | OB log
--- | --- | --- | --- | ---
[`XSHOO.2015-05-16T00:08:17.074`](https://archive.eso.org/hdr?DpId=XSHOO.2015-05-16T00:08:17.074) | 1227321 | Refsdal_S1S2_1 | r_prime, PS3, 3 | outside OB
[`XSHOO.2015-05-16T00:08:41.164`](https://archive.eso.org/hdr?DpId=XSHOO.2015-05-16T00:08:41.164) | 1227321 | Refsdal_S1S2_1 | r_prime, PS3, 3 | outside OB
[`XSHOO.2015-06-15T23:24:41.356`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:24:41.356) | 1230949 | Refsdal_S1S2_2 | z_prime, PS12, 12 | z_prime
[`XSHOO.2015-06-15T23:25:10.476`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:25:10.476) | 1230949 | Refsdal_S1S2_2 | z_prime, PS12, 12 | z_prime
[`XSHOO.2015-06-16T23:29:03.276`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T23:29:03.276) | 1230952 | Refsdal_S2S3 | z_prime, PS12, 12 | outside OB
[`XSHOO.2015-06-16T23:29:54.606`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T23:29:54.606) | 1230952 | Refsdal_S2S3 | z_prime, PS12, 12 | outside OB

### Internal lamp path and visible science nods

Acquisition and guiding slide / VIS slit settings and flexure voltages come from the headers. A lamp row records a configuration. It cannot identify the shift applied later.

ESO header | Type | Slide / slit | Flexure X, Y (V) | Guide
--- | --- | --- | --- | ---
[`XSHOO.2015-06-15T23:21:45.575`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:21:45.575) | LAMP,AFC | SLOT / Pin_0.5 | -1.1080, +0.1900 | OFF
[`XSHOO.2015-06-15T23:22:14.938`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:22:14.938) | LAMP,AFC | PIN / 5.0x11 | -1.1080, +0.1900 | OFF
[`XSHOO.2015-06-15T23:22:31.410`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:22:31.410) | LAMP,AFC | PIN / 5.0x11 | -1.2380, +0.1480 | OFF
[`XSHOO.2015-06-15T23:25:47.438`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:25:47.438) | OBJECT | SLOT / 1.2x11 | -1.2420, +0.1480 | ON
[`XSHOO.2015-06-15T23:46:20.447`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-15T23:46:20.447) | OBJECT | SLOT / 1.2x11 | -1.2420, +0.1480 | ON
[`XSHOO.2015-06-16T00:07:07.028`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:07:07.028) | LAMP,AFC | SLOT / Pin_0.5 | -1.2420, +0.1480 | ON
[`XSHOO.2015-06-16T00:07:35.590`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:07:35.590) | LAMP,AFC | PIN / 5.0x11 | -1.2420, +0.1480 | ON
[`XSHOO.2015-06-16T00:07:54.371`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:07:54.371) | LAMP,AFC | PIN / 5.0x11 | -1.1970, +0.1750 | ON
[`XSHOO.2015-06-16T00:08:24.074`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:08:24.074) | LAMP,AFC | PIN / 5.0x11 | -1.1880, +0.1700 | ON
[`XSHOO.2015-06-16T00:09:11.819`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:09:11.819) | OBJECT | SLOT / 1.2x11 | -1.1840, +0.1750 | ON
[`XSHOO.2015-06-16T00:29:46.378`](https://archive.eso.org/hdr?DpId=XSHOO.2015-06-16T00:29:46.378) | OBJECT | SLOT / 1.2x11 | -1.1840, +0.1750 | ON

Distinct guide coordinate pairs in science headers = 1. These are guide settings. The signed projection is sin(q − P), the cross-slit component of a unit vector toward zenith. P points along the nominal slit and q is the parallactic angle, both east of north. Positive cross direction is P + 90°. Start and end values describe geometry and actuator settings only.

VIS exposure (UTC) | P (°) | q (°) | Unit projection | Atmospheric X, Y (V) | Tracking | ADC3, ADC4 mode/simulation | Independent sky error
--- | --- | --- | --- | --- | --- | --- | ---
2015-06-15T23:25:47.438 | +108.2 | 170.926 → 165.233 | +0.8888 → +0.8390 | -1.7440, +1.6250 → -1.7380, +1.6540 | NORMAL | AUTO/T, AUTO/T | unknown
2015-06-15T23:46:20.447 | +108.2 | 164.771 → 159.346 | +0.8346 → +0.7787 | -1.7440, +1.6250 → -1.7330, +1.6860 | NORMAL | AUTO/T, AUTO/T | unknown
2015-06-16T00:09:11.819 | +108.2 | 158.270 → 153.223 | +0.7668 → +0.7074 | -1.7320, +1.6930 → -1.7280, +1.7270 | NORMAL | AUTO/T, AUTO/T | unknown
2015-06-16T00:29:46.378 | +108.2 | 152.812 → 148.144 | +0.7023 → +0.6420 | -1.7320, +1.6930 → -1.7260, +1.7600 | NORMAL | AUTO/T, AUTO/T | unknown

### Historical product ancestry

The spectrum headers and attached spatial products below agree with the original VIS pairs. Coordinates repeat the initial nod of each pair. Each recipe step references the same flexure masters by category, filename and recorded data checksum. Checksums are header values. No science array was retrieved.

ESO product | Raw nods (UTC) | Pipeline | Product axes or type | Response file
--- | --- | --- | --- | ---
[`ADP.2015-07-06T15:16:04.280`](https://archive.eso.org/hdr?DpId=ADP.2015-07-06T15:16:04.280) | 23:25:47.438 / 23:46:20.447 | xshoo/2.5.4 | spectrum | `XS_GRSF_130125A_VIS.fits`
[`ADP.2015-07-06T15:16:04.320`](https://archive.eso.org/hdr?DpId=ADP.2015-07-06T15:16:04.320) | 00:09:11.819 / 00:29:46.378 | xshoo/2.5.4 | spectrum | `XS_GRSF_130125A_VIS.fits`
[`ADP.2017-05-11T13:10:47.524`](https://archive.eso.org/hdr?DpId=ADP.2017-05-11T13:10:47.524) | 23:25:47.438 / 23:46:20.447 | xshoo/2.7.0b | spectrum | `XS_PRMF_150615A_S5.0x11_1x1_VIS_Ct_NOD.fits`
[`ADP.2017-05-11T13:10:47.525`](https://archive.eso.org/hdr?DpId=ADP.2017-05-11T13:10:47.525) | 23:25:47.438 / 23:46:20.447 | xshoo/2.7.0b | nm, arcsec | `XS_PRMF_150615A_S5.0x11_1x1_VIS_Ct_NOD.fits`
[`ADP.2017-05-11T13:10:47.529`](https://archive.eso.org/hdr?DpId=ADP.2017-05-11T13:10:47.529) | 00:09:11.819 / 00:29:46.378 | xshoo/2.7.0b | spectrum | `XS_PRMF_150615A_S5.0x11_1x1_VIS_Ct_NOD.fits`
[`ADP.2017-05-11T13:10:47.530`](https://archive.eso.org/hdr?DpId=ADP.2017-05-11T13:10:47.530) | 00:09:11.819 / 00:29:46.378 | xshoo/2.7.0b | nm, arcsec | `XS_PRMF_150615A_S5.0x11_1x1_VIS_Ct_NOD.fits`

All 36 recorded extraction parameter values agree across the listed steps. Localization uses MANUAL with slit position 0, extraction uses NOD. The nightly response links to [`M.XSHOOTER.2017-02-22T16:11:07.126`](https://archive.eso.org/hdr?DpId=M.XSHOOTER.2017-02-22T16:11:07.126), target EG274 V11.03, OB 200213847. The older master response lacks a checksum in these cards.

Flexure master | Category | File | Recorded raw parents
--- | --- | --- | ---
[`M.XSHOOTER.2015-06-17T11:31:28.123`](https://archive.eso.org/hdr?DpId=M.XSHOOTER.2015-06-17T11:31:28.123) | DISP_TAB_AFC_VIS | `XS_PDTA_150615B_Pin05_1x1_VIS_Ct.fits` | XSHOO.2015-06-15T23:21:45.575 (AFC_ATT_VIS)
[`M.XSHOOTER.2015-06-17T11:42:24.470`](https://archive.eso.org/hdr?DpId=M.XSHOOTER.2015-06-17T11:42:24.470) | ORDER_TAB_AFC_SLIT_VIS | `XS_POTA_150615B_Pin05_1x1_VIS_Ct.fits` | XSHOO.2015-06-15T16:28:01.153 (FLAT_SLIT_VIS)<br>XSHOO.2015-06-15T16:28:35.837 (FLAT_SLIT_VIS)<br>XSHOO.2015-06-15T16:29:10.180 (FLAT_SLIT_VIS)<br>XSHOO.2015-06-15T16:29:42.812 (FLAT_SLIT_VIS)<br>XSHOO.2015-06-15T23:21:45.575 (AFC_ATT_VIS)
[`M.XSHOOTER.2015-06-17T11:49:36.416`](https://archive.eso.org/hdr?DpId=M.XSHOOTER.2015-06-17T11:49:36.416) | XSH_MOD_CFG_OPT_AFC_VIS | `XS_PMCA_150615B_Pin05_1x1_VIS_Ct.fits` | XSHOO.2015-06-15T23:21:45.575 (AFC_ATT_VIS)

Of 7 VIS lamp records, 1 appears in these master parent lists. The common lamp is `XSHOO.2015-06-15T23:21:45.575`. The order table also includes flat fields.

### ESO quality control

VIS query | Civil date range | Rows returned | Matching OB or exposure
--- | --- | ---: | ---:
[`xshooter_flexure`](https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=xshooter_flexure) | 2015-06-15 to 2015-06-16 | 29 | 1
[`xshooter_science_public`](https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=xshooter_science_public) | 2015-06-15 to 2015-06-16 | 41 | 4
[`xshooter_sci_slit`](https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=xshooter_sci_slit) | 2015-06-15 to 2015-06-16 | 0 | 0
[`xshooter_sci_mf`](https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=xshooter_sci_mf) | 2015-06-15 to 2015-06-16 | 0 | 0

The optical model and QC row agree on the raw lamp, CDB filename and pipeline filename. The following columns preserve the native field conventions. No angular conversion is justified.

Reported fields | X | Y
--- | ---: | ---:
QC1 shift_x, shift_y | 0.402573 | -20.484892
Master QC AFC XSHIFT, YSHIFT | -0.246669828891754 | 0.463622897863388
QC1 flex_corr_x2, flex_corr_y2 (V) | -1.108 | 0.19

Equal reported shift pairs = False. QC actuator values equal lamp AFC voltages = True. Empty queries apply only to this selection. Neither the shift discrepancy nor a missing row measures a sky displacement.
