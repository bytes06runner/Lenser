# D-394 · Fitting the halo strength on each trial

[Protocol](../research/P6_arc_source_alignment.md) · [Source maps](../../results/p6/s3_arc_source_design_v1.json) · [Unit bounds](P6_arc_source_terms.md) · [Separate exposures](P6_arc_template_strength.md)

Observed uses the mean image. Isolated retains only the simulation signal projection and template penalty at the noise-dependent fit. Maps reuse the same data. Wins require the unique nearest trial. Ties include any shared first place. Controls up compares matched maxima with their unit scores.

## Full family by site

Lower and upper bound the best nearest margin after profiling then blending with the supplied position. Shared lists fitted rivals ahead on every map. There is no search threshold or new detection count.

Site | Nearby | Map | Nearest | Unit wins | Fit wins | Fit ties | Controls up | Best single | Lower | Upper | Shared
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---
40818/147 | False | Observed | 3 | 0/128 | 0/128 | 0/128 | 128/128 | -0.06179002 | -0.06179002 | -0.06179002 | 40
40818/147 | False | Isolated | 3 | 0/128 | 0/128 | 0/128 | 128/128 | -0.01031349 | -0.01020412 | -0.01020412 | 1,2,7,8,9,13,14,15,20,21,22
40818/162 | False | Observed | 6 | 0/128 | 0/128 | 0/128 | 128/128 | -10.59162 | -10.59162 | -10.59162 | 0,4,5,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,33,34
40818/162 | False | Isolated | 6 | 0/128 | 0/128 | 0/128 | 128/128 | -1.253316e-05 | -1.177236e-05 | -1.177236e-05 | 28,29
135499/113 | True | Observed | 22 | 0/128 | 0/128 | 24/128 | 128/128 | 0 | 0 | 0 | none
135499/113 | True | Isolated | 22 | 128/128 | 128/128 | 0/128 | 128/128 | 0.02067157 | 0.02067157 | 0.02067157 | none
135499/114 | True | Observed | 30 | 0/128 | 0/128 | 0/128 | 128/128 | -6.136794 | -6.136794 | -6.136794 | 0,7,8,13,14,15,16,19,20,21,22,23,24,25
135499/114 | True | Isolated | 30 | 0/128 | 0/128 | 0/128 | 128/128 | -0.005502204 | -0.005502204 | -0.005502204 | 29
135499/199 | False | Observed | 33 | 0/128 | 0/128 | 0/128 | 128/128 | -2.179566 | -2.150176 | -2.150176 | 1,2,3,4,5,6,7,8,10,11,12,13,18,19,24,25,31
135499/199 | False | Isolated | 33 | 0/128 | 0/128 | 0/128 | 128/128 | -0.001574984 | -0.001574984 | -0.001574984 | 5,12
38709/86 | False | Observed | 1 | 8/128 | 0/128 | 128/128 | 128/128 | 0 | 0 | 0 | none
38709/86 | False | Isolated | 1 | 0/128 | 0/128 | 64/128 | 128/128 | 0 | 0.002976288 | 0.002976288 | none
38709/167 | False | Observed | 6 | 0/128 | 0/128 | 0/128 | 128/128 | -2.404565 | -2.404565 | -2.404565 | 44
38709/167 | False | Isolated | 6 | 0/128 | 0/128 | 0/128 | 128/128 | -0.08833718 | -0.08833718 | -0.08833718 | 29,30,31,32,35,36,37,38,39,42,43,44
38709/210 | True | Observed | 10 | 0/128 | 16/128 | 0/128 | 128/128 | 0.06274497 | 0.08482017 | 0.08482017 | none
38709/210 | True | Isolated | 10 | 112/128 | 128/128 | 0/128 | 128/128 | 0.09499685 | 0.09637987 | 0.09637987 | none

## Persistent rivals under isolated unit scores at nearby sites

Ranges over maps are nearest minus rival. Negative values favor the rival. The last column counts maps where the rival wins at every shared positive strength. Extrema can come from different maps.

Site | Nearest | Rival | Projection | Penalty | Unit margin | Fit margin | Every strength
--- | ---: | ---: | ---: | ---: | ---: | ---: | ---:
135499/114 | 30 | 29 | -0.01901468 to -0.01432405 | 0.003174484 to 0.01141948 | -0.01195598 to -0.006749357 | -0.01403654 to -0.005502204 | 0/128
