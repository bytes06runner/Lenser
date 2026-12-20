# What changed when we added the two side fits?

D-316 · [Mixture](P6_arc_partner_side.md) · [Paired scores](P6_arc_partner_side_scores.md). Exterior compares the mixture and centre before partner updates. Update compares the effect of adding high-overlap partners to the mixture with the effect of adding them to the centre. Their sum is the total change. Negative loss changes favour the mixture. Each site has equal weight within a row.

COSMOS | Scene | Stream | Sites | Exterior | Update | Total loss change
---|---|---|---:|---:|---:|---:
40818 | control | A | 2 | -0.135553 | -0.002685 | -0.138239
40818 | control | B | 2 | -0.133225 | +0.032417 | -0.100808
40818 | small | A | 2 | -0.141581 | -0.008080 | -0.149661
40818 | small | B | 2 | -0.135360 | +0.030388 | -0.104973
135499 | control | A | 3 | -0.177158 | +0.088457 | -0.088701
135499 | control | B | 3 | -0.157084 | +0.067823 | -0.089260
135499 | small | A | 3 | -0.179501 | +0.081794 | -0.097707
135499 | small | B | 3 | -0.147745 | +0.075230 | -0.072515
38709 | control | A | 3 | -0.249918 | +0.117779 | -0.132139
38709 | control | B | 3 | -0.299425 | +0.128629 | -0.170797
38709 | small | A | 3 | -0.246324 | +0.116113 | -0.130211
38709 | small | B | 3 | -0.293753 | +0.121432 | -0.172321

Fixed sites within 0.3″ of an injection or recurrent on controls. Control columns explain changes in the no-halo score. Response columns explain changes in the injection minus paired control score, with both images refitted.

COSMOS | Site | Stream | Near | Recurrent | Mass | Control exterior | Control update | Control total | Response exterior | Response update | Response total
---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:
38709 | 210 | A | True | False | 1e+09 | -1.879118 | -0.152351 | -2.031469 | +0.303588 | -0.939343 | -0.635754
38709 | 210 | A | True | False | 5e+08 | -1.346740 | -0.257204 | -1.603944 | +0.079129 | -0.341588 | -0.262459
38709 | 210 | B | True | False | 1e+09 | +1.426367 | -1.063432 | +0.362936 | -0.134513 | -0.075717 | -0.210230
38709 | 210 | B | True | False | 5e+08 | +0.858612 | -0.717836 | +0.140776 | -0.085368 | -0.047589 | -0.132957
40818 | 162 | A | False | True | 1e+09 | +0.032781 | +0.000000 | +0.032781 | -0.000719 | +0.000000 | -0.000719
40818 | 162 | A | False | True | 5e+08 | +0.024140 | +0.000000 | +0.024140 | -0.002563 | +0.000000 | -0.002563
40818 | 162 | B | False | True | 1e+09 | +0.439779 | +0.000000 | +0.439779 | -0.203531 | +0.000000 | -0.203531
40818 | 162 | B | False | True | 5e+08 | +0.213912 | +0.000000 | +0.213912 | -0.056835 | +0.000000 | -0.056835
135499 | 113 | A | True | False | 1e+09 | -0.403815 | -0.196929 | -0.600744 | +0.316520 | -0.414066 | -0.097546
135499 | 113 | A | True | False | 5e+08 | -0.149268 | -0.152461 | -0.301729 | +0.212700 | -0.265200 | -0.052500
135499 | 113 | B | True | False | 1e+09 | +0.578337 | +0.072047 | +0.650384 | +0.341887 | -0.146205 | +0.195683
135499 | 113 | B | True | False | 5e+08 | +0.444961 | +0.028888 | +0.473849 | +0.208887 | -0.097029 | +0.111857
135499 | 114 | A | True | False | 1e+09 | +0.438749 | +0.195891 | +0.634641 | +0.217309 | -0.076558 | +0.140751
135499 | 114 | A | True | False | 5e+08 | +0.315954 | +0.132502 | +0.448456 | +0.129923 | -0.054595 | +0.075328
135499 | 114 | B | True | False | 1e+09 | +0.359121 | +0.991479 | +1.350600 | -0.004896 | +0.021054 | +0.016158
135499 | 114 | B | True | False | 5e+08 | +0.226192 | +0.656111 | +0.882302 | -0.009970 | +0.019791 | +0.009821

This decomposition includes mixture reweighting. The components depend on each other. Reused sites with changing donor availability. No blind localization or detection estimate.
