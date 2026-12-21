# D-374 · Can changing the strength rescue the nearest location?

[Protocol](../research/P6_arc_signed_bound.md) · [Paired replay](P6_arc_interference.md) · [Control patterns](P6_arc_bias_transfer.md)

16 controls, 6 nearby pairs on 2 nearby development galaxies. Each row can use its own strength. Signed allows reversal. Unit runs from zero to full. Ray allows any nonnegative strength. Safe adds the paired no-halo peak constraint.

Galaxy/site/stream | Nearest | Signed | Unit | Unit safe | Ray | Ray safe
---|---:|---|---|---|---|---
38709/210/A | 10 | no | no | no | no | no
38709/210/B | 10 | no | no | no | no | no
135499/113/A | 22 | no | no | no | no | no
135499/113/B | 22 | no | no | no | no | no
135499/114/A | 30 | no | no | no | no | no
135499/114/B | 30 | no | no | no | no | no
Total | — | 0/6 | 0/6 | 0/6 | 0/6 | 0/6

Shared strength | Unit | Ray | Positive
---|---|---|---
Rankings | no | no | no
Controls | yes | yes | yes
Both | no | no | no

## Rival certificates

The strength must exceed every lower bound and stay below every upper bound. A parallel obstruction rules out all strengths. One witness per bound. Use the verdicts for exact stored-score comparisons. Displayed bounds are rounded. Contributions are nearest minus rival at zero strength on the injected map.

Galaxy/site/stream | Rival | Bound | Strength | Smooth | Direct | Noise | Cost | Gap
---|---:|---|---:|---:|---:|---:|---:|---:
38709/210/A | 1 | lower | 2.430838 | -3.296522 | 1.780234 | -0.1240504 | -0.8296213 | -2.469959
38709/210/A | 17 | upper | 0.009820513 | 0.1222863 | -0.1583856 | -0.493821 | 0.5328548 | 0.002934507
38709/210/B | 5 | lower | 1.781835 | -1.637042 | 1.090116 | -0.3416585 | -0.6502648 | -1.538849
38709/210/B | 12 | upper | 0.07412678 | 0.510779 | 0.4949822 | -0.7238203 | -0.1638287 | 0.1181122
135499/113/A | 8 | lower | 3.156892 | 0.04777964 | 0.1024591 | -0.3884447 | -0.02685438 | -0.2650603
135499/113/A | 1 | upper | -3.606742 | 0.07790805 | 0.26993 | -0.4863364 | -0.03537398 | -0.1738724
135499/113/B | 36 | lower | 20.58672 | -0.6609039 | 0.0976627 | 0.3700257 | -0.008906749 | -0.2021223
135499/113/B | 35 | upper | -0.07677482 | -0.3991264 | 0.05880667 | 0.3280824 | 0.004321635 | -0.007915678
135499/114/A | 7 | lower | 16.7011 | -1.068621 | 0.2348563 | -0.1356225 | 0.045011 | -0.9243759
135499/114/A | 18 | upper | -0.9125676 | -0.05484951 | 0.06947045 | -0.0303409 | -0.02703977 | -0.04275974
135499/114/B | 23 | lower | 3.141063 | -0.1008485 | 0.007714714 | -0.04835331 | -0.002211259 | -0.1436983
135499/114/B | 19 | upper | -6.015496 | -0.2955298 | 0.08873167 | 0.1152598 | -0.03311741 | -0.1246558

## Control limits

All controls accept zero. The last index identifies a limiting trial. A dash means no upper bound.

Galaxy/site/stream | Upper bound (map/trial) | Allows positive | Allows full
---|---|---|---
38709/86/A | <=2.000566 (38709/86/A/44) | yes | yes
38709/86/B | <=2.155136 (38709/86/B/44) | yes | yes
38709/167/A | <=8.729405 (38709/167/A/15) | yes | yes
38709/167/B | <=9.080113 (38709/167/B/14) | yes | yes
38709/210/A | <=0.8723017 (38709/210/A/6) | yes | no
38709/210/B | <=1.706573 (38709/210/B/19) | yes | yes
40818/147/A | <=0.9521393 (40818/147/A/17) | yes | no
40818/147/B | <=1.760922 (40818/147/B/12) | yes | yes
40818/162/A | <=1.159288 (40818/162/A/2) | yes | yes
40818/162/B | <=1.246405 (40818/162/B/36) | yes | yes
135499/113/A | <=3.024607 (135499/113/A/1) | yes | yes
135499/113/B | <=5.649874 (135499/113/B/35) | yes | yes
135499/114/A | <=1.161577 (135499/114/A/1) | yes | yes
135499/114/B | <=2.256704 (135499/114/B/5) | yes | yes
135499/199/A | <=20.70513 (135499/199/A/22) | yes | yes
135499/199/B | <=1.492726 (135499/199/B/44) | yes | yes
Total | — | 16/16 | 14/16
