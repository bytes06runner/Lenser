# Lens correction with and without information from outside the disk

D-321 · [Archive](../../results/p6/s3_arc_evidence_v1.json) · [Design](../research/P6_arc_overlap.md). 32 existing exposure-patches. Each comparison uses the original target-only gradient baseline. Only gradient joint is eligible. Exterior alone has no target loss. Joint and conditional arms share the corresponding conditional no-halo predictive loss.

Light prior | Scoring | Lower recurring | Nearby responses preserved | Galaxy mean loss no higher | Galaxy-stream worst sampled no higher | Sites with higher control | Worst response change
---|---|---:|---:|---:|---:|---:|---:
gradient | base | 0/2 | 6/6 | 3/3 | 6/6 | 0/16 | +0.000000
gradient | lens | 2/2 | 1/6 | 3/3 | 2/6 | 8/16 | -0.462722
gradient | conditional | 2/2 | 1/6 | 3/3 | 2/6 | 8/16 | -0.557657
gradient | exterior | 2/2 | 1/6 | N/A | 6/6 | 4/16 | -0.240008
gradient | joint_base | 2/2 | 6/6 | 3/3 | 3/6 | 3/16 | +0.002958
gradient | joint_lens | 2/2 | 5/6 | 3/3 | 3/6 | 4/16 | -0.307090
gradient | joint | 2/2 | 4/6 | 3/3 | 3/6 | 4/16 | -0.185148
curvature | base | 2/2 | 3/6 | 1/3 | 4/6 | 9/16 | -0.074042
curvature | lens | 2/2 | 1/6 | 1/3 | 2/6 | 10/16 | -0.459721
curvature | conditional | 2/2 | 1/6 | 1/3 | 2/6 | 10/16 | -0.470721
curvature | exterior | 2/2 | 1/6 | N/A | 6/6 | 5/16 | -0.235750
curvature | joint_base | 2/2 | 5/6 | 1/3 | 2/6 | 9/16 | -0.020471
curvature | joint_lens | 2/2 | 4/6 | 1/3 | 2/6 | 11/16 | -0.243114
curvature | joint | 2/2 | 3/6 | 1/3 | 2/6 | 11/16 | -0.118761

## Primary screen — fail

Local score contrasts. Peak uses both template masses at one disk. Response uses the small injected score minus its matched control. Loss changes are per target pixel.

Galaxy | Site | Stream | Group | Peak old | Peak joint | Control old | Control joint | Injected old | Injected joint | Response old | Response joint | Δ loss
---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | 147 | A | other | +2.717798 | +1.978907 | +1.805482 | +1.451962 | +1.902914 | +1.569436 | +0.097432 | +0.117473 | +0.002793
40818 | 162 | A | repeat | +2.109548 | +1.235813 | +1.486479 | +0.970154 | +1.391241 | +0.836980 | -0.095238 | -0.133174 | -0.020069
40818 | 147 | B | other | +2.657963 | +1.355539 | +1.670923 | +1.023833 | +1.653304 | +1.137256 | -0.017619 | +0.113422 | -0.025228
40818 | 162 | B | repeat | +5.609552 | +4.453359 | +3.907645 | +3.253804 | +3.785581 | +3.059557 | -0.122064 | -0.194246 | -0.056840
135499 | 113 | A | near | +0.259198 | +0.170255 | +0.197671 | +0.170255 | +0.565515 | +0.665806 | +0.367844 | +0.495552 | +0.000008
135499 | 114 | A | near | -0.117432 | -0.243000 | -0.117432 | -0.243000 | +0.028358 | -0.063660 | +0.145790 | +0.179340 | +0.000010
135499 | 199 | A | other | -0.790490 | -0.868233 | -0.790490 | -0.868233 | -0.744888 | -0.829068 | +0.045602 | +0.039165 | -0.000043
135499 | 113 | B | near | -0.721202 | -0.847172 | -0.721202 | -0.847172 | -0.551488 | -0.610332 | +0.169714 | +0.236840 | -0.000000
135499 | 114 | B | near | -0.733815 | -0.967234 | -0.733815 | -0.967234 | -0.620785 | -0.851222 | +0.113030 | +0.116012 | -0.000041
135499 | 199 | B | other | +0.282699 | +0.447839 | +0.282699 | +0.447839 | +0.346671 | +0.516949 | +0.063972 | +0.069110 | -0.000019
38709 | 86 | A | other | +0.215499 | +0.102099 | +0.150337 | +0.102099 | +0.096980 | +0.246215 | -0.053357 | +0.144115 | -0.000076
38709 | 167 | A | other | +2.465305 | +2.965248 | +1.902733 | +2.171548 | +1.966055 | +2.046651 | +0.063323 | -0.124897 | +0.004985
38709 | 210 | A | near | -0.246212 | -0.654140 | -0.246212 | -0.654140 | +0.063208 | -0.529870 | +0.309419 | +0.124271 | +0.000075
38709 | 86 | B | other | +0.812364 | +1.310037 | +0.533306 | +0.823845 | +0.520984 | +0.708303 | -0.012322 | -0.115542 | -0.005758
38709 | 167 | B | other | -0.120606 | -0.125609 | -0.120606 | -0.125609 | -0.542652 | -0.405127 | -0.422046 | -0.279518 | +0.001496
38709 | 210 | B | near | +0.090722 | +0.832677 | +0.090722 | +0.832677 | +0.382263 | +0.940243 | +0.291541 | +0.107566 | -0.021005

Galaxy | Mean Δ loss | Worst control change A | Worst control change B
---|---:|---:|---:
40818 | -0.024836 | -0.738891 | -1.156193
135499 | -0.000014 | -0.088943 | +0.165140
38709 | -0.003381 | +0.499943 | +0.497674

No new calibration or blind search. Sites were selected on the same simulations. Maxima check possible harm on this list only. Local contrasts use different data masks across sites.
