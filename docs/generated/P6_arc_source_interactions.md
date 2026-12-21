# D-389 · Does the effect of changing geometry reverse?

[Design](../research/P6_arc_source_interactions.md) · [Parent](P6_arc_source_scale.md) · [Score archive](../../results/p6/s3_arc_source_design_v1.json)

Switch only the fitted ray map inside the conditional source covariance from A to B. Keep predictor, template, measurement and lens terms fixed within each context. These are repeated comparisons on the same development images. No alarm threshold.

## Nearby comparisons

Count sites with reversals across outer contexts after averaging peak and precision. The winner contrast requires distinct unique parent winners. For controls use peak in place of region.

Scene | Sites | Winner reversals | Region or peak reversals | Interaction at least as large as mean
--- | ---: | ---: | ---: | ---:
Injected | 3 | 0/3 | 2/3 | 0/3
Control | 3 | 1/2 | 2/3 | 0/3

## Mapping sensitivity at observed peak and precision settings

RMS over all unordered score contrasts after averaging signed effects over outer contexts. Peak and W are maximum RMS finite differences across the other input. Joint is the mixed difference. Local counts contexts where any interaction matches or exceeds the local mean RMS.

Site | Scene | Near | Mean | Peak | W | Joint | Local | Smooth | Signal | Noise | Penalty
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Control | False | 1.319962 | 0.001266733 | 0.004592295 | 1.504277e-06 | 0/16 | 1.276387 | 0 | 0.1337894 | 0.04229963
40818/162 | Control | False | 0.781267 | 0.0009332657 | 0.0005663985 | 1.486258e-06 | 0/16 | 0.8583977 | 0 | 0.1218413 | 0.003655034
40818/147 | Injected | False | 1.332765 | 0.0004032106 | 0.001647555 | 8.387661e-07 | 0/16 | 1.357259 | 0.01375379 | 0.1172347 | 0.01196031
40818/162 | Injected | False | 0.8753146 | 0.0008046697 | 0.000610103 | 1.99873e-06 | 0/16 | 0.966982 | 0.003566699 | 0.1219924 | 0.003552475
135499/113 | Control | True | 0.4227696 | 0.002249738 | 0.0001914605 | 2.815906e-06 | 0/16 | 0.4220196 | 0 | 0.07245235 | 0.008706778
135499/114 | Control | True | 0.4305148 | 0.0006282693 | 0.0005494738 | 6.638766e-07 | 0/16 | 0.4356804 | 0 | 0.1343387 | 0.01242665
135499/199 | Control | False | 0.4104535 | 0.002221495 | 0.0004036859 | 3.926087e-06 | 0/16 | 0.4542781 | 0 | 0.07039233 | 0.006583905
135499/113 | Injected | True | 0.4443845 | 0.002855839 | 0.0004319165 | 4.389631e-06 | 0/16 | 0.4402377 | 0.01935436 | 0.07219214 | 0.008759627
135499/114 | Injected | True | 0.5120147 | 0.0008611479 | 0.0003093967 | 7.676367e-07 | 0/16 | 0.4742245 | 0.01887624 | 0.1318266 | 0.008258535
135499/199 | Injected | False | 0.3550572 | 0.001907126 | 0.0004504711 | 3.444141e-06 | 0/16 | 0.3924627 | 0.004897286 | 0.07941361 | 0.005698105
38709/86 | Control | False | 0.7788269 | 0.0001725213 | 0.002552942 | 7.877253e-07 | 0/16 | 0.5319438 | 0 | 0.3024898 | 0.01267042
38709/167 | Control | False | 1.498907 | 0.01230722 | 0.004802933 | 1.815521e-05 | 0/16 | 1.469752 | 0 | 0.3343939 | 0.07942743
38709/210 | Control | True | 1.787832 | 0.004885893 | 0.0009780848 | 1.153428e-05 | 0/16 | 1.485805 | 0 | 0.7568823 | 0.2196711
38709/86 | Injected | False | 0.5481872 | 0.0002015816 | 0.001538599 | 6.971089e-07 | 0/16 | 0.4491677 | 0.01963028 | 0.2961495 | 0.01469908
38709/167 | Injected | False | 3.243515 | 0.01310344 | 0.005513423 | 1.512164e-05 | 0/16 | 3.244203 | 0.08950929 | 0.1329082 | 0.02383456
38709/210 | Injected | True | 1.5531 | 0.00807474 | 0.002639212 | 1.367097e-05 | 0/16 | 1.997714 | 0.6226508 | 1.193665 | 0.5232603

## Signs of the geometry change

Pair is the B winner score minus A winner score. Region is the best inside minus best outside. Peak is the control maximum. Recompute maxima in every cell. Inner compares peak and W after outer averaging. Outer compares outer settings after inner averaging. Local counts outer settings with opposite signs across inner choices. Range includes all cells. N/A denotes an undefined pair or empty region.

Site | Scene | Quantity | Inner | Outer | Local | Min | Max
--- | --- | --- | --- | --- | ---: | ---: | ---:
40818/147 | Control | Pair | + | reversal | 0/16 | -0.5334479 | 1.683717
40818/147 | Control | Peak | + | reversal | 0/16 | -3.869051 | 4.437209
40818/162 | Control | Pair | + | + | 0/16 | 0.5347788 | 0.588788
40818/162 | Control | Peak | - | - | 0/16 | -1.081782 | -0.8429386
40818/147 | Injected | Pair | - | - | 0/16 | -0.6893102 | -0.3816127
40818/147 | Injected | Region | + | + | 0/16 | 0.3326541 | 1.767932
40818/162 | Injected | Pair | + | + | 0/16 | 0.5686597 | 0.6187874
40818/162 | Injected | Region | N/A | N/A | N/A | N/A | N/A
135499/113 | Control | Pair | N/A | N/A | N/A | N/A | N/A
135499/113 | Control | Peak | + | + | 0/16 | 0.5222156 | 0.8756019
135499/114 | Control | Pair | + | reversal | 0/16 | -0.05536279 | 0.2003622
135499/114 | Control | Peak | - | reversal | 0/16 | -0.3875249 | 0.05933633
135499/199 | Control | Pair | + | + | 0/16 | 0.4768612 | 0.6546042
135499/199 | Control | Peak | + | reversal | 0/16 | -0.0199064 | 0.3980182
135499/113 | Injected | Pair | + | + | 0/16 | 0.5246043 | 0.6598748
135499/113 | Injected | Region | - | reversal | 0/16 | -0.3187837 | 0.04748275
135499/114 | Injected | Pair | + | + | 0/16 | 0.4362657 | 0.6117963
135499/114 | Injected | Region | - | - | 0/16 | -0.5397428 | -0.4318065
135499/199 | Injected | Pair | N/A | N/A | N/A | N/A | N/A
135499/199 | Injected | Region | N/A | N/A | N/A | N/A | N/A
38709/86 | Control | Pair | N/A | N/A | N/A | N/A | N/A
38709/86 | Control | Peak | + | reversal | 0/16 | -1.344848 | 3.063469
38709/167 | Control | Pair | + | + | 0/16 | 1.274598 | 1.505795
38709/167 | Control | Peak | - | - | 0/16 | -2.242415 | -0.9075378
38709/210 | Control | Pair | + | + | 0/16 | 3.138203 | 4.099249
38709/210 | Control | Peak | + | reversal | 0/16 | -0.3986393 | 3.306392
38709/86 | Injected | Pair | N/A | N/A | N/A | N/A | N/A
38709/86 | Injected | Region | N/A | N/A | N/A | N/A | N/A
38709/167 | Injected | Pair | + | + | 0/16 | 3.622037 | 4.011541
38709/167 | Injected | Region | N/A | N/A | N/A | N/A | N/A
38709/210 | Injected | Pair | + | + | 0/16 | 1.767643 | 4.888328
38709/210 | Injected | Region | - | reversal | 0/16 | -1.939798 | 0.1890708

## All conditional switches

Changed counts winner-set changes. Better and worse compare the rank of the nearest trial. Direction compares regional gaps or control maxima across the full crossing.

Site | Scene | Changed | Better | Worse | Direction
--- | --- | ---: | ---: | ---: | ---
40818/147 | Control | 40/64 | N/A | N/A | reversal
40818/162 | Control | 56/64 | N/A | N/A | -
40818/147 | Injected | 40/64 | 12/64 | 48/64 | +
40818/162 | Injected | 64/64 | 64/64 | 0/64 | N/A
135499/113 | Control | 22/64 | N/A | N/A | +
135499/114 | Control | 60/64 | N/A | N/A | reversal
135499/199 | Control | 64/64 | N/A | N/A | reversal
135499/113 | Injected | 56/64 | 0/64 | 64/64 | reversal
135499/114 | Injected | 56/64 | 0/64 | 64/64 | -
135499/199 | Injected | 32/64 | 0/64 | 64/64 | N/A
38709/86 | Control | 36/64 | N/A | N/A | reversal
38709/167 | Control | 32/64 | N/A | N/A | -
38709/210 | Control | 64/64 | N/A | N/A | reversal
38709/86 | Injected | 8/64 | 56/64 | 0/64 | N/A
38709/167 | Injected | 64/64 | 64/64 | 0/64 | N/A
38709/210 | Injected | 40/64 | 16/64 | 32/64 | reversal
