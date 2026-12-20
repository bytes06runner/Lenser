# Nearby positions on the same target pixels

D-322 · [Archive](../../results/p6/s3_arc_neighborhood_v1.json) · [Method](../research/P6_arc_overlap.md). 32 previously examined exposure-patches. Compare a uniform discrete average of local likelihood ratios to the original single-centre, target-only score. The joint arms include the exterior. Only joint_base is eligible. Its null prediction is unchanged.

Arm | Recurring lower | Nearby responses preserved | Nearby injected score preserved | Galaxy loss no higher | Worst sampled control no higher | Sampled controls higher
---|---:|---:|---:|---:|---:|---:
base | 2/2 | 0/6 | 2/6 | 3/3 | 6/6 | 5/16
joint | 2/2 | 0/6 | 2/6 | 3/3 | 5/6 | 5/16
joint_base | 2/2 | 1/6 | 2/6 | 3/3 | 5/6 | 5/16

## Primary screen — fail

Peak is the larger of the two control mass scores. Other scores use only the small template. Response is the change between paired images. The locations overlap and share data.

Galaxy | Site | Stream | Group | Bank size | Peak old | Peak new | Control old | Control new | Injected old | Injected new | Response old | Response new
---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | 147 | A | other | 11 | +2.717798 | +1.364929 | +1.805482 | +0.863125 | +1.902914 | +0.949862 | +0.097432 | +0.086737
40818 | 162 | A | repeat | 11 | +2.109548 | +0.756344 | +1.486479 | +0.554653 | +1.391241 | +0.511234 | -0.095238 | -0.043419
40818 | 147 | B | other | 11 | +2.657963 | +1.410387 | +1.670923 | +0.976162 | +1.653304 | +1.084136 | -0.017619 | +0.107974
40818 | 162 | B | repeat | 11 | +5.609552 | +3.324897 | +3.907645 | +2.044730 | +3.785581 | +1.950479 | -0.122064 | -0.094251
135499 | 113 | A | near | 14 | +0.259198 | +0.091061 | +0.197671 | +0.091061 | +0.565515 | +0.397273 | +0.367844 | +0.306212
135499 | 114 | A | near | 14 | -0.117432 | -0.209664 | -0.117432 | -0.209664 | +0.028358 | -0.106029 | +0.145790 | +0.103635
135499 | 199 | A | other | 11 | -0.790490 | -0.539494 | -0.790490 | -0.539494 | -0.744888 | -0.517902 | +0.045602 | +0.021592
135499 | 113 | B | near | 14 | -0.721202 | -0.334540 | -0.721202 | -0.334540 | -0.551488 | -0.222789 | +0.169714 | +0.111750
135499 | 114 | B | near | 14 | -0.733815 | -0.417391 | -0.733815 | -0.417391 | -0.620785 | -0.398453 | +0.113030 | +0.018938
135499 | 199 | B | other | 11 | +0.282699 | +0.106850 | +0.282699 | +0.106850 | +0.346671 | +0.152613 | +0.063972 | +0.045763
38709 | 86 | A | other | 11 | +0.215499 | -0.036456 | +0.150337 | -0.036456 | +0.096980 | +0.135231 | -0.053357 | +0.171687
38709 | 167 | A | other | 11 | +2.465305 | +1.845074 | +1.902733 | +1.348584 | +1.966055 | +1.175749 | +0.063323 | -0.172834
38709 | 210 | A | near | 11 | -0.246212 | -1.140441 | -0.246212 | -1.140441 | +0.063208 | -0.936433 | +0.309419 | +0.204008
38709 | 86 | B | other | 11 | +0.812364 | +0.886130 | +0.533306 | +0.573417 | +0.520984 | +0.420589 | -0.012322 | -0.152827
38709 | 167 | B | other | 11 | -0.120606 | +0.275313 | -0.120606 | +0.275313 | -0.542652 | +0.157960 | -0.422046 | -0.117353
38709 | 210 | B | near | 11 | +0.090722 | -1.763475 | +0.090722 | -1.763475 | +0.382263 | -1.262700 | +0.291541 | +0.500776

Each site has its own exterior and target. No common search statistic or calibrated alarm rate.
