# Does the opposite region guide the strength of correction?

D-333 · [Restored folds](../../results/p6/s3_arc_sector_pairs_v1.json) · [Method](../research/P6_arc_sector_release.md). Lower control MSE is better. Shuffled and best constant use control answers and are diagnostic only.

## Endpoint mixture · transfer fail

- Observed wins against both endpoints 4/6, against shuffled 4/6, against best constant 4/6.
- Conditional wins against both endpoints 4/6, against shuffled 4/6, against best constant 4/6.

Galaxy | Stream | Observed | Shuffled | Best constant | Conditional | Shuffled | Best constant | Paired projection | Max weight drift | Raw control MSE
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 6.9516369 | 7.0518090 | 7.0094870 | 6.2453841 | 6.3487428 | 6.2913190 | 0.6442761 | 0.0833938 | 567024.3107002
40818 | B | 6.2435659 | 6.3765238 | 6.2545025 | 6.6829597 | 6.8209320 | 6.6934214 | 0.8275921 | 0.0812633 | 551301.7175402
135499 | A | 1.3837026 | 1.3764479 | 1.3738903 | 0.7654861 | 0.7557717 | 0.7458194 | 1.7510784 | 0.1668936 | 88577.3888153
135499 | B | 1.3540312 | 1.3503771 | 1.3463730 | 0.9009704 | 0.8931299 | 0.8888379 | 0.5573109 | 0.1694363 | 92943.2190807
38709 | A | 13.0008779 | 14.1696244 | 13.0657403 | 12.7825068 | 13.9555612 | 12.8528394 | 1.1681152 | 0.1327876 | 11326666.2782216
38709 | B | 13.2128904 | 14.2981417 | 13.2681570 | 12.8428523 | 13.9256115 | 12.8747573 | 1.0544185 | 0.0964873 | 11946250.4357619

## Continuous fit · transfer fail

- Observed wins against both endpoints 4/6, against shuffled 4/6, against best constant 4/6.
- Conditional wins against both endpoints 4/6, against shuffled 4/6, against best constant 4/6.

Galaxy | Stream | Observed | Shuffled | Best constant | Conditional | Shuffled | Best constant | Paired projection | Max weight drift | Raw control MSE
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 6.9669400 | 7.0674070 | 7.0094870 | 6.2579791 | 6.3663415 | 6.2913190 | 0.6235446 | 0.0900958 | 562120.3135879
40818 | B | 6.2383802 | 6.3983425 | 6.2545025 | 6.6769161 | 6.8431224 | 6.6934214 | 0.8347203 | 0.0265653 | 549954.7871656
135499 | A | 1.3945922 | 1.3812627 | 1.3738903 | 0.7799608 | 0.7612222 | 0.7458194 | 1.5749763 | 0.1885946 | 89064.0147042
135499 | B | 1.3688361 | 1.3533113 | 1.3463730 | 0.9159231 | 0.8959743 | 0.8888379 | 1.0853004 | 1.0000000 | 94024.6622631
38709 | A | 13.0118788 | 14.4249734 | 13.0657403 | 12.7895966 | 14.2106701 | 12.8528394 | 1.1871595 | 0.0406199 | 11352274.5488586
38709 | B | 13.2073487 | 14.4173217 | 13.2681570 | 12.8398615 | 14.0468340 | 12.8747573 | 0.6753530 | 0.4285158 | 11914924.7405830
