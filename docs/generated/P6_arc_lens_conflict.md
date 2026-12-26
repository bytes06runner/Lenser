# D-418 · Which substitution changes the residual bounds?

[Protocol](../research/P6_arc_lens_conflict.md) · [Bounds](P6_arc_lens_bound.md)

Development simulations. P supplies the prediction, F the smooth filter and D the direct halo filter. C means control fit and I injected fit. The no-halo reference always uses the control fit. Fractions scale the smooth score in both scenes. Nearest beats zero and all rivals. Clear also beats all control trials. Best gap is the maximum of the minimum gap. Strict bounds are rounded.


## Same filter for both terms

III is original. CII changes the prediction. ICC changes the whole filter. CCC changes both. LP requires a resolved positive best gap to pass. Constant blockers make the interval empty regardless of the other constraints.

Group | Pairs | PFD | Rule | Interval | LP | Best gap | Lower | Lower source | Upper | Upper source | Constant blocker
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
Nearby | A,B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Nearby | A,B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Nearby | A,B | ICC | Nearest | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Nearby | A,B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Nearby | A,B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Nearby | A,B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Nearby | A,B | ICC | Clear | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Nearby | A,B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Nearby | A | III | Nearest | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
Nearby | A | CII | Nearest | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
Nearby | A | ICC | Nearest | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Nearby | A | CCC | Nearest | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
Nearby | A | III | Clear | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
Nearby | A | CII | Clear | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
Nearby | A | ICC | Clear | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Nearby | A | CCC | Clear | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
Nearby | B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Nearby | B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Nearby | B | ICC | Nearest | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
Nearby | B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Nearby | B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Nearby | B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Nearby | B | ICC | Clear | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
Nearby | B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Omit 135499 | A,B | III | Nearest | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CII | Nearest | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
Omit 135499 | A,B | ICC | Nearest | [0, 0.4496588) | yes | 0.06484905 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CCC | Nearest | [0, 0.4417962) | yes | 0.06447966 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
Omit 135499 | A,B | III | Clear | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CII | Clear | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
Omit 135499 | A,B | ICC | Clear | [0, 0.4496588) | yes | 0.06484905 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CCC | Clear | [0, 0.4417962) | yes | 0.06447966 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
Omit 135499 | A | III | Nearest | [0, 0.6181802) | yes | 0.09835006 | 0 | domain | 0.6181802 | 38709/210 A rival 44 | none
Omit 135499 | A | CII | Nearest | [0, 0.6183306) | yes | 0.103085 | 0 | domain | 0.6183306 | 38709/210 A rival 44 | none
Omit 135499 | A | ICC | Nearest | [0, 0.5955613) | yes | 0.09388015 | 0 | domain | 0.5955613 | 38709/210 A rival 44 | none
Omit 135499 | A | CCC | Nearest | [0, 0.6010327) | yes | 0.09512016 | 0 | domain | 0.6010327 | 38709/210 A rival 44 | none
Omit 135499 | A | III | Clear | [0, 0.5274015) | yes | 0.090343 | 0 | domain | 0.5274015 | 38709/210 A control 43 | none
Omit 135499 | A | CII | Clear | [0, 0.5141224) | yes | 0.09314948 | 0 | domain | 0.5141224 | 38709/210 A control 43 | none
Omit 135499 | A | ICC | Clear | [0, 0.4860953) | yes | 0.09174467 | 0 | domain | 0.4860953 | 38709/210 A control 43 | none
Omit 135499 | A | CCC | Clear | [0, 0.4767618) | yes | 0.09246694 | 0 | domain | 0.4767618 | 38709/210 A control 43 | none
Omit 135499 | B | III | Nearest | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
Omit 135499 | B | CII | Nearest | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
Omit 135499 | B | ICC | Nearest | [0, 0.4496588) | yes | 0.0662408 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
Omit 135499 | B | CCC | Nearest | [0, 0.4417962) | yes | 0.06621286 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
Omit 135499 | B | III | Clear | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
Omit 135499 | B | CII | Clear | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
Omit 135499 | B | ICC | Clear | [0, 0.4496588) | yes | 0.0662408 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
Omit 135499 | B | CCC | Clear | [0, 0.4417962) | yes | 0.06621286 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
Omit 38709 | A,B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Omit 38709 | A,B | ICC | Nearest | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Omit 38709 | A,B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Omit 38709 | A,B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Omit 38709 | A,B | ICC | Clear | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Omit 38709 | A,B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Omit 38709 | A | III | Nearest | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
Omit 38709 | A | CII | Nearest | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
Omit 38709 | A | ICC | Nearest | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Omit 38709 | A | CCC | Nearest | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
Omit 38709 | A | III | Clear | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
Omit 38709 | A | CII | Clear | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
Omit 38709 | A | ICC | Clear | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
Omit 38709 | A | CCC | Clear | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
Omit 38709 | B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Omit 38709 | B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Omit 38709 | B | ICC | Nearest | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
Omit 38709 | B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
Omit 38709 | B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
Omit 38709 | B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
Omit 38709 | B | ICC | Clear | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
Omit 38709 | B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
40818/147 | A,B | III | Nearest | empty | no | -0.08435119 | 0 | domain | -0.01646536 | 40818/147 A rival 21 | none
40818/147 | A,B | CII | Nearest | empty | no | -0.08435119 | 0 | domain | -0.01738803 | 40818/147 A rival 21 | none
40818/147 | A,B | ICC | Nearest | empty | no | -0.1634417 | 0.07810018 | 40818/147 A rival 27 | -0.1817773 | 40818/147 A rival 21 | none
40818/147 | A,B | CCC | Nearest | empty | no | -0.1634417 | 6.212556 | 40818/147 A rival 26 | -0.1228621 | 40818/147 A rival 0 | none
40818/147 | A,B | III | Clear | empty | no | -0.08435119 | 0 | domain | -0.01646536 | 40818/147 A rival 21 | none
40818/147 | A,B | CII | Clear | empty | no | -0.08435119 | 0 | domain | -0.01738803 | 40818/147 A rival 21 | none
40818/147 | A,B | ICC | Clear | empty | no | -0.1634417 | 0.07810018 | 40818/147 A rival 27 | -0.1817773 | 40818/147 A rival 21 | none
40818/147 | A,B | CCC | Clear | empty | no | -0.1634417 | 6.212556 | 40818/147 A rival 26 | -0.1228621 | 40818/147 A rival 0 | none
40818/162 | A,B | III | Nearest | empty | no | -0.1574301 | 1.120623 | 40818/162 A rival 26 | -12.31319 | 40818/162 B rival 7 | none
40818/162 | A,B | CII | Nearest | empty | no | -0.1571033 | 2.771643 | 40818/162 B rival 32 | -0.80023 | 40818/162 B rival 26 | none
40818/162 | A,B | ICC | Nearest | empty | no | -0.1702854 | 0.6060008 | 40818/162 B zero | -0.7398714 | 40818/162 A rival 26 | none
40818/162 | A,B | CCC | Nearest | empty | no | -0.1699338 | 0.2009598 | 40818/162 A rival 32 | -0.6835434 | 40818/162 A rival 26 | none
40818/162 | A,B | III | Clear | empty | no | -0.1574301 | 1.120623 | 40818/162 A rival 26 | -12.31319 | 40818/162 B rival 7 | none
40818/162 | A,B | CII | Clear | empty | no | -0.1571033 | 19.05694 | 40818/162 A control 6 | -0.80023 | 40818/162 B rival 26 | none
40818/162 | A,B | ICC | Clear | empty | no | -0.1702854 | 0.6060008 | 40818/162 B zero | -0.7398714 | 40818/162 A rival 26 | none
40818/162 | A,B | CCC | Clear | empty | no | -0.1699338 | 0.3406562 | 40818/162 B control 7 | -0.6835434 | 40818/162 A rival 26 | 40818/162 A control 6, 40818/162 B control 6
135499/113 | A,B | III | Nearest | [0, 0.1227064) | yes | 0.02016981 | 0 | domain | 0.1227064 | 135499/113 A rival 21 | none
135499/113 | A,B | CII | Nearest | [0, 0.08280627) | yes | 0.02016981 | 0 | domain | 0.08280627 | 135499/113 B rival 21 | none
135499/113 | A,B | ICC | Nearest | [0, 0.07136452) | yes | 0.01713931 | 0 | domain | 0.07136452 | 135499/113 A rival 21 | none
135499/113 | A,B | CCC | Nearest | [0, 0.07853808) | yes | 0.01713931 | 0 | domain | 0.07853808 | 135499/113 A rival 21 | none
135499/113 | A,B | III | Clear | [0, 0.1227064) | yes | 0.02016981 | 0 | domain | 0.1227064 | 135499/113 A rival 21 | none
135499/113 | A,B | CII | Clear | [0, 0.08280627) | yes | 0.02016981 | 0 | domain | 0.08280627 | 135499/113 B rival 21 | none
135499/113 | A,B | ICC | Clear | [0, 0.07136452) | yes | 0.01713931 | 0 | domain | 0.07136452 | 135499/113 A rival 21 | none
135499/113 | A,B | CCC | Clear | [0, 0.07853808) | yes | 0.01713931 | 0 | domain | 0.07853808 | 135499/113 A rival 21 | none
135499/113 | A | III | Nearest | [0, 0.1227064) | yes | 0.02016981 | 0 | domain | 0.1227064 | 135499/113 A rival 21 | none
135499/113 | A | CII | Nearest | [0, 0.141599) | yes | 0.02016981 | 0 | domain | 0.141599 | 135499/113 A rival 0 | none
135499/113 | A | ICC | Nearest | [0, 0.07136452) | yes | 0.01713931 | 0 | domain | 0.07136452 | 135499/113 A rival 21 | none
135499/113 | A | CCC | Nearest | [0, 0.07853808) | yes | 0.01713931 | 0 | domain | 0.07853808 | 135499/113 A rival 21 | none
135499/113 | A | III | Clear | [0, 0.1227064) | yes | 0.02016981 | 0 | domain | 0.1227064 | 135499/113 A rival 21 | none
135499/113 | A | CII | Clear | [0, 0.141599) | yes | 0.02016981 | 0 | domain | 0.141599 | 135499/113 A rival 0 | none
135499/113 | A | ICC | Clear | [0, 0.07136452) | yes | 0.01713931 | 0 | domain | 0.07136452 | 135499/113 A rival 21 | none
135499/113 | A | CCC | Clear | [0, 0.07853808) | yes | 0.01713931 | 0 | domain | 0.07853808 | 135499/113 A rival 21 | none
135499/113 | B | III | Nearest | [0, 0.1848455) | yes | 0.02154546 | 0 | domain | 0.1848455 | 135499/113 B rival 21 | none
135499/113 | B | CII | Nearest | [0, 0.08280627) | yes | 0.02154546 | 0 | domain | 0.08280627 | 135499/113 B rival 21 | none
135499/113 | B | ICC | Nearest | [0, 0.3283231) | yes | 0.02228186 | 0 | domain | 0.3283231 | 135499/113 B rival 0 | none
135499/113 | B | CCC | Nearest | [0, 0.128306) | yes | 0.02228186 | 0 | domain | 0.128306 | 135499/113 B rival 21 | none
135499/113 | B | III | Clear | [0, 0.1848455) | yes | 0.02154546 | 0 | domain | 0.1848455 | 135499/113 B rival 21 | none
135499/113 | B | CII | Clear | [0, 0.08280627) | yes | 0.02154546 | 0 | domain | 0.08280627 | 135499/113 B rival 21 | none
135499/113 | B | ICC | Clear | [0, 0.3283231) | yes | 0.02228186 | 0 | domain | 0.3283231 | 135499/113 B rival 0 | none
135499/113 | B | CCC | Clear | [0, 0.128306) | yes | 0.02228186 | 0 | domain | 0.128306 | 135499/113 B rival 21 | none
135499/114 | A,B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
135499/114 | A,B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
135499/114 | A,B | ICC | Nearest | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
135499/114 | A,B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
135499/114 | A,B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
135499/114 | A,B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
135499/114 | A,B | ICC | Clear | empty | no | -6.01894e-05 | 0.03185295 | 135499/114 B rival 29 | 0.03146007 | 135499/114 A rival 23 | none
135499/114 | A,B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002177899 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
135499/114 | A | III | Nearest | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
135499/114 | A | CII | Nearest | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
135499/114 | A | ICC | Nearest | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
135499/114 | A | CCC | Nearest | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
135499/114 | A | III | Clear | (0.03047335, 0.08229661) | yes | 0.005977601 | 0.03047335 | 135499/114 A rival 29 | 0.08229661 | 135499/114 A rival 24 | none
135499/114 | A | CII | Clear | (0.0303376, 0.08118793) | yes | 0.006837615 | 0.0303376 | 135499/114 A rival 29 | 0.08118793 | 135499/114 A rival 24 | none
135499/114 | A | ICC | Clear | (0.02911787, 0.03146007) | yes | 0.0003646976 | 0.02911787 | 135499/114 A rival 29 | 0.03146007 | 135499/114 A rival 23 | none
135499/114 | A | CCC | Clear | (0.02930236, 0.0581494) | yes | 0.002627332 | 0.02930236 | 135499/114 A rival 29 | 0.0581494 | 135499/114 A rival 23 | none
135499/114 | B | III | Nearest | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
135499/114 | B | CII | Nearest | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
135499/114 | B | ICC | Nearest | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
135499/114 | B | CCC | Nearest | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
135499/114 | B | III | Clear | empty | no | -0.003973923 | 0.04348372 | 135499/114 B rival 29 | 0.02035631 | 135499/114 B rival 23 | none
135499/114 | B | CII | Clear | empty | no | -0.005263072 | 0.04711393 | 135499/114 B rival 29 | 0.01821801 | 135499/114 B rival 23 | none
135499/114 | B | ICC | Clear | (0.03185295, 0.04731357) | yes | 0.002283529 | 0.03185295 | 135499/114 B rival 29 | 0.04731357 | 135499/114 B rival 23 | none
135499/114 | B | CCC | Clear | (0.03386279, 0.05192504) | yes | 0.002444014 | 0.03386279 | 135499/114 B rival 29 | 0.05192504 | 135499/114 B rival 23 | none
135499/199 | A,B | III | Nearest | empty | no | -0.008218243 | 0 | domain | -0.006357376 | 135499/199 A rival 12 | none
135499/199 | A,B | CII | Nearest | empty | no | -0.008218243 | 0 | domain | -0.006971517 | 135499/199 B rival 12 | none
135499/199 | A,B | ICC | Nearest | empty | no | -0.007447668 | 0 | domain | -0.005686104 | 135499/199 A rival 12 | none
135499/199 | A,B | CCC | Nearest | empty | no | -0.007447668 | 0 | domain | -0.005661633 | 135499/199 A rival 12 | none
135499/199 | A,B | III | Clear | empty | no | -0.008218243 | 0 | domain | -0.006357376 | 135499/199 A rival 12 | none
135499/199 | A,B | CII | Clear | empty | no | -0.008218243 | 0 | domain | -0.006971517 | 135499/199 B rival 12 | none
135499/199 | A,B | ICC | Clear | empty | no | -0.007447668 | 0 | domain | -0.005686104 | 135499/199 A rival 12 | none
135499/199 | A,B | CCC | Clear | empty | no | -0.007447668 | 0 | domain | -0.005661633 | 135499/199 A rival 12 | none
38709/86 | A,B | III | Nearest | empty | no | -0.005186909 | 0 | domain | -0.002348111 | 38709/86 B rival 6 | none
38709/86 | A,B | CII | Nearest | empty | no | -0.005186909 | 0 | domain | -0.002360553 | 38709/86 B rival 6 | none
38709/86 | A,B | ICC | Nearest | empty | no | -0.007131589 | 0 | domain | -0.003324057 | 38709/86 B rival 6 | none
38709/86 | A,B | CCC | Nearest | empty | no | -0.007131589 | 0 | domain | -0.00331701 | 38709/86 B rival 6 | none
38709/86 | A,B | III | Clear | empty | no | -0.005186909 | 0 | domain | -0.002348111 | 38709/86 B rival 6 | none
38709/86 | A,B | CII | Clear | empty | no | -0.005186909 | 0 | domain | -0.002360553 | 38709/86 B rival 6 | none
38709/86 | A,B | ICC | Clear | empty | no | -0.007131589 | 0 | domain | -0.003324057 | 38709/86 B rival 6 | none
38709/86 | A,B | CCC | Clear | empty | no | -0.007131589 | 0 | domain | -0.00331701 | 38709/86 B rival 6 | none
38709/167 | A,B | III | Nearest | empty | no | -0.9329587 | 0 | domain | -0.07114705 | 38709/167 A rival 13 | none
38709/167 | A,B | CII | Nearest | empty | no | -0.9329587 | 0 | domain | -0.07402454 | 38709/167 A rival 13 | none
38709/167 | A,B | ICC | Nearest | empty | no | -1.018372 | 0 | domain | -0.07674925 | 38709/167 A rival 13 | none
38709/167 | A,B | CCC | Nearest | empty | no | -1.018372 | 0 | domain | -0.07874206 | 38709/167 A rival 13 | none
38709/167 | A,B | III | Clear | empty | no | -0.9329587 | 1.465704 | 38709/167 A control 2 | -13.27503 | 38709/167 B control 1 | none
38709/167 | A,B | CII | Clear | empty | no | -0.9329587 | 2.53874 | 38709/167 A control 3 | -0.4478105 | 38709/167 B control 2 | none
38709/167 | A,B | ICC | Clear | empty | no | -1.018372 | 1.126719 | 38709/167 A control 7 | -3.548278 | 38709/167 A control 6 | none
38709/167 | A,B | CCC | Clear | empty | no | -1.018372 | 0.8551688 | 38709/167 A control 7 | -1.071227 | 38709/167 A control 5 | 38709/167 A control 6, 38709/167 B control 6
38709/210 | A,B | III | Nearest | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
38709/210 | A,B | CII | Nearest | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
38709/210 | A,B | ICC | Nearest | [0, 0.4496588) | yes | 0.06484905 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
38709/210 | A,B | CCC | Nearest | [0, 0.4417962) | yes | 0.06447966 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
38709/210 | A,B | III | Clear | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
38709/210 | A,B | CII | Clear | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
38709/210 | A,B | ICC | Clear | [0, 0.4496588) | yes | 0.06484905 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
38709/210 | A,B | CCC | Clear | [0, 0.4417962) | yes | 0.06447966 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
38709/210 | A | III | Nearest | [0, 0.6181802) | yes | 0.09835006 | 0 | domain | 0.6181802 | 38709/210 A rival 44 | none
38709/210 | A | CII | Nearest | [0, 0.6183306) | yes | 0.103085 | 0 | domain | 0.6183306 | 38709/210 A rival 44 | none
38709/210 | A | ICC | Nearest | [0, 0.5955613) | yes | 0.09388015 | 0 | domain | 0.5955613 | 38709/210 A rival 44 | none
38709/210 | A | CCC | Nearest | [0, 0.6010327) | yes | 0.09512016 | 0 | domain | 0.6010327 | 38709/210 A rival 44 | none
38709/210 | A | III | Clear | [0, 0.5274015) | yes | 0.090343 | 0 | domain | 0.5274015 | 38709/210 A control 43 | none
38709/210 | A | CII | Clear | [0, 0.5141224) | yes | 0.09314948 | 0 | domain | 0.5141224 | 38709/210 A control 43 | none
38709/210 | A | ICC | Clear | [0, 0.4860953) | yes | 0.09174467 | 0 | domain | 0.4860953 | 38709/210 A control 43 | none
38709/210 | A | CCC | Clear | [0, 0.4767618) | yes | 0.09246694 | 0 | domain | 0.4767618 | 38709/210 A control 43 | none
38709/210 | B | III | Nearest | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
38709/210 | B | CII | Nearest | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
38709/210 | B | ICC | Nearest | [0, 0.4496588) | yes | 0.0662408 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
38709/210 | B | CCC | Nearest | [0, 0.4417962) | yes | 0.06621286 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none
38709/210 | B | III | Clear | [0, 0.4417026) | yes | 0.06300882 | 0 | domain | 0.4417026 | 38709/210 B rival 4 | none
38709/210 | B | CII | Clear | [0, 0.4683487) | yes | 0.06573122 | 0 | domain | 0.4683487 | 38709/210 B rival 4 | none
38709/210 | B | ICC | Clear | [0, 0.4496588) | yes | 0.0662408 | 0 | domain | 0.4496588 | 38709/210 B rival 4 | none
38709/210 | B | CCC | Clear | [0, 0.4417962) | yes | 0.06621286 | 0 | domain | 0.4417962 | 38709/210 B rival 4 | none

## Separate direct filter

These artificial combinations isolate score components. They do not correspond to a fitted detector. LP requires a resolved positive best gap to pass. Constant blockers make the interval empty regardless of the other constraints.

Group | Pairs | PFD | Rule | Interval | LP | Best gap | Lower | Lower source | Upper | Upper source | Constant blocker
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
Nearby | A,B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Nearby | A,B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Nearby | A,B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Nearby | A,B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Nearby | A,B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Nearby | A,B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Nearby | A,B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Nearby | A,B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Nearby | A | IIC | Nearest | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
Nearby | A | CIC | Nearest | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
Nearby | A | ICI | Nearest | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
Nearby | A | CCI | Nearest | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
Nearby | A | IIC | Clear | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
Nearby | A | CIC | Clear | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
Nearby | A | ICI | Clear | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
Nearby | A | CCI | Clear | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
Nearby | B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Nearby | B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Nearby | B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Nearby | B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Nearby | B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Nearby | B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Nearby | B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Nearby | B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Omit 135499 | A,B | IIC | Nearest | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CIC | Nearest | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
Omit 135499 | A,B | ICI | Nearest | [0, 0.4101227) | yes | 0.05942933 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CCI | Nearest | [0, 0.4029514) | yes | 0.05912693 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
Omit 135499 | A,B | IIC | Clear | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CIC | Clear | [0, 0.5126112) | yes | 0.07192299 | 0 | domain | 0.5126112 | 38709/210 A control 43 | none
Omit 135499 | A,B | ICI | Clear | [0, 0.4101227) | yes | 0.05942933 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
Omit 135499 | A,B | CCI | Clear | [0, 0.4029514) | yes | 0.05912693 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
Omit 135499 | A | IIC | Nearest | [0, 0.6127192) | yes | 0.1002671 | 0 | domain | 0.6127192 | 38709/210 A rival 44 | none
Omit 135499 | A | CIC | Nearest | [0, 0.6128682) | yes | 0.1049543 | 0 | domain | 0.6128682 | 38709/210 A rival 44 | none
Omit 135499 | A | ICI | Nearest | [0, 0.6008694) | yes | 0.09486692 | 0 | domain | 0.6008694 | 38709/210 A rival 44 | none
Omit 135499 | A | CCI | Nearest | [0, 0.6063896) | yes | 0.0961179 | 0 | domain | 0.6063896 | 38709/210 A rival 44 | none
Omit 135499 | A | IIC | Clear | [0, 0.5258513) | yes | 0.09259383 | 0 | domain | 0.5258513 | 38709/210 A control 43 | none
Omit 135499 | A | CIC | Clear | [0, 0.5126112) | yes | 0.09538802 | 0 | domain | 0.5126112 | 38709/210 A control 43 | none
Omit 135499 | A | ICI | Clear | [0, 0.4875283) | yes | 0.0926463 | 0 | domain | 0.4875283 | 38709/210 A control 43 | none
Omit 135499 | A | CCI | Clear | [0, 0.4781673) | yes | 0.09338028 | 0 | domain | 0.4781673 | 38709/210 A control 43 | none
Omit 135499 | B | IIC | Nearest | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
Omit 135499 | B | CIC | Nearest | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
Omit 135499 | B | ICI | Nearest | [0, 0.4101227) | yes | 0.06071465 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
Omit 135499 | B | CCI | Nearest | [0, 0.4029514) | yes | 0.06071465 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
Omit 135499 | B | IIC | Clear | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
Omit 135499 | B | CIC | Clear | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
Omit 135499 | B | ICI | Clear | [0, 0.4101227) | yes | 0.06071465 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
Omit 135499 | B | CCI | Clear | [0, 0.4029514) | yes | 0.06071465 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
Omit 38709 | A,B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Omit 38709 | A,B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Omit 38709 | A,B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Omit 38709 | A,B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Omit 38709 | A,B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Omit 38709 | A | IIC | Nearest | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
Omit 38709 | A | CIC | Nearest | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
Omit 38709 | A | ICI | Nearest | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
Omit 38709 | A | CCI | Nearest | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
Omit 38709 | A | IIC | Clear | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
Omit 38709 | A | CIC | Clear | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
Omit 38709 | A | ICI | Clear | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
Omit 38709 | A | CCI | Clear | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
Omit 38709 | B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Omit 38709 | B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Omit 38709 | B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Omit 38709 | B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
Omit 38709 | B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
Omit 38709 | B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
Omit 38709 | B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
Omit 38709 | B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
40818/147 | A,B | IIC | Nearest | empty | no | -0.1634417 | 0.1264459 | 40818/147 A rival 17 | -0.03018973 | 40818/147 A rival 21 | none
40818/147 | A,B | CIC | Nearest | empty | no | -0.1634417 | 0.03874509 | 40818/147 A rival 17 | -0.03367611 | 40818/147 A rival 28 | none
40818/147 | A,B | ICI | Nearest | empty | no | -0.08435119 | 0.009419313 | 40818/147 A rival 27 | -0.09914065 | 40818/147 A rival 21 | none
40818/147 | A,B | CCI | Nearest | empty | no | -0.08299172 | 0.6169363 | 40818/147 A rival 26 | -0.04907154 | 40818/147 A rival 20 | none
40818/147 | A,B | IIC | Clear | empty | no | -0.1634417 | 0.1264459 | 40818/147 A rival 17 | -0.03018973 | 40818/147 A rival 21 | none
40818/147 | A,B | CIC | Clear | empty | no | -0.1634417 | 0.03874509 | 40818/147 A rival 17 | -0.03367611 | 40818/147 A rival 28 | none
40818/147 | A,B | ICI | Clear | empty | no | -0.08435119 | 0.009419313 | 40818/147 A rival 27 | -0.09914065 | 40818/147 A rival 21 | none
40818/147 | A,B | CCI | Clear | empty | no | -0.08299172 | 0.6169363 | 40818/147 A rival 26 | -0.04907154 | 40818/147 A rival 20 | none
40818/162 | A,B | IIC | Nearest | empty | no | -0.1680829 | 1.159507 | 40818/162 A rival 26 | -12.44264 | 40818/162 B rival 7 | none
40818/162 | A,B | CIC | Nearest | empty | no | -0.1676258 | 3.038083 | 40818/162 B rival 32 | -0.8753121 | 40818/162 B rival 26 | none
40818/162 | A,B | ICI | Nearest | empty | no | -0.1590045 | 0.5522916 | 40818/162 B zero | -0.71506 | 40818/162 A rival 26 | none
40818/162 | A,B | CCI | Nearest | empty | no | -0.1587532 | 0.1931636 | 40818/162 A rival 32 | -0.660621 | 40818/162 A rival 26 | none
40818/162 | A,B | IIC | Clear | empty | no | -0.1680829 | 1.159507 | 40818/162 A rival 26 | -12.44264 | 40818/162 B rival 7 | none
40818/162 | A,B | CIC | Clear | empty | no | -0.1676258 | 19.34293 | 40818/162 A control 6 | -0.8753121 | 40818/162 B rival 26 | none
40818/162 | A,B | ICI | Clear | empty | no | -0.1590045 | 0.5522916 | 40818/162 B zero | -0.71506 | 40818/162 A rival 26 | none
40818/162 | A,B | CCI | Clear | empty | no | -0.1587532 | 0.3104642 | 40818/162 B control 7 | -0.660621 | 40818/162 A rival 26 | 40818/162 A control 6, 40818/162 B control 6
135499/113 | A,B | IIC | Nearest | [0, 0.1042698) | yes | 0.01713931 | 0 | domain | 0.1042698 | 135499/113 A rival 21 | none
135499/113 | A,B | CIC | Nearest | [0, 0.0856365) | yes | 0.01713931 | 0 | domain | 0.0856365 | 135499/113 B rival 21 | none
135499/113 | A,B | ICI | Nearest | [0, 0.08398288) | yes | 0.02016981 | 0 | domain | 0.08398288 | 135499/113 A rival 21 | none
135499/113 | A,B | CCI | Nearest | [0, 0.09242484) | yes | 0.02016981 | 0 | domain | 0.09242484 | 135499/113 A rival 21 | none
135499/113 | A,B | IIC | Clear | [0, 0.1042698) | yes | 0.01713931 | 0 | domain | 0.1042698 | 135499/113 A rival 21 | none
135499/113 | A,B | CIC | Clear | [0, 0.0856365) | yes | 0.01713931 | 0 | domain | 0.0856365 | 135499/113 B rival 21 | none
135499/113 | A,B | ICI | Clear | [0, 0.08398288) | yes | 0.02016981 | 0 | domain | 0.08398288 | 135499/113 A rival 21 | none
135499/113 | A,B | CCI | Clear | [0, 0.09242484) | yes | 0.02016981 | 0 | domain | 0.09242484 | 135499/113 A rival 21 | none
135499/113 | A | IIC | Nearest | [0, 0.1042698) | yes | 0.01713931 | 0 | domain | 0.1042698 | 135499/113 A rival 21 | none
135499/113 | A | CIC | Nearest | [0, 0.1357542) | yes | 0.01713931 | 0 | domain | 0.1357542 | 135499/113 A rival 21 | none
135499/113 | A | ICI | Nearest | [0, 0.08398288) | yes | 0.02016981 | 0 | domain | 0.08398288 | 135499/113 A rival 21 | none
135499/113 | A | CCI | Nearest | [0, 0.09242484) | yes | 0.02016981 | 0 | domain | 0.09242484 | 135499/113 A rival 21 | none
135499/113 | A | IIC | Clear | [0, 0.1042698) | yes | 0.01713931 | 0 | domain | 0.1042698 | 135499/113 A rival 21 | none
135499/113 | A | CIC | Clear | [0, 0.1357542) | yes | 0.01713931 | 0 | domain | 0.1357542 | 135499/113 A rival 21 | none
135499/113 | A | ICI | Clear | [0, 0.08398288) | yes | 0.02016981 | 0 | domain | 0.08398288 | 135499/113 A rival 21 | none
135499/113 | A | CCI | Clear | [0, 0.09242484) | yes | 0.02016981 | 0 | domain | 0.09242484 | 135499/113 A rival 21 | none
135499/113 | B | IIC | Nearest | [0, 0.1911634) | yes | 0.02228186 | 0 | domain | 0.1911634 | 135499/113 B rival 21 | none
135499/113 | B | CIC | Nearest | [0, 0.0856365) | yes | 0.02228186 | 0 | domain | 0.0856365 | 135499/113 B rival 21 | none
135499/113 | B | ICI | Nearest | [0, 0.3324182) | yes | 0.02154546 | 0 | domain | 0.3324182 | 135499/113 B rival 0 | none
135499/113 | B | CCI | Nearest | [0, 0.1240656) | yes | 0.02154546 | 0 | domain | 0.1240656 | 135499/113 B rival 21 | none
135499/113 | B | IIC | Clear | [0, 0.1911634) | yes | 0.02228186 | 0 | domain | 0.1911634 | 135499/113 B rival 21 | none
135499/113 | B | CIC | Clear | [0, 0.0856365) | yes | 0.02228186 | 0 | domain | 0.0856365 | 135499/113 B rival 21 | none
135499/113 | B | ICI | Clear | [0, 0.3324182) | yes | 0.02154546 | 0 | domain | 0.3324182 | 135499/113 B rival 0 | none
135499/113 | B | CCI | Clear | [0, 0.1240656) | yes | 0.02154546 | 0 | domain | 0.1240656 | 135499/113 B rival 21 | none
135499/114 | A,B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
135499/114 | A,B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
135499/114 | A,B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
135499/114 | A,B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
135499/114 | A,B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
135499/114 | A,B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
135499/114 | A,B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
135499/114 | A,B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
135499/114 | A | IIC | Nearest | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
135499/114 | A | CIC | Nearest | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
135499/114 | A | ICI | Nearest | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
135499/114 | A | CCI | Nearest | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
135499/114 | A | IIC | Clear | (0.03134499, 0.08127488) | yes | 0.00386277 | 0.03134499 | 135499/114 A rival 29 | 0.08127488 | 135499/114 A rival 24 | none
135499/114 | A | CIC | Clear | (0.03120535, 0.08017997) | yes | 0.004687314 | 0.03120535 | 135499/114 A rival 29 | 0.08017997 | 135499/114 A rival 24 | none
135499/114 | A | ICI | Clear | (0.02830816, 0.04326604) | yes | 0.002329051 | 0.02830816 | 135499/114 A rival 29 | 0.04326604 | 135499/114 A rival 23 | none
135499/114 | A | CCI | Clear | (0.02848752, 0.07126244) | yes | 0.004689019 | 0.02848752 | 135499/114 A rival 29 | 0.07126244 | 135499/114 A rival 24 | none
135499/114 | B | IIC | Nearest | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
135499/114 | B | CIC | Nearest | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
135499/114 | B | ICI | Nearest | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
135499/114 | B | CCI | Nearest | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
135499/114 | B | IIC | Clear | empty | no | -0.000762682 | 0.04093192 | 135499/114 B rival 29 | 0.03649327 | 135499/114 B rival 23 | none
135499/114 | B | CIC | Clear | empty | no | -0.00212906 | 0.0443491 | 135499/114 B rival 29 | 0.0326599 | 135499/114 B rival 23 | none
135499/114 | B | ICI | Clear | empty | no | -0.001099884 | 0.03383874 | 135499/114 B rival 29 | 0.02639198 | 135499/114 B rival 23 | none
135499/114 | B | CCI | Clear | empty | no | -0.0009484695 | 0.03597387 | 135499/114 B rival 29 | 0.0289643 | 135499/114 B rival 23 | none
135499/199 | A,B | IIC | Nearest | empty | no | -0.007447668 | 0 | domain | -0.005761283 | 135499/199 A rival 12 | none
135499/199 | A,B | CIC | Nearest | empty | no | -0.007447668 | 0 | domain | -0.006329662 | 135499/199 B rival 12 | none
135499/199 | A,B | ICI | Nearest | empty | no | -0.008218243 | 0 | domain | -0.006274418 | 135499/199 A rival 12 | none
135499/199 | A,B | CCI | Nearest | empty | no | -0.008218243 | 0 | domain | -0.006247415 | 135499/199 A rival 12 | none
135499/199 | A,B | IIC | Clear | empty | no | -0.007447668 | 0 | domain | -0.005761283 | 135499/199 A rival 12 | none
135499/199 | A,B | CIC | Clear | empty | no | -0.007447668 | 0 | domain | -0.006329662 | 135499/199 B rival 12 | none
135499/199 | A,B | ICI | Clear | empty | no | -0.008218243 | 0 | domain | -0.006274418 | 135499/199 A rival 12 | none
135499/199 | A,B | CCI | Clear | empty | no | -0.008218243 | 0 | domain | -0.006247415 | 135499/199 A rival 12 | none
38709/86 | A,B | IIC | Nearest | empty | no | -0.007131589 | 0 | domain | -0.003228466 | 38709/86 B rival 6 | none
38709/86 | A,B | CIC | Nearest | empty | no | -0.007131589 | 0 | domain | -0.003245573 | 38709/86 B rival 6 | none
38709/86 | A,B | ICI | Nearest | empty | no | -0.005186909 | 0 | domain | -0.002417635 | 38709/86 B rival 6 | none
38709/86 | A,B | CCI | Nearest | empty | no | -0.005186909 | 0 | domain | -0.00241251 | 38709/86 B rival 6 | none
38709/86 | A,B | IIC | Clear | empty | no | -0.007131589 | 0 | domain | -0.003228466 | 38709/86 B rival 6 | none
38709/86 | A,B | CIC | Clear | empty | no | -0.007131589 | 0 | domain | -0.003245573 | 38709/86 B rival 6 | none
38709/86 | A,B | ICI | Clear | empty | no | -0.005186909 | 0 | domain | -0.002417635 | 38709/86 B rival 6 | none
38709/86 | A,B | CCI | Clear | empty | no | -0.005186909 | 0 | domain | -0.00241251 | 38709/86 B rival 6 | none
38709/167 | A,B | IIC | Nearest | empty | no | -1.018372 | 0 | domain | -0.06606974 | 38709/167 A rival 13 | none
38709/167 | A,B | CIC | Nearest | empty | no | -1.018372 | 0 | domain | -0.06874189 | 38709/167 A rival 13 | none
38709/167 | A,B | ICI | Nearest | empty | no | -0.9329587 | 0 | domain | -0.08574807 | 38709/167 A rival 20 | none
38709/167 | A,B | CCI | Nearest | empty | no | -0.9329587 | 0 | domain | -0.0899373 | 38709/167 A rival 20 | none
38709/167 | A,B | IIC | Clear | empty | no | -1.018372 | 1.544956 | 38709/167 A control 2 | -12.78127 | 38709/167 B control 1 | none
38709/167 | A,B | CIC | Clear | empty | no | -1.018372 | 2.676013 | 38709/167 A control 3 | -0.4311543 | 38709/167 B control 2 | none
38709/167 | A,B | ICI | Clear | empty | no | -0.9329587 | 1.068921 | 38709/167 A control 7 | -3.36626 | 38709/167 A control 6 | none
38709/167 | A,B | CCI | Clear | empty | no | -0.9329587 | 0.8113007 | 38709/167 A control 7 | -1.016275 | 38709/167 A control 5 | 38709/167 A control 6, 38709/167 B control 6
38709/210 | A,B | IIC | Nearest | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
38709/210 | A,B | CIC | Nearest | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
38709/210 | A,B | ICI | Nearest | [0, 0.4101227) | yes | 0.05942933 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
38709/210 | A,B | CCI | Nearest | [0, 0.4029514) | yes | 0.05912693 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
38709/210 | A,B | IIC | Clear | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
38709/210 | A,B | CIC | Clear | [0, 0.5126112) | yes | 0.07192299 | 0 | domain | 0.5126112 | 38709/210 A control 43 | none
38709/210 | A,B | ICI | Clear | [0, 0.4101227) | yes | 0.05942933 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
38709/210 | A,B | CCI | Clear | [0, 0.4029514) | yes | 0.05912693 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
38709/210 | A | IIC | Nearest | [0, 0.6127192) | yes | 0.1002671 | 0 | domain | 0.6127192 | 38709/210 A rival 44 | none
38709/210 | A | CIC | Nearest | [0, 0.6128682) | yes | 0.1049543 | 0 | domain | 0.6128682 | 38709/210 A rival 44 | none
38709/210 | A | ICI | Nearest | [0, 0.6008694) | yes | 0.09486692 | 0 | domain | 0.6008694 | 38709/210 A rival 44 | none
38709/210 | A | CCI | Nearest | [0, 0.6063896) | yes | 0.0961179 | 0 | domain | 0.6063896 | 38709/210 A rival 44 | none
38709/210 | A | IIC | Clear | [0, 0.5258513) | yes | 0.09259383 | 0 | domain | 0.5258513 | 38709/210 A control 43 | none
38709/210 | A | CIC | Clear | [0, 0.5126112) | yes | 0.09538802 | 0 | domain | 0.5126112 | 38709/210 A control 43 | none
38709/210 | A | ICI | Clear | [0, 0.4875283) | yes | 0.0926463 | 0 | domain | 0.4875283 | 38709/210 A control 43 | none
38709/210 | A | CCI | Clear | [0, 0.4781673) | yes | 0.09338028 | 0 | domain | 0.4781673 | 38709/210 A control 43 | none
38709/210 | B | IIC | Nearest | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
38709/210 | B | CIC | Nearest | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
38709/210 | B | ICI | Nearest | [0, 0.4101227) | yes | 0.06071465 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
38709/210 | B | CCI | Nearest | [0, 0.4029514) | yes | 0.06071465 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
38709/210 | B | IIC | Clear | [0, 0.484283) | yes | 0.06893614 | 0 | domain | 0.484283 | 38709/210 B rival 4 | none
38709/210 | B | CIC | Clear | [0, 0.5134979) | yes | 0.07192299 | 0 | domain | 0.5134979 | 38709/210 B rival 4 | none
38709/210 | B | ICI | Clear | [0, 0.4101227) | yes | 0.06071465 | 0 | domain | 0.4101227 | 38709/210 B rival 4 | none
38709/210 | B | CCI | Clear | [0, 0.4029514) | yes | 0.06071465 | 0 | domain | 0.4029514 | 38709/210 B rival 4 | none
