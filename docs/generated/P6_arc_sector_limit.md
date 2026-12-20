# Can a constant fraction of the self correction work?

D-332 · [D-328 restored controls](../../results/p6/s3_arc_sector_pairs_v1.json). Intervals are open. The oracle sees the validation errors separately for every window and metric. It cannot be used for prediction. Lower error is better.

Galaxy | Stream | Metric | Common fraction within group | Better endpoint MSE | Oracle MSE
---|---|---|---|---:|---:
40818 | A | observed | (0.7771549, 1.0000000) | 7.0109680 | 6.8180633
40818 | A | conditional | empty | 6.2913190 | 6.1146135
40818 | B | observed | empty | 6.2545025 | 6.2179798
40818 | B | conditional | empty | 6.6934214 | 6.6632567
135499 | A | observed | (0.0000000, 0.5434133) | 1.3756918 | 1.3267346
135499 | A | conditional | empty | 0.7458194 | 0.7114453
135499 | B | observed | (0.0000000, 0.2806321) | 1.3469028 | 1.3018638
135499 | B | conditional | (0.0000000, 0.2464090) | 0.8892463 | 0.8444776
38709 | A | observed | empty | 13.0657403 | 12.9361530
38709 | A | conditional | empty | 12.8528394 | 12.7324908
38709 | B | observed | empty | 13.2681570 | 13.0981991
38709 | B | conditional | empty | 12.8747573 | 12.7382498

Intersection across all requirements is empty.
