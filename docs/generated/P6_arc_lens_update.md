# Why did the paired halo response change?

D-319 · [Archive](../../results/p6/s3_arc_lens_update_v1.json) · [Method](../research/P6_arc_fixed.md). Checked 32 patch fits against the direct solve at both masses. Below, add the lens direction to base or light. Report the smaller template at selected sites. Response is the injected score minus the paired control score.

Combined versus original on all controls, maximum across masses rose in 10/16 site-stream pairs.

Combined versus original on all controls, target loss rose in 9/16 site-stream pairs.

Combined versus original on all controls, mean variance rose in 16/16 site-stream pairs.

## Lens update by operation

Contributions are order averages. SD is uncertainty in the extra lens amplitude after the exterior fit, relative to its unit prior. Score arithmetic assumes fixed operators per exposure.

Galaxy | Site | Stream | Group | Starting arm | Shared / union donors | SD control | SD injected | Response before | Response after | Change | Mean | Template | Covariance
---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | 162 | A | repeat | base | 0 / 0 | +0.802253 | +0.779731 | -0.095238 | -0.161656 | -0.066419 | -0.034047 | +0.007541 | -0.039913
40818 | 162 | A | repeat | light | 0 / 0 | +0.825314 | +0.803325 | -0.066223 | -0.137401 | -0.071178 | -0.018199 | +0.004744 | -0.057723
40818 | 162 | B | repeat | base | 0 / 0 | +0.821205 | +0.812415 | -0.122064 | -0.178965 | -0.056901 | +0.007393 | +0.004018 | -0.068313
40818 | 162 | B | repeat | light | 0 / 0 | +0.843362 | +0.836314 | -0.130452 | -0.171149 | -0.040697 | +0.003740 | +0.003589 | -0.048025
135499 | 113 | A | near | base | 28 / 32 | +0.998965 | +0.998786 | +0.367844 | +0.367588 | -0.000256 | -0.000033 | -0.000019 | -0.000205
135499 | 113 | A | near | light | 28 / 32 | +0.999181 | +0.999018 | +0.293803 | +0.293632 | -0.000171 | +0.000037 | -0.000024 | -0.000185
135499 | 114 | A | near | base | 30 / 30 | +0.999148 | +0.999163 | +0.145790 | +0.145682 | -0.000108 | -0.000024 | -0.000005 | -0.000079
135499 | 114 | A | near | light | 30 / 30 | +0.999339 | +0.999348 | +0.114298 | +0.114245 | -0.000054 | -0.000016 | -0.000004 | -0.000034
135499 | 113 | B | near | base | 30 / 30 | +0.999277 | +0.999258 | +0.169714 | +0.169706 | -0.000008 | +0.000002 | -0.000004 | -0.000006
135499 | 113 | B | near | light | 30 / 30 | +0.999421 | +0.999408 | +0.153462 | +0.153451 | -0.000010 | +0.000005 | -0.000003 | -0.000012
135499 | 114 | B | near | base | 28 / 32 | +0.999201 | +0.999194 | +0.113030 | +0.113079 | +0.000049 | +0.000007 | -0.000001 | +0.000043
135499 | 114 | B | near | light | 28 / 32 | +0.999378 | +0.999372 | +0.114928 | +0.114964 | +0.000036 | +0.000003 | -0.000000 | +0.000033
38709 | 210 | A | near | base | 20 / 20 | +0.551494 | +0.558136 | +0.309419 | -0.153302 | -0.462722 | -0.132121 | -0.092982 | -0.237618
38709 | 210 | A | near | light | 20 / 20 | +0.557382 | +0.563894 | +0.329823 | -0.150302 | -0.480125 | -0.152267 | -0.093012 | -0.234846
38709 | 210 | B | near | base | 20 / 20 | +0.551756 | +0.549248 | +0.291541 | -0.094848 | -0.386389 | -0.204287 | -0.042439 | -0.139663
38709 | 210 | B | near | light | 20 / 20 | +0.558735 | +0.555804 | +0.374327 | +0.006886 | -0.367440 | -0.164306 | -0.046276 | -0.156858

## Lens update by simulated component

Signal before and after hold the injected operator fixed within each arm. The last four columns sum to the same total change above. Smooth and noise differences include the effect of different fits between exposures.

Galaxy | Site | Stream | Group | Starting arm | Signal before | Signal after | Smooth change | Signal change | Noise change | Cost change
---|---:|---|---|---|---:|---:|---:|---:|---:|---:
40818 | 162 | A | repeat | base | +0.044592 | +0.015291 | +0.001436 | -0.029301 | -0.044573 | +0.006019
40818 | 162 | A | repeat | light | +0.034259 | +0.008725 | -0.010574 | -0.025534 | -0.041343 | +0.006273
40818 | 162 | B | repeat | base | +0.040879 | +0.021476 | -0.043038 | -0.019403 | +0.001943 | +0.003596
40818 | 162 | B | repeat | light | +0.034078 | +0.018473 | -0.030168 | -0.015606 | +0.001720 | +0.003356
135499 | 113 | A | near | base | +0.169623 | +0.169567 | -0.000144 | -0.000056 | -0.000058 | +0.000001
135499 | 113 | A | near | light | +0.145730 | +0.145689 | -0.000067 | -0.000041 | -0.000066 | +0.000003
135499 | 114 | A | near | base | +0.110062 | +0.110012 | -0.000029 | -0.000051 | -0.000028 | +0.000001
135499 | 114 | A | near | light | +0.091880 | +0.091847 | +0.000001 | -0.000033 | -0.000022 | +0.000001
135499 | 113 | B | near | base | +0.166999 | +0.166964 | +0.000017 | -0.000035 | +0.000009 | +0.000001
135499 | 113 | B | near | light | +0.142155 | +0.142131 | +0.000007 | -0.000023 | +0.000005 | +0.000001
135499 | 114 | B | near | base | +0.087406 | +0.087375 | +0.000039 | -0.000031 | +0.000040 | +0.000001
135499 | 114 | B | near | light | +0.073836 | +0.073818 | +0.000026 | -0.000018 | +0.000027 | +0.000001
38709 | 210 | A | near | base | +0.425774 | -0.023032 | +0.058731 | -0.448807 | -0.069142 | -0.003504
38709 | 210 | A | near | light | +0.421245 | -0.012400 | +0.028620 | -0.433645 | -0.069177 | -0.005923
38709 | 210 | B | near | base | +0.402267 | -0.142137 | +0.128018 | -0.544404 | +0.020770 | +0.009228
38709 | 210 | B | near | light | +0.395798 | -0.135651 | +0.147770 | -0.531449 | +0.001636 | +0.014603

These are alternative decompositions of the same change. The rows share pixels and galaxies. No independent search or new threshold.
