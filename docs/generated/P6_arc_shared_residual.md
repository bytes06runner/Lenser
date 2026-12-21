# D-403 · Do the reconstruction errors coincide?

[Plan](../research/P6_arc_shared_residual.md) · [Replay](../../results/p6/s3_arc_shared_residual_v1.json) · [Measured maps](P6_arc_source_cubic.md) · [Warning](P6_arc_exterior_warning.md)

Previously selected development disks. Each basis compares its signed predictor with the same positive cubic refit. The measured projection is z, the disagreement is b and the refit residual is r = z − b. All use the same weights within a basis. No detector score was changed.


## Controls without added halos

The first columns cover all disks. Pixel cosine uses only defined values. Order is signed rank concordance over smooth trial pairs. Remaining columns condition on unique positive measured peaks. The shared smooth peak column requires the original trial to lead uniquely and positively in both smooth maps after excluding direct noise.

Basis | Pixel cosine positive | Undefined | Order positive | Both smooth positive at peak | Shared smooth peak | r positive at peak | Same unique positive r peak
--- | --- | --- | --- | --- | --- | --- | ---
Native | 8/8 | 0 | 8/8 | 7/7 | 4/7 | 7/7 | 5/7
Cubic | 8/8 | 0 | 8/8 | 7/7 | 3/7 | 7/7 | 5/7

Among controls with the same unique positive measured peak in both bases, both keep that trial as the unique positive r peak on 2/4 disks.


## Light errors and direct noise at measured control peaks

G and N are the signed predictor’s smooth and noise terms. g and n are the positive refit’s smooth and held noise terms. All are signed projections. G − b mixes smooth error with exterior noise. Leader indices require positive projections. Ties list all indices. A disk without a positive peak has no peak terms.

Site | Basis | Cosine | Order | z peak | G peak | g peak | r peak | G | N | b | G − b | g | n
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | Native | 0.9834699 | 0.9959596 | 1 | 1 | 1 | 1 | 1.041768 | 1.088169 | 0.3323496 | 0.7094181 | 0.9920445 | 0.8055428
40818/147 | Cubic | 0.9880396 | 0.9878788 | 13 | 13 | 13 | 13 | 4.840587 | 0.9952953 | 0.448577 | 4.39201 | 4.810993 | 0.5763116
40818/162 | Native | 0.9801581 | 0.9878788 | 18 | 11 | 11 | 17 | 9.767013 | 0.6361013 | 0.1301135 | 9.6369 | 9.520632 | 0.7523685
40818/162 | Cubic | 0.9788146 | 0.989899 | 18 | 11 | 11 | 18 | 12.31679 | 0.6621174 | 0.1951296 | 12.12166 | 12.05257 | 0.7312087
135499/113 | Native | 0.9818207 | 0.9010101 | 6 | 6 | 6 | 6 | 0.9527365 | 0.8245963 | 0.1412721 | 0.8114643 | 1.095068 | 0.5409925
135499/113 | Cubic | 0.9839073 | 0.8363636 | 6 | 6 | 6 | 6 | 0.7185725 | 0.9729353 | 0.08438509 | 0.6341874 | 0.8640164 | 0.7431063
135499/114 | Native | 0.9471824 | 0.9535354 | 15 | 14 | 14 | 15 | 4.211914 | 1.061357 | 0.2037753 | 4.008138 | 4.361041 | 0.7084545
135499/114 | Cubic | 0.9383769 | 0.9393939 | 15 | 21 | 15 | 21 | 3.631021 | 1.246384 | 0.156033 | 3.474988 | 3.823086 | 0.898286
135499/199 | Native | 0.9962228 | 0.9454545 | 5 | 5 | 5 | 5 | 2.878401 | 0.03370999 | 0.08129523 | 2.797105 | 2.582126 | 0.2486893
135499/199 | Cubic | 0.9952126 | 0.8848485 | 5 | 5 | 12 | 5 | 2.53935 | 0.01559065 | 0.2511173 | 2.288233 | 2.147931 | 0.155892
38709/86 | Native | 0.9924979 | 0.989899 | none | none | none | none | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Cubic | 0.9947199 | 0.9757576 | none | none | none | none | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | Native | 0.9960749 | 0.9818182 | 44 | 44 | 44 | 44 | 3.466109 | 0.363611 | 0.05155339 | 3.414556 | 3.571271 | 0.2068962
38709/167 | Cubic | 0.9972021 | 0.9777778 | 43 | 43 | 43 | 43 | 2.696525 | 0.4845943 | -0.4558337 | 3.152359 | 3.288076 | 0.3488776
38709/210 | Native | 0.8861393 | 0.9272727 | 38 | 37 | 37 | 22 | 0.8577302 | 0.05467071 | 0.5561193 | 0.3016109 | 0.5596774 | -0.2033958
38709/210 | Cubic | 0.7871874 | 0.9171717 | 37 | 43 | 43 | 44 | 0.3443755 | -0.08154172 | -0.1545803 | 0.4989558 | 0.6376201 | -0.220206

## Common smooth target at frozen observed predictions

Additional check. Both predictions use measured exterior counts. Subtract only held noise from the control projections. External noise can still affect both predictions. Compare the full ordering and each measured peak.

Site | Basis | Order | z peak | Signed at peak | Refit at peak | Signed leader | Refit leader
--- | --- | --- | --- | --- | --- | --- | ---
40818/147 | Native | 0.9939394 | 1 | 1.324394 | 0.9920445 | 1 | 1
40818/147 | Cubic | 0.9858586 | 13 | 5.25957 | 4.810993 | 13 | 13
40818/162 | Native | 0.9919192 | 18 | 9.650746 | 9.520632 | 11 | 11
40818/162 | Cubic | 0.9939394 | 18 | 12.2477 | 12.05257 | 11 | 11
135499/113 | Native | 0.9616162 | 6 | 1.23634 | 1.095068 | 6 | 6
135499/113 | Cubic | 0.9515152 | 6 | 0.9484015 | 0.8640164 | 6 | 6
135499/114 | Native | 0.9535354 | 15 | 4.564816 | 4.361041 | 14 | 14
135499/114 | Cubic | 0.9151515 | 15 | 3.979119 | 3.823086 | 15 | 15
135499/199 | Native | 0.9656566 | 5 | 2.663421 | 2.582126 | 5 | 5
135499/199 | Cubic | 0.9636364 | 5 | 2.399049 | 2.147931 | 12 | 12
38709/86 | Native | 0.9919192 | none | N/A | N/A | none | none
38709/86 | Cubic | 0.9757576 | none | N/A | N/A | none | none
38709/167 | Native | 0.9777778 | 44 | 3.622824 | 3.571271 | 44 | 44
38709/167 | Cubic | 0.9777778 | 43 | 2.832242 | 3.288076 | 43 | 43
38709/210 | Native | 0.9717172 | 38 | 1.115797 | 0.5596774 | 37 | 37
38709/210 | Cubic | 0.9656566 | 37 | 0.4830398 | 0.6376201 | 43 | 43

Basis | Order positive | Both positive at peak | Same original unique positive peak
--- | --- | --- | ---
Native | 8/8 | 7/7 | 4/7
Cubic | 8/8 | 7/7 | 4/7

## Do the predictions point to the same location?

Descriptive follow-up for controls with a unique positive measured peak in each basis. Remove direct held noise, keep both observed exterior fits and let the winner move. Agreement requires a unique positive leader for each prediction. The final row compares the signed Native and Cubic predictors across bases. They use different weights.

Comparison | Same leader | Same leader away from both measured peaks
--- | --- | ---
Native vs refit | 7/7 | 3/7
Cubic vs refit | 7/7 | 3/7
Native vs Cubic | 2/7 | 1/7

## Target versus competitor

Target is the measured positive control peak or the nearest injected trial. Fixed r gap uses the strongest r among the original top non-target rivals. Free r gap allows any rival. A positive gap alone does not require a positive target.

Site | Basis | Scene | Target | z rival | r rival | z gap | Fixed r gap | Free r gap | z at target | r at target
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | Native | control | 1 | 6 | 6 | 0.2775841 | 0.3429658 | 0.3429658 | 2.129937 | 1.797587
40818/147 | Cubic | control | 13 | 1 | 1 | 0.1154761 | 0.1131498 | 0.1131498 | 5.835882 | 5.387305
40818/147 | Native | injected | 3 | 40 | 40 | -6.157081 | -6.136278 | -6.136278 | -1.878559 | -1.796757
40818/147 | Cubic | injected | 3 | 33 | 33 | -8.353931 | -8.463415 | -8.463415 | 0.3568251 | 0.2755407
40818/162 | Native | control | 18 | 17 | 17 | 1.499061e-05 | -0.01069278 | -0.01069278 | 10.40311 | 10.273
40818/162 | Cubic | control | 18 | 11 | 11 | 0.08591788 | 0.1284165 | 0.1284165 | 12.97891 | 12.78378
40818/162 | Native | injected | 6 | 11 | 11 | -9.533558 | -9.597035 | -9.597035 | 0.3592688 | 0.1936306
40818/162 | Cubic | injected | 6 | 11 | 18 | -12.17724 | -12.21078 | -12.22507 | 0.6054128 | 0.3742657
135499/113 | Native | control | 6 | 13 | 13 | 0.2783547 | 0.3121008 | 0.3121008 | 1.777333 | 1.636061
135499/113 | Cubic | control | 6 | 13 | 13 | 0.1050936 | 0.1992785 | 0.1992785 | 1.691508 | 1.607123
135499/113 | Native | injected | 22 | 13 | 13 | -1.001554 | -0.8876472 | -0.8876472 | 0.03311173 | -0.07192109
135499/113 | Cubic | injected | 22 | 13 | 13 | -0.9713485 | -0.8713192 | -0.8713192 | 0.1898912 | -0.001720957
135499/114 | Native | control | 15 | 14 | 14 | 0.1006351 | 0.0859004 | 0.0859004 | 5.27327 | 5.069495
135499/114 | Cubic | control | 15 | 21 | 21 | 0.001112842 | -0.007895927 | -0.007895927 | 4.877405 | 4.721372
135499/114 | Native | injected | 30 | 14 | 14 | -2.953517 | -3.087218 | -3.087218 | 2.5107 | 2.389528
135499/114 | Cubic | injected | 30 | 21 | 14 | -2.211781 | -2.208788 | -2.245768 | 2.413534 | 2.357098
135499/199 | Native | control | 5 | 1 | 1 | 0.4645656 | 0.4179791 | 0.4179791 | 2.912111 | 2.830815
135499/199 | Cubic | control | 5 | 12 | 12 | 0.3522009 | 0.3172314 | 0.3172314 | 2.554941 | 2.303823
135499/199 | Native | injected | 33 | 5 | 5 | -2.662181 | -2.643293 | -2.643293 | 0.4220968 | 0.4627757
135499/199 | Cubic | injected | 33 | 5 | 5 | -2.399944 | -2.277383 | -2.277383 | 0.298793 | 0.1898188
38709/86 | Native | control | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Cubic | control | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Native | injected | 1 | 6 | 6 | 0.601262 | 0.6046288 | 0.6046288 | -17.59073 | -17.6272
38709/86 | Cubic | injected | 1 | 6 | 6 | -1.576726 | -1.487121 | -1.487121 | -25.84417 | -25.76556
38709/167 | Native | control | 44 | 43 | 43 | 0.9048417 | 0.6378812 | 0.6378812 | 3.82972 | 3.778167
38709/167 | Cubic | control | 43 | 44 | 44 | 0.5979118 | 0.7482862 | 0.7482862 | 3.181119 | 3.636953
38709/167 | Native | injected | 6 | 44 | 44 | -30.62253 | -30.81332 | -30.81332 | -26.98388 | -27.15152
38709/167 | Cubic | injected | 6 | 43 | 43 | -32.80541 | -33.2702 | -33.2702 | -29.56089 | -29.49516
38709/210 | Native | control | 38 | 37 | 22 | 0.2335957 | 0.2185944 | -0.08422449 | 0.9124009 | 0.3562816
38709/210 | Cubic | control | 37 | 44 | 44 | 0.108498 | -0.09392372 | -0.09392372 | 0.2628338 | 0.417414
38709/210 | Native | injected | 10 | 22 | 22 | -1.438621 | -0.8387578 | -0.8387578 | -0.8350172 | -0.7480104
38709/210 | Cubic | injected | 10 | 44 | 44 | -1.318284 | -1.43568 | -1.43568 | -1.107205 | -0.8395069

## Paired change at the nearest injected trial

Injection minus matched control. The direct held signal is s. Changes include refitting and reweighting. Nearby is the inherited disk classification.

Site | Nearby | Basis | Trial | Δz | Δb | Δr | Δg | Δs | Δn
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | Native | 3 | 0.8706156 | -0.2250516 | 1.095667 | 0.8852364 | 0.312239 | -0.1018081
40818/147 | False | Cubic | 3 | -0.2121159 | -0.4573975 | 0.2452815 | 0.039396 | 0.3062331 | -0.1003475
40818/162 | False | Native | 6 | 0.3115519 | 0.08489799 | 0.2266539 | 0.3460949 | -0.07892898 | -0.04051203
40818/162 | False | Cubic | 6 | -0.05955202 | 0.002207551 | -0.06175957 | 0.01501726 | -0.0764035 | -0.0003733236
135499/113 | True | Native | 22 | 0.5548598 | 0.01607512 | 0.5387846 | 0.09105533 | 0.4962113 | -0.04848199
135499/113 | True | Cubic | 22 | 0.5994786 | 0.02744457 | 0.5720341 | 0.04006936 | 0.5319415 | 2.323529e-05
135499/114 | True | Native | 30 | -0.362648 | 0.03331368 | -0.3959617 | -0.8925236 | 0.4464146 | 0.05014734
135499/114 | True | Cubic | 30 | -0.573251 | 0.1441567 | -0.7174077 | -1.197211 | 0.4719828 | 0.007820576
135499/199 | False | Native | 33 | 0.06769553 | -0.04344439 | 0.1111399 | 0.002513412 | 0.1171923 | -0.008565808
135499/199 | False | Cubic | 33 | 0.0829294 | -0.002573163 | 0.08550257 | -0.05116841 | 0.1516814 | -0.01501046
38709/86 | False | Native | 1 | -1.310067 | 0.2068237 | -1.516891 | -1.712199 | 0.07804869 | 0.1172595
38709/86 | False | Cubic | 1 | -1.054331 | 0.04864968 | -1.10298 | -1.274863 | 0.09733922 | 0.07454355
38709/167 | False | Native | 6 | -1.689838 | -0.00575584 | -1.684082 | -1.49646 | -0.1217966 | -0.06582574
38709/167 | False | Cubic | 6 | -1.894071 | 0.02933952 | -1.923411 | -1.697313 | -0.1729029 | -0.05319535
38709/210 | True | Native | 10 | 1.016526 | 0.346086 | 0.6704399 | -0.7779483 | 1.531743 | -0.08335522
38709/210 | True | Cubic | 10 | 1.539613 | -0.01833516 | 1.557948 | -0.2969471 | 1.842918 | 0.01197728

## Signal safeguards

The nearest trial must lead uniquely and positively to count as a win. These are component checks on reused simulations, not independent detection rates.

Basis | Disks | Positive Δz | Positive Δr | Δr below Δz | Nearest wins z | Nearest wins r
--- | --- | --- | --- | --- | --- | ---
Native | All | 5/8 | 5/8 | 5/8 | 0/8 | 0/8
Native | Nearby | 2/3 | 2/3 | 3/3 | 0/3 | 0/3
Cubic | All | 3/8 | 4/8 | 5/8 | 0/8 | 0/8
Cubic | Nearby | 2/3 | 2/3 | 2/3 | 0/3 | 0/3
