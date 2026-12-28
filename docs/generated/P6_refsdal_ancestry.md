# D-466 · Refsdal field ancestry in the frozen graph

[Evidence review](../research/P6_D466.md) · [Audit](../audits/P6_D466_review.md) · [Observation graph](../../results/p6/s3_frame_v1.json) · [ESO links](../../results/p6/s3_frame_links_v1.json) · [Programme keys](../../results/p6/s3_identity_reference_v1.json)

Start from the exact MACS1149 MUSE product in the [D-465 match table](P6_identity_reference.md#exact-muse-links). Follow shared ACS/WFC F814W exposure IDs and shared ESO observation IDs in separate namespaces. Keep every bridge.

Block `ADP.2016-06-14T14:10:28.148` contains 15 cube products, 10 distinct ESO observation IDs and 133 Hubble exposure IDs. Of the Hubble IDs, 129 touch the starting product directly.

Hubble programme | Direct | Whole block
--- | ---: | ---:
10493 | 4 | 4
13504 | 84 | 84
14208 | 11 | 11
14872 | 6 | 6
15117 | 14 | 14
15308 | 4 | 8
9722 | 6 | 6

MUSE product | Starting link | Programme tokens | ESO observation IDs
--- | --- | --- | ---
ADP.2016-06-14T14:10:28.148 | – | 294.A-5032(A) | 1207340
ADP.2016-06-14T18:08:10.577 | – | 294.A-5032(A) | 1207348
ADP.2016-06-14T18:08:10.583 | – | 294.A-5032(A) | 1207346
ADP.2016-06-14T18:08:10.589 | – | 294.A-5032(A) | 1207350
ADP.2016-06-14T18:08:10.603 | – | 294.A-5032(A) | 1207344
ADP.2016-06-21T00:31:05.292 | – | 294.A-5032(A) | 1207350
ADP.2017-03-24T16:26:09.634 | yes | 294.A-5032(A) | 1207340, 1207344, 1207346, 1207348, 1207350
ADP.2021-04-16T16:05:36.062 | – | 105.20P5.001 | 2761481
ADP.2021-04-16T17:39:55.338 | – | 105.20P5.001 | 2761490
ADP.2021-04-28T06:30:56.999 | – | 105.20P5.001 | 2761239
ADP.2022-02-04T13:04:05.451 | – | 105.20P5.001 | 2761497
ADP.2022-02-10T17:09:04.301 | – | 105.20P5.001 | 2732085
ADP.2022-02-14T17:41:49.857 | – | 105.20P5.001 | 2761239
ADP.2022-02-23T19:24:41.098 | – | 105.20P5.001 | 2761239
ADP.2023-04-13T16:58:56.304 | – | 105.20P5.001 | 2732085, 2761239, 2761481, 2761490, 2761497

## Hubble exposure IDs by programme

- **10493** j9dd07v2q, j9dd07v3q, j9dd07v5q, j9dd07v7q
- **13504** jcdu36e5q, jcdu36e7q, jcdu36ebq, jcdu36eeq, jcdu40f6q, jcdu40f8q, jcdu40fcq, jcdu40ffq, jcdu45l2q, jcdu45l4q, jcdu45l8q, jcdu45lbq, jcdu50flq, jcdu50fnq, jcdu50frq, jcdu50fuq, jcdu51vrq, jcdu51vtq, jcdu51vxq, jcdu51w0q, jcdu55piq, jcdu55pkq, jcdu55poq, jcdu55prq, jcdu60fsq, jcdu60fuq, jcdu60fyq, jcdu60g1q, jcdu63gnq, jcdu63gpq, jcdu63gtq, jcdu63gwq, jcdu65tgq, jcdu65tiq, jcdu65tmq, jcdu65tpq, jcdu81b2q, jcdu81b8q, jcdu81bfq, jcdu81bmq, jcdu82gbq, jcdu82ghq, jcdu82goq, jcdu82gvq, jcdu83l3q, jcdu83l9q, jcdu83lgq, jcdu83lnq, jcdu91tzq, jcdu91u5q, jcdu91ucq, jcdu91ujq, jcdu92bgq, jcdu92buq, jcdu92clq, jcdu92csq, jcdu93g2q, jcdu93gcq, jcdu93gpq, jcdu93h2q, jcdu94gqq, jcdu94gwq, jcdu94h3q, jcdu94haq, jcdu95hjq, jcdu95hpq, jcdu95hwq, jcdu95i3q, jcdu96lmq, jcdu96lsq, jcdu96lzq, jcdu96m6q, jcdu97qmq, jcdu97qsq, jcdu97qzq, jcdu97r6q, jcdu98x8q, jcdu98xeq, jcdu98xmq, jcdu98xuq, jcdu99y3q, jcdu99y9q, jcdu99ygq, jcdu99ynq
- **14208** jcxza1dqq, jcxza1dsq, jcxza1duq, jcxza1dwq, jcxza2e1q, jcxza2e4q, jcxza2e7q, jcxza2eaq, jcxza6eaq, jcxza6ecq, jcxza6eeq
- **14872** jddd01fnq, jddd01fpq, jddd01frq, jddd03gdq, jddd03geq, jddd03ggq
- **15117** jdm94ifnq, jdm94ifsq, jdm94jg5q, jdm94jgaq, jdm94lh5q, jdm94lhaq, jdm94mecq, jdm94meiq, jdm94neyq, jdm94nf3q, jdm94ofgq, jdm94oflq, jdm94pfyq, jdm94pg3q
- **15308** jdgs02qdq, jdgs02qoq, jdgs02rgq, jdgs02rpq, jdgs03f5q, jdgs03fgq, jdgs03fkq, jdgs03ftq
- **9722** j8qu08y9q, j8qu08ykq, j8qu08ysq, j8qu08ywq, j8qu08z0q, j8qu08z4q

These are recorded links within a nominal footprint block. They do not establish which pixels cover the host or the exact inputs to a published reconstruction. WFC3/UVIS is outside the ACS-only selection. Exposure IDs cannot establish component identity, errors, or reuse rights.
