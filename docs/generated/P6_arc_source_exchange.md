# D-395 · Do the same sites win after exchanging exposures?

[Plan](../research/P6_arc_source_exchange.md) · [Fitted strengths](P6_arc_source_alignment.md) · [Archive](../../results/p6/s3_arc_source_design_v1.json)

Each pair exchanges the exposure used for every fitted component. Both orders use the same measured mean. A win requires a unique nearest point. A clear win also beats zero and the matching no-halo maximum under that same rule. The control is used only for evaluation. Counts reuse the same pixels.

## Individual fits and exchange pairs

Site | Nearby | Wins | Clear | Either wins | Both win | Both clear | Native wins | Native clear
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
40818/162 | False | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
135499/113 | True | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
135499/114 | True | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
135499/199 | False | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
38709/86 | False | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
38709/167 | False | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 | 0/2 | 0/2
38709/210 | True | 16/128 | 16/128 | 16/64 | 0/64 | 0/64 | 0/2 | 0/2

## Symmetric rules

Unit averages original scores. Separate averages fitted scores. Common fits one strength to the average quadratic at each trial. Native pairs use internally consistent fits. All pairs include the native pair. Gap equals nearest injected score minus control maximum.

Site | Nearby | Rule | Wins | Clear | Native win | Native clear | Native gap | Best gap across all pairs
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Unit | 0/64 | 0/64 | False | False | -3.397267 | -1.114435
40818/147 | False | Separate | 0/64 | 0/64 | False | False | -15.62233 | -0.2316272
40818/147 | False | Common | 0/64 | 0/64 | False | False | -2.268316 | 0
40818/162 | False | Unit | 0/64 | 0/64 | False | False | -2.393957 | -2.356405
40818/162 | False | Separate | 0/64 | 0/64 | False | False | -55.36183 | -44.53405
40818/162 | False | Common | 0/64 | 0/64 | False | False | -54.04786 | -42.3003
135499/113 | True | Unit | 0/64 | 0/64 | False | False | -0.8670758 | -0.664227
135499/113 | True | Separate | 0/64 | 0/64 | False | False | -1.019708 | -0.8216891
135499/113 | True | Common | 0/64 | 0/64 | False | False | -1.578908 | -1.193779
135499/114 | True | Unit | 0/64 | 0/64 | False | False | -1.565891 | -1.455256
135499/114 | True | Separate | 0/64 | 0/64 | False | False | -11.59134 | -9.142959
135499/114 | True | Common | 0/64 | 0/64 | False | False | -10.75188 | -9.032805
135499/199 | False | Unit | 0/64 | 0/64 | False | False | -1.215135 | -1.178002
135499/199 | False | Separate | 0/64 | 0/64 | False | False | -4.162627 | -3.755768
135499/199 | False | Common | 0/64 | 0/64 | False | False | -4.151111 | -3.483446
38709/86 | False | Unit | 0/64 | 0/64 | False | False | -0.9985303 | -0.3115754
38709/86 | False | Separate | 0/64 | 0/64 | False | False | 0 | 0
38709/86 | False | Common | 0/64 | 0/64 | False | False | 0 | 0
38709/167 | False | Unit | 0/64 | 0/64 | False | False | -31.06175 | -29.42767
38709/167 | False | Separate | 0/64 | 0/64 | False | False | -7.970372 | -5.511818
38709/167 | False | Common | 0/64 | 0/64 | False | False | -7.333378 | -4.930138
38709/210 | True | Unit | 0/64 | 0/64 | False | False | -2.759703 | 0.2674593
38709/210 | True | Separate | 0/64 | 0/64 | False | False | -2.228119 | -0.1263459
38709/210 | True | Common | 16/64 | 4/64 | False | False | -0.4162377 | 0.07811604

## Individual winning maps on nearby sites

Keys give the exposure for predictor O, template T, measurement variance M, source geometry G, peak p, exterior precision W and lens covariance L. The last column lists single changes that preserve a nearest win at this site.

Site | OTMGpWL | Control gap | Winning flips
--- | --- | ---: | ---
38709/210 | AAAAAAB | 0.09930144 | T,M,p,W
38709/210 | AAAAABB | 0.1001151 | T,M,p,W
38709/210 | AAAABAB | 0.1004165 | T,M,p,W
38709/210 | AAAABBB | 0.1012379 | T,M,p,W
38709/210 | AABAAAB | 0.03138489 | T,M,p,W
38709/210 | AABAABB | 0.03178053 | T,M,p,W
38709/210 | AABABAB | 0.03171734 | T,M,p,W
38709/210 | AABABBB | 0.03211625 | T,M,p,W
38709/210 | ABAAAAB | 0.2374658 | T,M,p,W
38709/210 | ABAAABB | 0.2392672 | T,M,p,W
38709/210 | ABAABAB | 0.2397519 | T,M,p,W
38709/210 | ABAABBB | 0.2415617 | T,M,p,W
38709/210 | ABBAAAB | 0.1234828 | T,M,p,W
38709/210 | ABBAABB | 0.12474 | T,M,p,W
38709/210 | ABBABAB | 0.1247759 | T,M,p,W
38709/210 | ABBABBB | 0.1260395 | T,M,p,W
