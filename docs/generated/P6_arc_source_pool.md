# D-391 · Pooling the precision of paired reconstructions

[Protocol](../research/P6_arc_source_pool.md) · [Scores](../../results/p6/s3_arc_anchor_effects_v1.json) · [Earlier mean-image comparison](P6_arc_paired_regions.md)

Development screen **fail**. Both starts reuse the same mean measurements. Radius 0.3 arcsec. All control peaks are checked. Other counts use nearby injections only. Rank is best at one. This is a local ranking check without an alarm test.

Nearest base | Nearest pool | Inside base | Inside pool | Lost inside | Raised controls | Weaker direct | Weaker paired
---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
0/6 | 0/6 | 3/6 | 5/6 | 0/6 | 5/16 | 3/6 | 1/6

## All paired views

Base uses the starting fit. Pool gives equal weight to both complete precision matrices. The last columns are pool minus base at the nearest trial for the injected term and injected score minus separately fitted control score. Control change uses moving maxima.

Site | Near | Start | Nearest | Base peak | Pool peak | Base rank | Pool rank | Base arcsec | Pool arcsec | Control change | Direct change | Paired change
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | A | 3 | 30 | 40 | 35 | 36 | 0.6284623 | 0.787756 | -1.460303 | 0.01921114 | 0.1707616
40818/147 | False | B | 3 | 40 | 40 | 35 | 34 | 0.787756 | 0.787756 | 2.807563 | -0.007557651 | -0.7781929
40818/162 | False | A | 6 | 17 | 17 | 35 | 31 | 1.918973 | 1.918973 | -0.3456326 | -0.003348015 | 0.01210771
40818/162 | False | B | 6 | 10 | 17 | 29 | 30 | 1.916217 | 1.918973 | 0.2043022 | -0.004634542 | -0.1008535
135499/113 | True | A | 22 | 14 | 13 | 7 | 18 | 0.1431629 | 0.2111319 | 0.6323287 | -0.01572841 | 0.1538726
135499/113 | True | B | 22 | 13 | 13 | 40 | 25 | 0.2111319 | 0.2111319 | -0.3959187 | 0.01761743 | 0.07077052
135499/114 | True | A | 30 | 14 | 14 | 21 | 26 | 0.2758747 | 0.2758747 | -0.4065323 | 0.01089982 | 0.1865194
135499/114 | True | B | 30 | 20 | 14 | 27 | 25 | 0.3147551 | 0.2758747 | 0.5099166 | -0.01006325 | -0.4285515
135499/199 | False | A | 33 | 1 | 1 | 38 | 37 | 1.844871 | 1.844871 | -0.006554421 | -0.004159541 | -0.03961966
135499/199 | False | B | 33 | 1 | 1 | 31 | 31 | 1.844871 | 1.844871 | 0.0417818 | 0.005315218 | 0.001094984
38709/86 | False | A | 1 | 5 | 5 | 5 | 5 | 1.277774 | 1.277774 | -0.1104699 | 0.1298116 | 0.8144422
38709/86 | False | B | 1 | 5 | 5 | 4 | 7 | 1.277774 | 1.277774 | -0.2049442 | 0.03860688 | 0.2592841
38709/167 | False | A | 6 | 43 | 44 | 36 | 34 | 2.425351 | 2.485033 | -0.150673 | -0.05492663 | 0.1962972
38709/167 | False | B | 6 | 44 | 44 | 32 | 34 | 2.485033 | 2.485033 | -0.6885107 | 0.04489807 | 0.4011333
38709/210 | True | A | 10 | 21 | 15 | 26 | 19 | 0.3042021 | 0.1948136 | -0.149731 | -0.2524801 | 0.5993415
38709/210 | True | B | 10 | 44 | 44 | 38 | 35 | 0.4119651 | 0.4119651 | -2.75996 | 0.3537423 | 0.5728407

## Simulation-only upper limit over convex blends

Best possible minimum margin of the nearest trial against every rival, separately for each nearby view. Negative rules out a win. A shared rival beats it at both endpoints and throughout. Numerical tolerance 1e-07. No fitted weight is used.

Site | Start | Best margin | Unique nearest possible | Shared rivals
--- | --- | ---: | --- | ---:
135499/113 | A | -0.1530199 | no | 5
135499/113 | B | -0.2426945 | no | 5
135499/114 | A | -1.306423 | no | 20
135499/114 | B | -1.164607 | no | 18
38709/210 | A | -0.2629243 | no | 1
38709/210 | B | -2.309568 | no | 24
