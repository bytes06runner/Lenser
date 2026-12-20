# Use every eligible pixel in a single score

D-361 · [Archive](../../results/p6/s3_arc_eligible_v1.json) · [Method](../research/P6_arc_response.md)

Enlarged cubic screen **fail**. All control peaks checked. The remaining columns use only nearby injections. Fixed transfer is the signed signal term at the nearest trial. Paired transfer subtracts the control score there. The injected and control exposures are fit separately.

Enlarged cubic versus | Control no higher | Closer | Fixed preserved | Paired preserved
---|---:|---:|---:|---:
original | 5/16 | 2/6 | 6/6 | 5/6
cubic | 5/16 | 1/6 | 6/6 | 5/6
wide_original | 8/16 | 1/6 | 5/6 | 3/6

Method | Median distance (arcsec) | Nearest wins | Inside tolerance
---|---:|---:|---:
original | 0.275069 | 0/6 | 4/6
cubic | 0.256289 | 0/6 | 4/6
wide_original | 0.289669 | 0/6 | 3/6
wide_cubic | 0.282789 | 0/6 | 4/6

Median enlarged / target projected signal power ratio 7.94925. Power can only increase for nested pixels. This is not a detection gain.

Galaxy | Stream | Site | Method | Control | Distance (arcsec) | Fixed | Paired
---|---|---:|---|---:|---:|---:|---:
135499 | A | 113 | original | 0.154355 | 0.234272 | 0.0267276 | 0.0261995
135499 | A | 113 | cubic | 0.157056 | 0.234272 | 0.027564 | 0.0269938
135499 | A | 113 | wide_original | 0.994014 | 0.256006 | 0.265531 | 0.269373
135499 | A | 113 | wide_cubic | 0.960548 | 0.256006 | 0.278523 | 0.270155
135499 | A | 114 | original | 1.13671 | 0.304233 | 0.0285699 | -0.179442
135499 | A | 114 | cubic | 1.20605 | 0.304233 | 0.0306255 | -0.169028
135499 | A | 114 | wide_original | 2.56166 | 0.275875 | 0.190662 | -0.307739
135499 | A | 114 | wide_cubic | 2.94973 | 0.275875 | 0.202941 | -0.388875
135499 | B | 113 | original | 0.140103 | 0.274264 | 0.0284596 | -0.0355551
135499 | B | 113 | cubic | 0.135071 | 0.274264 | 0.0294385 | -0.0288461
135499 | B | 113 | wide_original | 0.47946 | 0.303464 | 0.24023 | 0.307069
135499 | B | 113 | wide_cubic | 0.532173 | 0.289703 | 0.243844 | 0.26287
135499 | B | 114 | original | 0.4628 | 0.275875 | 0.0260952 | 0.0645556
135499 | B | 114 | cubic | 0.479997 | 0.238314 | 0.0271611 | 0.0592744
135499 | B | 114 | wide_original | 1.55459 | 0.238314 | 0.189003 | 0.153659
135499 | B | 114 | wide_cubic | 1.71897 | 0.238314 | 0.201608 | 0.292737
38709 | A | 210 | original | 0.669547 | 0.304202 | 0.527369 | 0.147582
38709 | A | 210 | cubic | 0.687481 | 0.304202 | 0.528218 | 0.148689
38709 | A | 210 | wide_original | -0.454868 | 0.304202 | 2.44222 | 1.91256
38709 | A | 210 | wide_cubic | 0.185989 | 0.304202 | 2.45764 | 1.69764
38709 | B | 210 | original | 0.243262 | 0.12822 | 0.530638 | 0.45657
38709 | B | 210 | cubic | 0.190391 | 0.12822 | 0.532184 | 0.519906
38709 | B | 210 | wide_original | 4.33287 | 0.411965 | 2.82041 | 1.01861
38709 | B | 210 | wide_cubic | 3.46847 | 0.411965 | 2.72163 | 1.27187
