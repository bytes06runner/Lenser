# D-405 · Source or lens uncertainty?

[Protocol](../research/P6_arc_shared_blocks.md) · [Fit terms](../../results/p6/s3_arc_shared_blocks_v1.json) · [Trial maps](P6_arc_shared_blocks.csv) · [D-404](P6_arc_shared_transfer.md)

Selected development disks. Pattern N or C is held fixed. Each cell now selects conditional source (S) then lens increment (L), Native or Cubic. The held measurement diagonal is identical within each fit. The alternate maps remove only direct held noise.


## Switches and nearest wins

Switches count changes to positive leader sets, including empty sets. Injection wins require a unique positive nearest trial.

Mode | Group | Scene | Pattern | S at N | S at C | L at N | L at C | NN | CN | NC | CC
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
Observed | All | control | N | 2/8 | 2/8 | 2/8 | 2/8 | N/A | N/A | N/A | N/A
Observed | All | control | C | 2/8 | 3/8 | 3/8 | 4/8 | N/A | N/A | N/A | N/A
Observed | All | injected | N | 3/8 | 3/8 | 1/8 | 4/8 | 0/8 | 0/8 | 0/8 | 0/8
Observed | All | injected | C | 3/8 | 3/8 | 1/8 | 2/8 | 0/8 | 0/8 | 0/8 | 0/8
Observed | Nearby | control | N | 1/3 | 1/3 | 1/3 | 1/3 | N/A | N/A | N/A | N/A
Observed | Nearby | control | C | 1/3 | 2/3 | 1/3 | 2/3 | N/A | N/A | N/A | N/A
Observed | Nearby | injected | N | 1/3 | 0/3 | 1/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3
Observed | Nearby | injected | C | 1/3 | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3
Held noise removed | All | control | N | 1/8 | 4/8 | 2/8 | 3/8 | N/A | N/A | N/A | N/A
Held noise removed | All | control | C | 2/8 | 4/8 | 2/8 | 4/8 | N/A | N/A | N/A | N/A
Held noise removed | All | injected | N | 1/8 | 3/8 | 1/8 | 2/8 | 0/8 | 0/8 | 0/8 | 0/8
Held noise removed | All | injected | C | 2/8 | 2/8 | 3/8 | 4/8 | 0/8 | 0/8 | 0/8 | 0/8
Held noise removed | Nearby | control | N | 0/3 | 2/3 | 0/3 | 2/3 | N/A | N/A | N/A | N/A
Held noise removed | Nearby | control | C | 0/3 | 2/3 | 0/3 | 2/3 | N/A | N/A | N/A | N/A
Held noise removed | Nearby | injected | N | 1/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3
Held noise removed | Nearby | injected | C | 1/3 | 1/3 | 2/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3

## RMS change across trial pairs

Equal weight per galaxy. Joint averages signed effects over the two patterns before RMS. The joint signed S and L effects sum to the previous weight effect before taking magnitudes.

Mode | Group | Scene | Selection | Pattern | S at N | S at C | L at N | L at C | Interaction | S mean | L mean | Lead
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
Observed | All | control | All | N | 1.294389 | 1.374296 | 0.9127314 | 1.023495 | 0.190228 | 1.331548 | 0.9650199 | source
Observed | All | control | All | C | 1.3019 | 1.372285 | 0.7680599 | 0.8747503 | 0.1961087 | 1.333956 | 0.8172743 | source
Observed | All | control | All | Joint | 1.294329 | 1.36986 | 0.8169428 | 0.9273159 | 0.192783 | 1.329139 | 0.8685412 | source
Observed | All | control | Only 135499 | N | 0.3337852 | 0.3191732 | 0.3892659 | 0.4272186 | 0.05588452 | 0.3253633 | 0.4077267 | lens
Observed | All | control | Only 135499 | C | 0.3340715 | 0.3172129 | 0.3869824 | 0.4243959 | 0.05665074 | 0.3245174 | 0.4051312 | lens
Observed | All | control | Only 135499 | Joint | 0.3338147 | 0.3180871 | 0.387969 | 0.4256394 | 0.0562306 | 0.3248313 | 0.4062683 | lens
Observed | All | control | Omit 135499 | N | 1.567628 | 1.667963 | 1.083445 | 1.216575 | 0.2296051 | 1.614496 | 1.1462 | source
Observed | All | control | Omit 135499 | C | 1.5769 | 1.665664 | 0.8999979 | 1.028458 | 0.2368191 | 1.617561 | 0.9590831 | source
Observed | All | control | Omit 135499 | Joint | 1.567551 | 1.662584 | 0.9622023 | 1.09512 | 0.232738 | 1.611571 | 1.024216 | source
Observed | All | control | Only 38709 | N | 1.619407 | 1.716896 | 1.472348 | 1.642101 | 0.242573 | 1.664451 | 1.554813 | source
Observed | All | control | Only 38709 | C | 1.607651 | 1.669142 | 1.201587 | 1.366405 | 0.249073 | 1.633945 | 1.280597 | source
Observed | All | control | Only 38709 | Joint | 1.604505 | 1.685101 | 1.294194 | 1.464266 | 0.2450177 | 1.640729 | 1.376408 | source
Observed | All | control | Omit 38709 | N | 1.096323 | 1.165834 | 0.4070789 | 0.4722963 | 0.157668 | 1.128863 | 0.43379 | source
Observed | All | control | Omit 38709 | C | 1.118098 | 1.19655 | 0.4036935 | 0.4628717 | 0.1633073 | 1.155106 | 0.4265466 | source
Observed | All | control | Omit 38709 | Joint | 1.10712 | 1.181098 | 0.4045041 | 0.466727 | 0.1604091 | 1.141894 | 0.4292972 | source
Observed | All | control | Only 40818 | N | 1.514079 | 1.617549 | 0.4241444 | 0.5134315 | 0.2158594 | 1.562947 | 0.4583736 | source
Observed | All | control | Only 40818 | C | 1.545537 | 1.662179 | 0.4197397 | 0.4983859 | 0.2238956 | 1.601009 | 0.446937 | source
Observed | All | control | Only 40818 | Joint | 1.529705 | 1.639758 | 0.4203894 | 0.5044792 | 0.2197733 | 1.581874 | 0.4511521 | source
Observed | All | control | Omit 40818 | N | 1.169165 | 1.234829 | 1.076879 | 1.199794 | 0.1760181 | 1.19922 | 1.136592 | source
Observed | All | control | Omit 40818 | C | 1.161065 | 1.201386 | 0.8926271 | 1.011725 | 0.1806193 | 1.177941 | 0.9497524 | source
Observed | All | control | Omit 40818 | Joint | 1.15885 | 1.212589 | 0.9553688 | 1.07825 | 0.1777576 | 1.182689 | 1.014779 | source
Observed | All | injected | All | N | 1.437048 | 1.51837 | 1.101631 | 1.195498 | 0.1931572 | 1.47511 | 1.145459 | source
Observed | All | injected | All | C | 1.496954 | 1.557699 | 0.9351578 | 1.022025 | 0.2062003 | 1.524145 | 0.9741137 | source
Observed | All | injected | All | Joint | 1.460672 | 1.533467 | 0.9964422 | 1.087606 | 0.1975006 | 1.494252 | 1.038336 | source
Observed | All | injected | Only 135499 | N | 0.3464721 | 0.3471492 | 0.2652766 | 0.2916538 | 0.04138978 | 0.3461928 | 0.2780081 | source
Observed | All | injected | Only 135499 | C | 0.3497562 | 0.3480456 | 0.2715877 | 0.2983021 | 0.04285728 | 0.3482433 | 0.2844518 | source
Observed | All | injected | Only 135499 | Joint | 0.3480274 | 0.3475442 | 0.2680951 | 0.2945978 | 0.04206417 | 0.3471494 | 0.280872 | source
Observed | All | injected | Omit 135499 | N | 1.742882 | 1.843343 | 1.336114 | 1.449584 | 0.234751 | 1.789972 | 1.389054 | source
Observed | All | injected | Omit 135499 | C | 1.816629 | 1.891843 | 1.129115 | 1.233819 | 0.2507179 | 1.850376 | 1.175963 | source
Observed | All | injected | Omit 135499 | Joint | 1.771943 | 1.861958 | 1.205574 | 1.315651 | 0.2400522 | 1.81354 | 1.256092 | source
Observed | All | injected | Only 38709 | N | 1.594618 | 1.73821 | 1.591049 | 1.764 | 0.2983209 | 1.661277 | 1.673116 | lens
Observed | All | injected | Only 38709 | C | 1.713547 | 1.796428 | 1.174066 | 1.357058 | 0.3251299 | 1.747933 | 1.258408 | source
Observed | All | injected | Only 38709 | Joint | 1.637619 | 1.755448 | 1.343125 | 1.522362 | 0.3077358 | 1.690569 | 1.427274 | source
Observed | All | injected | Omit 38709 | N | 1.351391 | 1.395523 | 0.7447605 | 0.7667964 | 0.1070835 | 1.37259 | 0.75396 | source
Observed | All | injected | Omit 38709 | C | 1.37593 | 1.423397 | 0.7890276 | 0.8037402 | 0.1045136 | 1.398889 | 0.7947016 | source
Observed | All | injected | Omit 38709 | Joint | 1.363614 | 1.409426 | 0.7663895 | 0.7845626 | 0.1056365 | 1.385703 | 0.7737286 | source
Observed | All | injected | Only 40818 | N | 1.879487 | 1.942796 | 1.019296 | 1.044457 | 0.1456731 | 1.910015 | 1.02938 | source
Observed | All | injected | Only 40818 | C | 1.914168 | 1.982671 | 1.082298 | 1.096819 | 0.1414547 | 1.947437 | 1.087285 | source
Observed | All | injected | Only 40818 | Joint | 1.896778 | 1.962696 | 1.050157 | 1.069715 | 0.1433483 | 1.928687 | 1.057555 | source
Observed | All | injected | Omit 40818 | N | 1.153873 | 1.253373 | 1.140572 | 1.26427 | 0.2129654 | 1.199935 | 1.199293 | source
Observed | All | injected | Omit 40818 | C | 1.236643 | 1.293887 | 0.8521125 | 0.9824943 | 0.2318903 | 1.260267 | 0.9122785 | source
Observed | All | injected | Omit 40818 | Joint | 1.183833 | 1.265383 | 0.968468 | 1.096443 | 0.2196255 | 1.220355 | 1.028591 | source
Observed | Nearby | control | All | N | 0.4752352 | 0.5626148 | 0.3786577 | 0.4631905 | 0.148799 | 0.5154189 | 0.4164472 | source
Observed | Nearby | control | All | C | 0.4717794 | 0.5640796 | 0.3757081 | 0.4613 | 0.1533437 | 0.5142978 | 0.4136406 | source
Observed | Nearby | control | All | Joint | 0.4734134 | 0.5632818 | 0.3762953 | 0.4617032 | 0.1509632 | 0.5147872 | 0.4143508 | source
Observed | Nearby | control | Only 135499 | N | 0.3355251 | 0.3133125 | 0.4669786 | 0.5096104 | 0.06228764 | 0.3231114 | 0.4877663 | lens
Observed | Nearby | control | Only 135499 | C | 0.3385821 | 0.3124374 | 0.4652926 | 0.5072102 | 0.06289496 | 0.3242507 | 0.4856858 | lens
Observed | Nearby | control | Only 135499 | Joint | 0.3369107 | 0.3127259 | 0.4659578 | 0.5082165 | 0.06255186 | 0.3235351 | 0.486541 | lens
Observed | Nearby | control | Omit 135499 | N | 0.58234 | 0.7313728 | 0.2620959 | 0.4115679 | 0.2010039 | 0.6533853 | 0.3300615 | source
Observed | Nearby | control | Omit 135499 | C | 0.5749032 | 0.733999 | 0.2565463 | 0.4102842 | 0.2075399 | 0.6510499 | 0.3260466 | source
Observed | Nearby | control | Omit 135499 | Joint | 0.5785599 | 0.7326495 | 0.2570597 | 0.409946 | 0.204125 | 0.6521784 | 0.3265746 | source
Observed | Nearby | control | Only 38709 | N | 0.58234 | 0.7313728 | 0.2620959 | 0.4115679 | 0.2010039 | 0.6533853 | 0.3300615 | source
Observed | Nearby | control | Only 38709 | C | 0.5749032 | 0.733999 | 0.2565463 | 0.4102842 | 0.2075399 | 0.6510499 | 0.3260466 | source
Observed | Nearby | control | Only 38709 | Joint | 0.5785599 | 0.7326495 | 0.2570597 | 0.409946 | 0.204125 | 0.6521784 | 0.3265746 | source
Observed | Nearby | control | Omit 38709 | N | 0.3355251 | 0.3133125 | 0.4669786 | 0.5096104 | 0.06228764 | 0.3231114 | 0.4877663 | lens
Observed | Nearby | control | Omit 38709 | C | 0.3385821 | 0.3124374 | 0.4652926 | 0.5072102 | 0.06289496 | 0.3242507 | 0.4856858 | lens
Observed | Nearby | control | Omit 38709 | Joint | 0.3369107 | 0.3127259 | 0.4659578 | 0.5082165 | 0.06255186 | 0.3235351 | 0.486541 | lens
Observed | Nearby | injected | All | N | 0.2859493 | 0.3222851 | 0.3619775 | 0.4722566 | 0.1918685 | 0.2891608 | 0.4096628 | lens
Observed | Nearby | injected | All | C | 0.2911105 | 0.3278919 | 0.3631448 | 0.473575 | 0.1924672 | 0.2947343 | 0.4108684 | lens
Observed | Nearby | injected | All | Joint | 0.288335 | 0.3249182 | 0.3622558 | 0.4726652 | 0.1921477 | 0.2917606 | 0.4099886 | lens
Observed | Nearby | injected | Only 135499 | N | 0.3612728 | 0.3598834 | 0.2975689 | 0.3153048 | 0.02773404 | 0.360312 | 0.3062514 | source
Observed | Nearby | injected | Only 135499 | C | 0.3683954 | 0.3632246 | 0.3078787 | 0.3260048 | 0.02922899 | 0.3655271 | 0.3167343 | source
Observed | Nearby | injected | Only 135499 | Joint | 0.3647423 | 0.361492 | 0.3023429 | 0.3202073 | 0.02837609 | 0.3628435 | 0.3110798 | source
Observed | Nearby | injected | Omit 135499 | N | 0.1817029 | 0.2796773 | 0.416543 | 0.5887576 | 0.2699219 | 0.1933991 | 0.49179 | lens
Observed | Nearby | injected | Omit 135499 | C | 0.1837812 | 0.2882604 | 0.4110463 | 0.5850363 | 0.2706158 | 0.2003162 | 0.4871397 | lens
Observed | Nearby | injected | Omit 135499 | Joint | 0.1823108 | 0.2836674 | 0.4135787 | 0.5867641 | 0.2702523 | 0.1964513 | 0.4892961 | lens
Observed | Nearby | injected | Only 38709 | N | 0.1817029 | 0.2796773 | 0.416543 | 0.5887576 | 0.2699219 | 0.1933991 | 0.49179 | lens
Observed | Nearby | injected | Only 38709 | C | 0.1837812 | 0.2882604 | 0.4110463 | 0.5850363 | 0.2706158 | 0.2003162 | 0.4871397 | lens
Observed | Nearby | injected | Only 38709 | Joint | 0.1823108 | 0.2836674 | 0.4135787 | 0.5867641 | 0.2702523 | 0.1964513 | 0.4892961 | lens
Observed | Nearby | injected | Omit 38709 | N | 0.3612728 | 0.3598834 | 0.2975689 | 0.3153048 | 0.02773404 | 0.360312 | 0.3062514 | source
Observed | Nearby | injected | Omit 38709 | C | 0.3683954 | 0.3632246 | 0.3078787 | 0.3260048 | 0.02922899 | 0.3655271 | 0.3167343 | source
Observed | Nearby | injected | Omit 38709 | Joint | 0.3647423 | 0.361492 | 0.3023429 | 0.3202073 | 0.02837609 | 0.3628435 | 0.3110798 | source
Held noise removed | All | control | All | N | 1.252991 | 1.339857 | 0.9081876 | 1.028663 | 0.194927 | 1.293484 | 0.9653894 | source
Held noise removed | All | control | All | C | 1.260178 | 1.335303 | 0.7589235 | 0.8722955 | 0.1993618 | 1.294452 | 0.8114776 | source
Held noise removed | All | control | All | Joint | 1.252514 | 1.3339 | 0.8073411 | 0.9266039 | 0.1967802 | 1.290101 | 0.863433 | source
Held noise removed | All | control | Only 135499 | N | 0.3650516 | 0.3554077 | 0.3946148 | 0.4325935 | 0.05503441 | 0.3592095 | 0.4131244 | lens
Held noise removed | All | control | Only 135499 | C | 0.3631498 | 0.3516279 | 0.3904411 | 0.4276601 | 0.05553188 | 0.3563552 | 0.4085312 | lens
Held noise removed | All | control | Only 135499 | Joint | 0.3640315 | 0.3534618 | 0.3923652 | 0.4299476 | 0.05524034 | 0.3577209 | 0.4106578 | lens
Held noise removed | All | control | Omit 135499 | N | 1.512729 | 1.621625 | 1.07673 | 1.22215 | 0.2355428 | 1.563693 | 1.1457 | source
Held noise removed | All | control | Omit 135499 | C | 1.521885 | 1.616395 | 0.8875389 | 1.024648 | 0.2409892 | 1.56522 | 0.9509443 | source
Held noise removed | All | control | Omit 135499 | Joint | 1.512259 | 1.614455 | 0.9490649 | 1.093373 | 0.2378191 | 1.559666 | 1.016836 | source
Held noise removed | All | control | Only 38709 | N | 1.534727 | 1.64202 | 1.460976 | 1.647347 | 0.2559991 | 1.584116 | 1.551682 | source
Held noise removed | All | control | Only 38709 | C | 1.520605 | 1.586429 | 1.183138 | 1.357506 | 0.2608746 | 1.548381 | 1.266612 | source
Held noise removed | All | control | Only 38709 | Joint | 1.517828 | 1.605591 | 1.27382 | 1.458428 | 0.2576969 | 1.557003 | 1.363163 | source
Held noise removed | All | control | Omit 38709 | N | 1.085028 | 1.159616 | 0.4122888 | 0.4799414 | 0.1556503 | 1.120241 | 0.4405748 | source
Held noise removed | All | control | Omit 38709 | C | 1.107227 | 1.190031 | 0.4050182 | 0.468975 | 0.1599684 | 1.146589 | 0.4308029 | source
Held noise removed | All | control | Omit 38709 | Joint | 1.096032 | 1.174722 | 0.4079095 | 0.4736938 | 0.1577334 | 1.133318 | 0.4349345 | source
Held noise removed | All | control | Only 40818 | N | 1.490406 | 1.600969 | 0.4292356 | 0.5230205 | 0.213132 | 1.543 | 0.4664124 | source
Held noise removed | All | control | Only 40818 | C | 1.523163 | 1.645815 | 0.4190885 | 0.5069338 | 0.219308 | 1.581879 | 0.4519784 | source
Held noise removed | All | control | Only 40818 | Joint | 1.50667 | 1.623271 | 0.4228829 | 0.5137283 | 0.2161207 | 1.562324 | 0.4579261 | source
Held noise removed | All | control | Omit 40818 | N | 1.115493 | 1.18797 | 1.070087 | 1.204344 | 0.1851545 | 1.148577 | 1.135427 | source
Held noise removed | All | control | Omit 40818 | C | 1.105468 | 1.148999 | 0.8809823 | 1.006409 | 0.1885992 | 1.123493 | 0.9410641 | source
Held noise removed | All | control | Omit 40818 | Joint | 1.103703 | 1.162509 | 0.9424884 | 1.075144 | 0.1863588 | 1.129651 | 1.006691 | source
Held noise removed | All | injected | All | N | 1.406415 | 1.490471 | 1.096154 | 1.198151 | 0.2050209 | 1.445422 | 1.1437 | source
Held noise removed | All | injected | All | C | 1.469184 | 1.531246 | 0.9285581 | 1.017598 | 0.2164125 | 1.496629 | 0.9680673 | source
Held noise removed | All | injected | All | Joint | 1.431235 | 1.505994 | 0.9892096 | 1.085749 | 0.2088093 | 1.465375 | 1.033341 | source
Held noise removed | All | injected | Only 135499 | N | 0.3994331 | 0.4056629 | 0.2544901 | 0.2808659 | 0.04022232 | 0.4020574 | 0.267247 | source
Held noise removed | All | injected | Only 135499 | C | 0.4010209 | 0.4053555 | 0.2607022 | 0.2872863 | 0.04158536 | 0.4026575 | 0.2735273 | source
Held noise removed | All | injected | Only 135499 | Joint | 0.4001731 | 0.4054828 | 0.2572594 | 0.2836998 | 0.04084135 | 0.4023188 | 0.2700314 | source
Held noise removed | All | injected | Omit 135499 | N | 1.699185 | 1.802769 | 1.330393 | 1.453927 | 0.2494823 | 1.747296 | 1.387936 | source
Held noise removed | All | injected | Omit 135499 | C | 1.776892 | 1.853353 | 1.122207 | 1.229631 | 0.2634139 | 1.810741 | 1.169753 | source
Held noise removed | All | injected | Omit 135499 | Joint | 1.729907 | 1.822037 | 1.197795 | 1.314547 | 0.2541023 | 1.772021 | 1.251092 | source
Held noise removed | All | injected | Only 38709 | N | 1.535962 | 1.682136 | 1.585216 | 1.774005 | 0.3184053 | 1.602821 | 1.67471 | lens
Held noise removed | All | injected | Only 38709 | C | 1.660255 | 1.740554 | 1.167675 | 1.355063 | 0.3420506 | 1.692258 | 1.253228 | source
Held noise removed | All | injected | Only 38709 | Joint | 1.580817 | 1.698513 | 1.334404 | 1.524618 | 0.3267559 | 1.632566 | 1.423325 | source
Held noise removed | All | injected | Omit 38709 | N | 1.336942 | 1.384726 | 0.7388336 | 0.761447 | 0.1111728 | 1.359908 | 0.7481634 | source
Held noise removed | All | injected | Omit 38709 | C | 1.363646 | 1.415029 | 0.782047 | 0.7969699 | 0.1084078 | 1.388517 | 0.7876809 | source
Held noise removed | All | injected | Omit 38709 | Joint | 1.350244 | 1.39984 | 0.7599255 | 0.7784898 | 0.1096235 | 1.374173 | 0.7673084 | source
Held noise removed | All | injected | Only 40818 | N | 1.848047 | 1.915821 | 1.013403 | 1.039576 | 0.1519899 | 1.880704 | 1.023756 | source
Held noise removed | All | injected | Only 40818 | C | 1.88633 | 1.959669 | 1.074816 | 1.089857 | 0.1475641 | 1.921933 | 1.079845 | source
Held noise removed | All | injected | Only 40818 | Joint | 1.867131 | 1.937702 | 1.043452 | 1.06377 | 0.1495546 | 1.901274 | 1.051003 | source
Held noise removed | All | injected | Omit 40818 | N | 1.122214 | 1.223549 | 1.13527 | 1.270035 | 0.2269359 | 1.168479 | 1.199182 | lens
Held noise removed | All | injected | Omit 40818 | C | 1.207738 | 1.263694 | 0.8459997 | 0.9794714 | 0.2436473 | 1.230015 | 0.9070275 | source
Held noise removed | All | injected | Omit 40818 | Joint | 1.153066 | 1.23478 | 0.9609411 | 1.096573 | 0.2328491 | 1.188935 | 1.024395 | source
Held noise removed | Nearby | control | All | N | 0.3304882 | 0.3962864 | 0.3775501 | 0.4569289 | 0.1411526 | 0.3579828 | 0.413138 | lens
Held noise removed | Nearby | control | All | C | 0.3283292 | 0.3955586 | 0.3736659 | 0.453658 | 0.1478897 | 0.355901 | 0.4089597 | lens
Held noise removed | Nearby | control | All | Joint | 0.3292922 | 0.3958583 | 0.3744832 | 0.454639 | 0.1443606 | 0.3568733 | 0.4101916 | lens
Held noise removed | Nearby | control | Only 135499 | N | 0.3310055 | 0.3128675 | 0.4747112 | 0.5178168 | 0.0623038 | 0.3205541 | 0.495754 | lens
Held noise removed | Nearby | control | Only 135499 | C | 0.3329538 | 0.3103526 | 0.470615 | 0.5127669 | 0.06270385 | 0.320321 | 0.4911428 | lens
Held noise removed | Nearby | control | Only 135499 | Joint | 0.331888 | 0.3115222 | 0.4724747 | 0.5150798 | 0.06245703 | 0.3203477 | 0.493249 | lens
Held noise removed | Nearby | control | Omit 135499 | N | 0.3299701 | 0.4649729 | 0.2444126 | 0.3865666 | 0.1896479 | 0.3918526 | 0.3091829 | source
Held noise removed | Nearby | control | Omit 135499 | C | 0.3236386 | 0.4654185 | 0.240362 | 0.3855921 | 0.1995268 | 0.3882337 | 0.3054094 | source
Held noise removed | Nearby | control | Omit 135499 | Joint | 0.3266757 | 0.4651468 | 0.2392551 | 0.3848196 | 0.1943684 | 0.3899929 | 0.3053191 | source
Held noise removed | Nearby | control | Only 38709 | N | 0.3299701 | 0.4649729 | 0.2444126 | 0.3865666 | 0.1896479 | 0.3918526 | 0.3091829 | source
Held noise removed | Nearby | control | Only 38709 | C | 0.3236386 | 0.4654185 | 0.240362 | 0.3855921 | 0.1995268 | 0.3882337 | 0.3054094 | source
Held noise removed | Nearby | control | Only 38709 | Joint | 0.3266757 | 0.4651468 | 0.2392551 | 0.3848196 | 0.1943684 | 0.3899929 | 0.3053191 | source
Held noise removed | Nearby | control | Omit 38709 | N | 0.3310055 | 0.3128675 | 0.4747112 | 0.5178168 | 0.0623038 | 0.3205541 | 0.495754 | lens
Held noise removed | Nearby | control | Omit 38709 | C | 0.3329538 | 0.3103526 | 0.470615 | 0.5127669 | 0.06270385 | 0.320321 | 0.4911428 | lens
Held noise removed | Nearby | control | Omit 38709 | Joint | 0.331888 | 0.3115222 | 0.4724747 | 0.5150798 | 0.06245703 | 0.3203477 | 0.493249 | lens
Held noise removed | Nearby | injected | All | N | 0.3388844 | 0.3074444 | 0.3337153 | 0.4392874 | 0.1998329 | 0.3077321 | 0.377076 | lens
Held noise removed | Nearby | injected | All | C | 0.3399064 | 0.3083392 | 0.3339069 | 0.4402498 | 0.2011934 | 0.3085207 | 0.3775409 | lens
Held noise removed | Nearby | injected | All | Joint | 0.3392882 | 0.3077598 | 0.3334665 | 0.4395054 | 0.2004843 | 0.3080061 | 0.3770066 | lens
Held noise removed | Nearby | injected | Only 135499 | N | 0.3975863 | 0.3984269 | 0.2880979 | 0.3082644 | 0.03117167 | 0.3977015 | 0.2979442 | source
Held noise removed | Nearby | injected | Only 135499 | C | 0.4041633 | 0.4011784 | 0.2983827 | 0.3189312 | 0.03271322 | 0.4023413 | 0.3083944 | source
Held noise removed | Nearby | injected | Only 135499 | Joint | 0.400825 | 0.3997747 | 0.2928569 | 0.3131526 | 0.03184355 | 0.3999834 | 0.3027563 | source
Held noise removed | Nearby | injected | Omit 135499 | N | 0.2676011 | 0.174069 | 0.3738066 | 0.5393699 | 0.280882 | 0.1767244 | 0.4422691 | lens
Held noise removed | Nearby | injected | Omit 135499 | C | 0.2602398 | 0.1708858 | 0.3659992 | 0.5347173 | 0.2826436 | 0.1687943 | 0.4358522 | lens
Held noise removed | Nearby | injected | Omit 135499 | Joint | 0.2637655 | 0.1720824 | 0.3696412 | 0.5369036 | 0.2817337 | 0.1724785 | 0.4388697 | lens
Held noise removed | Nearby | injected | Only 38709 | N | 0.2676011 | 0.174069 | 0.3738066 | 0.5393699 | 0.280882 | 0.1767244 | 0.4422691 | lens
Held noise removed | Nearby | injected | Only 38709 | C | 0.2602398 | 0.1708858 | 0.3659992 | 0.5347173 | 0.2826436 | 0.1687943 | 0.4358522 | lens
Held noise removed | Nearby | injected | Only 38709 | Joint | 0.2637655 | 0.1720824 | 0.3696412 | 0.5369036 | 0.2817337 | 0.1724785 | 0.4388697 | lens
Held noise removed | Nearby | injected | Omit 38709 | N | 0.3975863 | 0.3984269 | 0.2880979 | 0.3082644 | 0.03117167 | 0.3977015 | 0.2979442 | source
Held noise removed | Nearby | injected | Omit 38709 | C | 0.4041633 | 0.4011784 | 0.2983827 | 0.3189312 | 0.03271322 | 0.4023413 | 0.3083944 | source
Held noise removed | Nearby | injected | Omit 38709 | Joint | 0.400825 | 0.3997747 | 0.2928569 | 0.3131526 | 0.03184355 | 0.3999834 | 0.3027563 | source

## Disk checks

Maximum condition number is over both fits and all covariances. The joint columns summarize signed averages across patterns before RMS.

Site | Nearby | Scene | Mode | Max condition | S at pattern N | L at pattern N | S at pattern C | L at pattern C | Joint S | Joint L | Lead
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | control | Observed | 4288.076 | 1.654248 | 0.6354138 | 1.704159 | 0.6245802 | 1.679039 | 0.6285473 | source
40818/147 | False | control | Held noise removed | 4288.076 | 1.694983 | 0.6470258 | 1.74869 | 0.6317386 | 1.721666 | 0.6381733 | source
40818/147 | False | injected | Observed | 3660.249 | 2.129513 | 1.427714 | 2.17756 | 1.511987 | 2.153482 | 1.469223 | source
40818/147 | False | injected | Held noise removed | 3660.249 | 2.109221 | 1.419573 | 2.163565 | 1.502128 | 2.136332 | 1.460168 | source
40818/162 | False | control | Observed | 17595.83 | 1.465969 | 0.1283042 | 1.490739 | 0.09697921 | 1.478337 | 0.1095659 | source
40818/162 | False | control | Held noise removed | 17595.83 | 1.374311 | 0.128213 | 1.395266 | 0.09734132 | 1.384766 | 0.1101247 | source
40818/162 | False | injected | Observed | 16846.47 | 1.661774 | 0.2843941 | 1.686194 | 0.2797744 | 1.673971 | 0.279696 | source
40818/162 | False | injected | Held noise removed | 16846.47 | 1.620273 | 0.2845398 | 1.645187 | 0.2752124 | 1.632718 | 0.2777145 | source
135499/113 | True | control | Observed | 4189.705 | 0.3000491 | 0.1759738 | 0.2987367 | 0.178426 | 0.2993844 | 0.1770295 | source
135499/113 | True | control | Held noise removed | 4189.705 | 0.3559432 | 0.1160075 | 0.3546282 | 0.1222997 | 0.3552827 | 0.1188589 | source
135499/113 | True | injected | Observed | 4164.7 | 0.3007825 | 0.1141885 | 0.3083881 | 0.121485 | 0.3045237 | 0.117632 | source
135499/113 | True | injected | Held noise removed | 4164.7 | 0.378112 | 0.07604889 | 0.385264 | 0.08936292 | 0.3816525 | 0.08249967 | source
135499/114 | True | control | Observed | 4864.959 | 0.3446338 | 0.6669821 | 0.3478986 | 0.663284 | 0.3460042 | 0.6649096 | lens
135499/114 | True | control | Held noise removed | 4864.959 | 0.2807387 | 0.6914379 | 0.2818687 | 0.6837289 | 0.2811041 | 0.6873585 | lens
135499/114 | True | injected | Observed | 4884.48 | 0.4113142 | 0.4177808 | 0.4148697 | 0.4311411 | 0.4130086 | 0.4239151 | lens
135499/114 | True | injected | Held noise removed | 4884.48 | 0.4163704 | 0.414437 | 0.4187227 | 0.4268823 | 0.4175103 | 0.4201387 | lens
135499/199 | False | control | Observed | 1443.598 | 0.3298211 | 0.1512989 | 0.3250502 | 0.1435702 | 0.3274082 | 0.1473688 | source
135499/199 | False | control | Held noise removed | 1443.598 | 0.4261274 | 0.1430778 | 0.4192327 | 0.1350956 | 0.422667 | 0.1390337 | source
135499/199 | False | injected | Observed | 1449.301 | 0.3160679 | 0.2104418 | 0.3108055 | 0.205176 | 0.3134123 | 0.2076677 | source
135499/199 | False | injected | Held noise removed | 1449.301 | 0.4106305 | 0.1916283 | 0.4032893 | 0.1850333 | 0.4069493 | 0.1882238 | source
38709/86 | False | control | Observed | 279843 | 2.38454 | 2.373302 | 2.3288 | 1.83678 | 2.338939 | 2.025802 | source
38709/86 | False | control | Held noise removed | 279843 | 2.304901 | 2.39118 | 2.239544 | 1.838222 | 2.253159 | 2.02696 | source
38709/86 | False | injected | Observed | 286281 | 2.403675 | 2.606676 | 2.58061 | 1.812516 | 2.463851 | 2.140115 | source
38709/86 | False | injected | Held noise removed | 286281 | 2.317538 | 2.631898 | 2.501802 | 1.832599 | 2.379531 | 2.158816 | source
38709/167 | False | control | Observed | 18301.12 | 1.482647 | 1.229156 | 1.470428 | 1.199883 | 1.476484 | 1.21366 | source
38709/167 | False | control | Held noise removed | 18301.12 | 1.436021 | 1.187357 | 1.423436 | 1.157835 | 1.42967 | 1.171689 | source
38709/167 | False | injected | Observed | 18126.72 | 1.569862 | 1.166762 | 1.570394 | 1.108266 | 1.570005 | 1.136587 | source
38709/167 | False | injected | Held noise removed | 18126.72 | 1.518186 | 1.136432 | 1.517798 | 1.07859 | 1.51786 | 1.106558 | source
38709/210 | True | control | Observed | 90462.38 | 0.6533853 | 0.3300615 | 0.6510499 | 0.3260466 | 0.6521784 | 0.3265746 | source
38709/210 | True | control | Held noise removed | 90462.38 | 0.3918526 | 0.3091829 | 0.3882337 | 0.3054094 | 0.3899929 | 0.3053191 | source
38709/210 | True | injected | Observed | 92707.28 | 0.1933991 | 0.49179 | 0.2003162 | 0.4871397 | 0.1964513 | 0.4892961 | lens
38709/210 | True | injected | Held noise removed | 92707.28 | 0.1767244 | 0.4422691 | 0.1687943 | 0.4358522 | 0.1724785 | 0.4388697 | lens

## Leader indices

None means no positive trial. Commas denote ties.

Site | Scene | Mode | Pattern | NN | CN | NC | CC
--- | --- | --- | --- | --- | --- | --- | ---
40818/147 | control | Observed | N | 1 | 1 | 1 | 1
40818/147 | control | Observed | C | 1 | 1 | 13 | 13
40818/147 | control | Held noise removed | N | 1 | 1 | 33 | 1
40818/147 | control | Held noise removed | C | 1 | 6 | 33 | 13
40818/147 | injected | Observed | N | 40 | 8 | 40 | 33
40818/147 | injected | Observed | C | 40 | 33 | 40 | 33
40818/147 | injected | Held noise removed | N | 40 | 40 | 40 | 40
40818/147 | injected | Held noise removed | C | 40 | 33 | 40 | 40
40818/162 | control | Observed | N | 17 | 18 | 17 | 18
40818/162 | control | Observed | C | 17 | 18 | 17 | 18
40818/162 | control | Held noise removed | N | 11 | 11 | 11 | 11
40818/162 | control | Held noise removed | C | 11 | 11 | 11 | 11
40818/162 | injected | Observed | N | 11 | 18 | 11 | 18
40818/162 | injected | Observed | C | 11 | 18 | 11 | 18
40818/162 | injected | Held noise removed | N | 11 | 11 | 11 | 11
40818/162 | injected | Held noise removed | C | 11 | 11 | 11 | 11
135499/113 | control | Observed | N | 6 | 6 | 6 | 6
135499/113 | control | Observed | C | 6 | 6 | 6 | 6
135499/113 | control | Held noise removed | N | 6 | 6 | 6 | 6
135499/113 | control | Held noise removed | C | 6 | 6 | 6 | 6
135499/113 | injected | Observed | N | 13 | 24 | 13 | 13
135499/113 | injected | Observed | C | 13 | 13 | 13 | 13
135499/113 | injected | Held noise removed | N | 39 | 44 | 6 | 44
135499/113 | injected | Held noise removed | C | 39 | 44 | 6 | 44
135499/114 | control | Observed | N | 15 | 15 | 15 | 15
135499/114 | control | Observed | C | 15 | 15 | 15 | 21
135499/114 | control | Held noise removed | N | 14 | 14 | 14 | 15
135499/114 | control | Held noise removed | C | 14 | 14 | 14 | 15
135499/114 | injected | Observed | N | 14 | 14 | 14 | 14
135499/114 | injected | Observed | C | 14 | 14 | 14 | 14
135499/114 | injected | Held noise removed | N | 14 | 14 | 14 | 14
135499/114 | injected | Held noise removed | C | 14 | 14 | 14 | 14
135499/199 | control | Observed | N | 5 | 5 | 5 | 5
135499/199 | control | Observed | C | 5 | 5 | 5 | 5
135499/199 | control | Held noise removed | N | 5 | 12 | 5 | 12
135499/199 | control | Held noise removed | C | 5 | 12 | 5 | 12
135499/199 | injected | Observed | N | 5 | 5 | 5 | 5
135499/199 | injected | Observed | C | 5 | 5 | 5 | 5
135499/199 | injected | Held noise removed | N | 5 | 5 | 5 | 12
135499/199 | injected | Held noise removed | C | 5 | 5 | 5 | 12
38709/86 | control | Observed | N | none | none | none | none
38709/86 | control | Observed | C | none | none | none | none
38709/86 | control | Held noise removed | N | none | none | none | none
38709/86 | control | Held noise removed | C | none | none | none | none
38709/86 | injected | Observed | N | none | none | none | none
38709/86 | injected | Observed | C | none | none | none | none
38709/86 | injected | Held noise removed | N | none | none | none | none
38709/86 | injected | Held noise removed | C | none | none | none | none
38709/167 | control | Observed | N | 44 | 44 | 43 | 43
38709/167 | control | Observed | C | 44 | 44 | 43 | 43
38709/167 | control | Held noise removed | N | 44 | 44 | 43 | 43
38709/167 | control | Held noise removed | C | 44 | 44 | 43 | 43
38709/167 | injected | Observed | N | 44 | 44 | 44 | 43
38709/167 | injected | Observed | C | 44 | 44 | 44 | 43
38709/167 | injected | Held noise removed | N | 44 | 44 | 44 | 43
38709/167 | injected | Held noise removed | C | 44 | 44 | 43 | 43
38709/210 | control | Observed | N | 22 | 38 | 21 | 44
38709/210 | control | Observed | C | 30 | 38 | 38 | 44
38709/210 | control | Held noise removed | N | 37 | 37 | 37 | 43
38709/210 | control | Held noise removed | C | 37 | 37 | 37 | 43
38709/210 | injected | Observed | N | 22 | 22 | 44 | 44
38709/210 | injected | Observed | C | none | 22 | 44 | 44
38709/210 | injected | Held noise removed | N | 44 | 44 | 44 | 44
38709/210 | injected | Held noise removed | C | 43 | 43 | 44 | 44

## Paired changes at the nearest trial

Signed injection minus control. Maxima use profiled control scores.

Site | Nearby | Mode | Pattern | Δ NN | Δ CN | Δ NC | Δ CC | Maximum NN | Maximum CN | Maximum NC | Maximum CC
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | Observed | N | 1.095667 | 1.770627 | -0.06740722 | 0.2903559 | 1.61566 | 5.920077 | 3.088187 | 9.762406
40818/147 | False | Observed | C | 1.060471 | 1.789411 | -0.1526254 | 0.2452815 | 4.755108 | 11.18095 | 6.73165 | 14.51153
40818/147 | False | Held noise removed | N | 1.197475 | 1.928795 | -0.03496105 | 0.3931343 | 0.4920761 | 3.787572 | 1.949563 | 7.358381
40818/147 | False | Held noise removed | C | 1.17097 | 1.957929 | -0.1011078 | 0.3456291 | 2.59637 | 8.148834 | 6.406629 | 11.57283
40818/162 | False | Observed | N | 0.2266539 | 0.227933 | -0.02568964 | -0.1168624 | 52.87718 | 83.98287 | 51.63447 | 81.84339
40818/162 | False | Observed | C | 0.2125152 | 0.2589942 | -0.01625148 | -0.06175957 | 50.34389 | 80.83746 | 51.13722 | 81.71248
40818/162 | False | Held noise removed | N | 0.2671659 | 0.2209509 | 0.006980031 | -0.1287596 | 49.23816 | 77.41517 | 48.9203 | 76.8933
40818/162 | False | Held noise removed | C | 0.2593477 | 0.2587742 | 0.02792424 | -0.06138624 | 46.5802 | 73.80515 | 47.98875 | 75.80906
135499/113 | True | Observed | N | 0.5387846 | 0.7122863 | 0.4170482 | 0.5833793 | 1.338347 | 0.814448 | 1.645799 | 1.206484
135499/113 | True | Observed | C | 0.5388064 | 0.7057331 | 0.4125984 | 0.5720341 | 1.41078 | 0.8528537 | 1.755352 | 1.291422
135499/113 | True | Held noise removed | N | 0.5872666 | 0.7322332 | 0.4517512 | 0.58597 | 0.5995871 | 0.2402248 | 0.7008675 | 0.3700058
135499/113 | True | Held noise removed | C | 0.5824815 | 0.720394 | 0.4450217 | 0.5720108 | 0.5852971 | 0.2239815 | 0.7072257 | 0.3732622
135499/114 | True | Observed | N | -0.3959617 | -0.3390938 | -0.8700906 | -0.8283001 | 12.84989 | 14.80911 | 10.32423 | 11.74589
135499/114 | True | Observed | C | -0.3236008 | -0.2514976 | -0.783732 | -0.7174077 | 12.131 | 14.00059 | 9.826917 | 11.18299
135499/114 | True | Held noise removed | N | -0.446109 | -0.3557544 | -0.8919849 | -0.8125561 | 10.1727 | 10.5791 | 7.269607 | 7.762497
135499/114 | True | Held noise removed | C | -0.3911988 | -0.2901416 | -0.8230657 | -0.7252283 | 9.691835 | 10.08115 | 6.981814 | 7.307994
135499/199 | False | Observed | N | 0.1111399 | 0.1483502 | 0.07127554 | 0.1077604 | 4.006758 | 3.804542 | 2.91213 | 2.686038
135499/199 | False | Observed | C | 0.09461079 | 0.1358674 | 0.04788963 | 0.08550257 | 3.876152 | 3.678207 | 2.883435 | 2.653801
135499/199 | False | Held noise removed | N | 0.1197057 | 0.1661485 | 0.08318507 | 0.1275312 | 3.333687 | 3.269971 | 2.440659 | 2.491156
135499/199 | False | Held noise removed | C | 0.1035705 | 0.1504879 | 0.05916424 | 0.100513 | 3.189559 | 3.172189 | 2.403349 | 2.498215
38709/86 | False | Observed | N | -1.516891 | -1.510682 | -0.6080012 | -1.069441 | 0 | 0 | 0 | 0
38709/86 | False | Observed | C | -2.002288 | -2.081518 | -0.7801171 | -1.10298 | 0 | 0 | 0 | 0
38709/86 | False | Held noise removed | N | -1.634151 | -1.588139 | -0.7168065 | -1.166813 | 0 | 0 | 0 | 0
38709/86 | False | Held noise removed | C | -2.060061 | -2.105045 | -0.8664534 | -1.177524 | 0 | 0 | 0 | 0
38709/167 | False | Observed | N | -1.684082 | -1.892048 | -1.78972 | -2.071472 | 7.137272 | 15.02399 | 3.210656 | 9.264221
38709/167 | False | Observed | C | -1.409995 | -1.685545 | -1.591427 | -1.923411 | 4.17637 | 10.21319 | 1.78937 | 6.613714
38709/167 | False | Held noise removed | N | -1.618256 | -1.796474 | -1.771004 | -2.020716 | 6.376987 | 12.64627 | 2.909675 | 7.776034
38709/167 | False | Held noise removed | C | -1.343838 | -1.588413 | -1.570702 | -1.870216 | 3.616788 | 8.310512 | 1.582054 | 5.40572
38709/210 | True | Observed | N | 0.6704399 | 1.268635 | 1.121345 | 1.604964 | 0.09702283 | 0.1950461 | 0.03526176 | 0.1981735
38709/210 | True | Observed | C | 0.7147638 | 1.274343 | 1.0984 | 1.557948 | 0.03276712 | 0.08044181 | 0.01984141 | 0.1307332
38709/210 | True | Held noise removed | N | 0.7537951 | 1.268605 | 1.210113 | 1.597409 | 0.1841988 | 0.2775876 | 0.1611261 | 0.5535801
38709/210 | True | Held noise removed | C | 0.7959754 | 1.278962 | 1.177059 | 1.54597 | 0.113611 | 0.1674609 | 0.141062 | 0.4654902

## Target margins

Keep each NN rival fixed within a pattern, then allow competitors to move. Anchor controls at each measured positive D-398 leader and injections at the nearest trial. Gaps are signed before clipping. Rival sets follow cell order.

Site | Scene | Mode | Pattern | Anchor | Trial | Type | Rivals | NN | CN | NC | CC | S at N | S at C | L at N | L at C | Interaction | S mean | L mean
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | control | Observed | N | Native | 1 | fixed | 6 / 6 / 6 / 6 | 0.3429658 | 0.3479445 | 0.2116057 | 0.2665919 | 0.004978654 | 0.05498615 | -0.1313601 | -0.08135262 | 0.0500075 | 0.0299824 | -0.1063564
40818/147 | control | Observed | N | Native | 1 | free | 6 / 6 / 13 / 13 | 0.3429658 | 0.3479445 | 0.04143663 | 0.1876997 | 0.004978654 | 0.1462631 | -0.3015292 | -0.1602447 | 0.1412845 | 0.07562088 | -0.230887
40818/147 | control | Observed | N | Cubic | 13 | fixed | 1 / 1 / 1 / 1 | -0.6565548 | -0.729699 | -0.04143663 | -0.1876997 | -0.07314415 | -0.1462631 | 0.6151182 | 0.5419992 | -0.07311896 | -0.1097036 | 0.5785587
40818/147 | control | Observed | N | Cubic | 13 | free | 1 / 1 / 1 / 1 | -0.6565548 | -0.729699 | -0.04143663 | -0.1876997 | -0.07314415 | -0.1462631 | 0.6151182 | 0.5419992 | -0.07311896 | -0.1097036 | 0.5785587
40818/147 | control | Observed | C | Native | 1 | fixed | 6 / 6 / 6 / 6 | 0.1723096 | 0.1826065 | 0.05896485 | 0.1195936 | 0.01029693 | 0.06062879 | -0.1133448 | -0.06301291 | 0.05033185 | 0.03546286 | -0.08817883
40818/147 | control | Observed | C | Native | 1 | free | 6 / 6 / 13 / 13 | 0.1723096 | 0.1826065 | -0.2750306 | -0.1131498 | 0.01029693 | 0.1618807 | -0.4473402 | -0.2957564 | 0.1515838 | 0.08608883 | -0.3715483
40818/147 | control | Observed | C | Cubic | 13 | fixed | 1 / 1 / 1 / 1 | -0.3276586 | -0.4110564 | 0.2750306 | 0.1131498 | -0.08339778 | -0.1618807 | 0.6026892 | 0.5242062 | -0.07848296 | -0.1226393 | 0.5634477
40818/147 | control | Observed | C | Cubic | 13 | free | 1 / 1 / 33 / 1 | -0.3276586 | -0.4110564 | 0.0955261 | 0.1131498 | -0.08339778 | 0.01762374 | 0.4231847 | 0.5242062 | 0.1010215 | -0.03288702 | 0.4736954
40818/147 | control | Held noise removed | N | Native | 1 | fixed | 6 / 6 / 6 / 6 | 0.2213425 | 0.1623825 | 0.08010119 | 0.0716516 | -0.05896004 | -0.008449588 | -0.1412413 | -0.09073086 | 0.05051045 | -0.03370481 | -0.1159861
40818/147 | control | Held noise removed | N | Native | 1 | free | 6 / 6 / 33 / 6 | 0.2213425 | 0.1623825 | -0.1914528 | 0.0716516 | -0.05896004 | 0.2631044 | -0.4127953 | -0.09073086 | 0.3220645 | 0.1020722 | -0.2517631
40818/147 | control | Held noise removed | N | Cubic | 13 | fixed | 1 / 1 / 1 / 1 | -0.6868747 | -0.7246432 | -0.05412542 | -0.1613682 | -0.03776854 | -0.1072428 | 0.6327493 | 0.563275 | -0.06947424 | -0.07250566 | 0.5980122
40818/147 | control | Held noise removed | N | Cubic | 13 | free | 1 / 1 / 33 / 1 | -0.6868747 | -0.7246432 | -0.2455782 | -0.1613682 | -0.03776854 | 0.08421004 | 0.4412965 | 0.563275 | 0.1219786 | 0.02322075 | 0.5022857
40818/147 | control | Held noise removed | C | Native | 1 | fixed | 6 / 6 / 6 / 6 | 0.05202028 | -0.001364218 | -0.06563682 | -0.07141287 | -0.0533845 | -0.005776048 | -0.1176571 | -0.07004865 | 0.04760845 | -0.02958027 | -0.09385287
40818/147 | control | Held noise removed | C | Native | 1 | free | 6 / 6 / 33 / 13 | 0.05202028 | -0.001364218 | -0.9133015 | -0.1336451 | -0.0533845 | 0.7796564 | -0.9653218 | -0.1322809 | 0.8330408 | 0.3631359 | -0.5488013
40818/147 | control | Held noise removed | C | Cubic | 13 | fixed | 1 / 1 / 1 / 1 | -0.3572867 | -0.405212 | 0.2491307 | 0.1336451 | -0.04792527 | -0.1154855 | 0.6064174 | 0.5388571 | -0.06756028 | -0.08170541 | 0.5726373
40818/147 | control | Held noise removed | C | Cubic | 13 | free | 1 / 6 / 33 / 6 | -0.3572867 | -0.4065762 | -0.6641708 | 0.06223226 | -0.04928949 | 0.7264031 | -0.3068841 | 0.4688085 | 0.7756926 | 0.3385568 | 0.08096219
40818/147 | injected | Observed | N | nearest | 3 | fixed | 40 / 40 / 40 / 40 | -6.136278 | -4.62007 | -8.845475 | -7.418336 | 1.516209 | 1.427139 | -2.709197 | -2.798266 | -0.08906937 | 1.471674 | -2.753732
40818/147 | injected | Observed | N | nearest | 3 | free | 40 / 8 / 40 / 33 | -6.136278 | -5.376344 | -8.845475 | -7.913435 | 0.759934 | 0.9320399 | -2.709197 | -2.537091 | 0.172106 | 0.8459869 | -2.623144
40818/147 | injected | Observed | C | nearest | 3 | fixed | 40 / 40 / 40 / 40 | -6.535535 | -4.968022 | -9.417868 | -7.922207 | 1.567513 | 1.495661 | -2.882333 | -2.954185 | -0.07185222 | 1.531587 | -2.918259
40818/147 | injected | Observed | C | nearest | 3 | free | 40 / 33 / 40 / 33 | -6.535535 | -5.61839 | -9.417868 | -8.463415 | 0.9171446 | 0.9544524 | -2.882333 | -2.845026 | 0.03730776 | 0.9357985 | -2.863679
40818/147 | injected | Held noise removed | N | nearest | 3 | fixed | 40 / 40 / 40 / 40 | -7.780847 | -6.31106 | -10.49119 | -9.114587 | 1.469787 | 1.376606 | -2.710347 | -2.803527 | -0.09318062 | 1.423196 | -2.756937
40818/147 | injected | Held noise removed | N | nearest | 3 | free | 40 / 40 / 40 / 40 | -7.780847 | -6.31106 | -10.49119 | -9.114587 | 1.469787 | 1.376606 | -2.710347 | -2.803527 | -0.09318062 | 1.423196 | -2.756937
40818/147 | injected | Held noise removed | C | nearest | 3 | fixed | 40 / 40 / 40 / 40 | -8.178335 | -6.652905 | -11.05385 | -9.602 | 1.52543 | 1.451852 | -2.875516 | -2.949094 | -0.07357832 | 1.488641 | -2.912305
40818/147 | injected | Held noise removed | C | nearest | 3 | free | 40 / 33 / 40 / 40 | -8.178335 | -6.74933 | -11.05385 | -9.602 | 1.429006 | 1.451852 | -2.875516 | -2.85267 | 0.02284603 | 1.440429 | -2.864093
40818/162 | control | Observed | N | Native | 18 | fixed | 17 / 17 / 17 / 17 | -0.01069278 | 0.2095895 | -0.03651331 | 0.1844241 | 0.2202822 | 0.2209374 | -0.02582054 | -0.02516536 | 0.000655181 | 0.2206098 | -0.02549295
40818/162 | control | Observed | N | Native | 18 | free | 17 / 11 / 17 / 11 | -0.01069278 | 0.1886521 | -0.03651331 | 0.1211824 | 0.1993449 | 0.1576957 | -0.02582054 | -0.06746968 | -0.04164914 | 0.1785203 | -0.04664511
40818/162 | control | Observed | N | Cubic | 18 | fixed | 17 / 17 / 17 / 17 | -0.01069278 | 0.2095895 | -0.03651331 | 0.1844241 | 0.2202822 | 0.2209374 | -0.02582054 | -0.02516536 | 0.000655181 | 0.2206098 | -0.02549295
40818/162 | control | Observed | N | Cubic | 18 | free | 17 / 11 / 17 / 11 | -0.01069278 | 0.1886521 | -0.03651331 | 0.1211824 | 0.1993449 | 0.1576957 | -0.02582054 | -0.06746968 | -0.04164914 | 0.1785203 | -0.04664511
40818/162 | control | Observed | C | Native | 18 | fixed | 17 / 17 / 17 / 17 | -0.003703584 | 0.2213491 | -0.01751585 | 0.2045717 | 0.2250527 | 0.2220876 | -0.01381227 | -0.01677741 | -0.002965144 | 0.2235701 | -0.01529484
40818/162 | control | Observed | C | Native | 18 | free | 17 / 11 / 17 / 11 | -0.003703584 | 0.1789128 | -0.01751585 | 0.1284165 | 0.1826164 | 0.1459324 | -0.01381227 | -0.05049623 | -0.03668397 | 0.1642744 | -0.03215425
40818/162 | control | Observed | C | Cubic | 18 | fixed | 17 / 17 / 17 / 17 | -0.003703584 | 0.2213491 | -0.01751585 | 0.2045717 | 0.2250527 | 0.2220876 | -0.01381227 | -0.01677741 | -0.002965144 | 0.2235701 | -0.01529484
40818/162 | control | Observed | C | Cubic | 18 | free | 17 / 11 / 17 / 11 | -0.003703584 | 0.1789128 | -0.01751585 | 0.1284165 | 0.1826164 | 0.1459324 | -0.01381227 | -0.05049623 | -0.03668397 | 0.1642744 | -0.03215425
40818/162 | control | Held noise removed | N | Native | 18 | fixed | 11 / 11 / 11 / 11 | -0.4028916 | -0.1923664 | -0.4644258 | -0.2577288 | 0.2105251 | 0.2066969 | -0.06153421 | -0.06536242 | -0.003828206 | 0.208611 | -0.06344832
40818/162 | control | Held noise removed | N | Native | 18 | free | 11 / 11 / 11 / 11 | -0.4028916 | -0.1923664 | -0.4644258 | -0.2577288 | 0.2105251 | 0.2066969 | -0.06153421 | -0.06536242 | -0.003828206 | 0.208611 | -0.06344832
40818/162 | control | Held noise removed | N | Cubic | 18 | fixed | 11 / 11 / 11 / 11 | -0.4028916 | -0.1923664 | -0.4644258 | -0.2577288 | 0.2105251 | 0.2066969 | -0.06153421 | -0.06536242 | -0.003828206 | 0.208611 | -0.06344832
40818/162 | control | Held noise removed | N | Cubic | 18 | free | 11 / 11 / 11 / 11 | -0.4028916 | -0.1923664 | -0.4644258 | -0.2577288 | 0.2105251 | 0.2066969 | -0.06153421 | -0.06536242 | -0.003828206 | 0.208611 | -0.06344832
40818/162 | control | Held noise removed | C | Native | 18 | fixed | 11 / 11 / 11 / 11 | -0.4285398 | -0.2086091 | -0.4715677 | -0.2607621 | 0.2199307 | 0.2108056 | -0.04302795 | -0.05215301 | -0.009125056 | 0.2153682 | -0.04759048
40818/162 | control | Held noise removed | C | Native | 18 | free | 11 / 11 / 11 / 11 | -0.4285398 | -0.2086091 | -0.4715677 | -0.2607621 | 0.2199307 | 0.2108056 | -0.04302795 | -0.05215301 | -0.009125056 | 0.2153682 | -0.04759048
40818/162 | control | Held noise removed | C | Cubic | 18 | fixed | 11 / 11 / 11 / 11 | -0.4285398 | -0.2086091 | -0.4715677 | -0.2607621 | 0.2199307 | 0.2108056 | -0.04302795 | -0.05215301 | -0.009125056 | 0.2153682 | -0.04759048
40818/162 | control | Held noise removed | C | Cubic | 18 | free | 11 / 11 / 11 / 11 | -0.4285398 | -0.2086091 | -0.4715677 | -0.2607621 | 0.2199307 | 0.2108056 | -0.04302795 | -0.05215301 | -0.009125056 | 0.2153682 | -0.04759048
40818/162 | injected | Observed | N | nearest | 6 | fixed | 11 / 11 / 11 / 11 | -9.597035 | -11.72084 | -9.866632 | -11.98696 | -2.123801 | -2.120329 | -0.269597 | -0.2661253 | 0.003471726 | -2.122065 | -0.2678611
40818/162 | injected | Observed | N | nearest | 6 | free | 11 / 18 / 11 / 18 | -9.597035 | -11.7517 | -9.866632 | -12.00203 | -2.154664 | -2.135396 | -0.269597 | -0.2503294 | 0.01926761 | -2.14503 | -0.2599632
40818/162 | injected | Observed | C | nearest | 6 | fixed | 11 / 11 / 11 / 11 | -9.653298 | -11.81233 | -10.04378 | -12.21078 | -2.159036 | -2.166995 | -0.390486 | -0.3984452 | -0.007959177 | -2.163015 | -0.3944656
40818/162 | injected | Observed | C | nearest | 6 | free | 11 / 18 / 11 / 18 | -9.653298 | -11.82502 | -10.04378 | -12.22507 | -2.171717 | -2.181288 | -0.390486 | -0.4000574 | -0.009571358 | -2.176503 | -0.3952717
40818/162 | injected | Held noise removed | N | nearest | 6 | fixed | 11 / 11 / 11 / 11 | -8.90283 | -11.07297 | -9.18022 | -11.34662 | -2.170136 | -2.166399 | -0.2773894 | -0.2736522 | 0.003737139 | -2.168268 | -0.2755208
40818/162 | injected | Held noise removed | N | nearest | 6 | free | 11 / 11 / 11 / 11 | -8.90283 | -11.07297 | -9.18022 | -11.34662 | -2.170136 | -2.166399 | -0.2773894 | -0.2736522 | 0.003737139 | -2.168268 | -0.2755208
40818/162 | injected | Held noise removed | C | nearest | 6 | fixed | 11 / 11 / 11 / 11 | -8.94735 | -11.15243 | -9.337456 | -11.55009 | -2.205076 | -2.212639 | -0.3901057 | -0.3976691 | -0.007563356 | -2.208857 | -0.3938874
40818/162 | injected | Held noise removed | C | nearest | 6 | free | 11 / 11 / 11 / 11 | -8.94735 | -11.15243 | -9.337456 | -11.55009 | -2.205076 | -2.212639 | -0.3901057 | -0.3976691 | -0.007563356 | -2.208857 | -0.3938874
135499/113 | control | Observed | N | Native | 6 | fixed | 13 / 13 / 13 / 13 | 0.3121008 | 0.1388849 | 0.3518098 | 0.1961641 | -0.173216 | -0.1556457 | 0.03970899 | 0.05727928 | 0.01757028 | -0.1644308 | 0.04849414
135499/113 | control | Observed | N | Native | 6 | free | 13 / 13 / 13 / 13 | 0.3121008 | 0.1388849 | 0.3518098 | 0.1961641 | -0.173216 | -0.1556457 | 0.03970899 | 0.05727928 | 0.01757028 | -0.1644308 | 0.04849414
135499/113 | control | Observed | N | Cubic | 6 | fixed | 13 / 13 / 13 / 13 | 0.3121008 | 0.1388849 | 0.3518098 | 0.1961641 | -0.173216 | -0.1556457 | 0.03970899 | 0.05727928 | 0.01757028 | -0.1644308 | 0.04849414
135499/113 | control | Observed | N | Cubic | 6 | free | 13 / 13 / 13 / 13 | 0.3121008 | 0.1388849 | 0.3518098 | 0.1961641 | -0.173216 | -0.1556457 | 0.03970899 | 0.05727928 | 0.01757028 | -0.1644308 | 0.04849414
135499/113 | control | Observed | C | Native | 6 | fixed | 13 / 13 / 13 / 13 | 0.3161923 | 0.1408125 | 0.3558576 | 0.1992785 | -0.1753798 | -0.1565791 | 0.03966534 | 0.05846597 | 0.01880062 | -0.1659795 | 0.04906566
135499/113 | control | Observed | C | Native | 6 | free | 13 / 13 / 13 / 13 | 0.3161923 | 0.1408125 | 0.3558576 | 0.1992785 | -0.1753798 | -0.1565791 | 0.03966534 | 0.05846597 | 0.01880062 | -0.1659795 | 0.04906566
135499/113 | control | Observed | C | Cubic | 6 | fixed | 13 / 13 / 13 / 13 | 0.3161923 | 0.1408125 | 0.3558576 | 0.1992785 | -0.1753798 | -0.1565791 | 0.03966534 | 0.05846597 | 0.01880062 | -0.1659795 | 0.04906566
135499/113 | control | Observed | C | Cubic | 6 | free | 13 / 13 / 13 / 13 | 0.3161923 | 0.1408125 | 0.3558576 | 0.1992785 | -0.1753798 | -0.1565791 | 0.03966534 | 0.05846597 | 0.01880062 | -0.1659795 | 0.04906566
135499/113 | control | Held noise removed | N | Native | 6 | fixed | 13 / 13 / 13 / 13 | 0.5007548 | 0.3574121 | 0.5163031 | 0.3932917 | -0.1433427 | -0.1230114 | 0.01554822 | 0.0358796 | 0.02033139 | -0.1331771 | 0.02571391
135499/113 | control | Held noise removed | N | Native | 6 | free | 13 / 13 / 13 / 13 | 0.5007548 | 0.3574121 | 0.5163031 | 0.3932917 | -0.1433427 | -0.1230114 | 0.01554822 | 0.0358796 | 0.02033139 | -0.1331771 | 0.02571391
135499/113 | control | Held noise removed | N | Cubic | 6 | fixed | 13 / 13 / 13 / 13 | 0.5007548 | 0.3574121 | 0.5163031 | 0.3932917 | -0.1433427 | -0.1230114 | 0.01554822 | 0.0358796 | 0.02033139 | -0.1331771 | 0.02571391
135499/113 | control | Held noise removed | N | Cubic | 6 | free | 13 / 13 / 13 / 13 | 0.5007548 | 0.3574121 | 0.5163031 | 0.3932917 | -0.1433427 | -0.1230114 | 0.01554822 | 0.0358796 | 0.02033139 | -0.1331771 | 0.02571391
135499/113 | control | Held noise removed | C | Native | 6 | fixed | 13 / 13 / 13 / 13 | 0.5010742 | 0.3559339 | 0.5170921 | 0.3934945 | -0.1451403 | -0.1235976 | 0.01601788 | 0.03756055 | 0.02154267 | -0.1343689 | 0.02678922
135499/113 | control | Held noise removed | C | Native | 6 | free | 13 / 13 / 13 / 13 | 0.5010742 | 0.3559339 | 0.5170921 | 0.3934945 | -0.1451403 | -0.1235976 | 0.01601788 | 0.03756055 | 0.02154267 | -0.1343689 | 0.02678922
135499/113 | control | Held noise removed | C | Cubic | 6 | fixed | 13 / 13 / 13 / 13 | 0.5010742 | 0.3559339 | 0.5170921 | 0.3934945 | -0.1451403 | -0.1235976 | 0.01601788 | 0.03756055 | 0.02154267 | -0.1343689 | 0.02678922
135499/113 | control | Held noise removed | C | Cubic | 6 | free | 13 / 13 / 13 / 13 | 0.5010742 | 0.3559339 | 0.5170921 | 0.3934945 | -0.1451403 | -0.1235976 | 0.01601788 | 0.03756055 | 0.02154267 | -0.1343689 | 0.02678922
135499/113 | injected | Observed | N | nearest | 22 | fixed | 13 / 13 / 13 / 13 | -0.8876472 | -0.6863053 | -1.004907 | -0.8429849 | 0.2013419 | 0.1619223 | -0.1172601 | -0.1566796 | -0.03941955 | 0.1816321 | -0.1369698
135499/113 | injected | Observed | N | nearest | 22 | free | 13 / 24 / 13 / 13 | -0.8876472 | -0.7232759 | -1.004907 | -0.8429849 | 0.1643713 | 0.1619223 | -0.1172601 | -0.119709 | -0.002448927 | 0.1631468 | -0.1184845
135499/113 | injected | Observed | C | nearest | 22 | fixed | 13 / 13 / 13 / 13 | -0.9179347 | -0.7205677 | -1.031093 | -0.8713192 | 0.1973669 | 0.1597737 | -0.1131582 | -0.1507515 | -0.03759329 | 0.1785703 | -0.1319548
135499/113 | injected | Observed | C | nearest | 22 | free | 13 / 13 / 13 / 13 | -0.9179347 | -0.7205677 | -1.031093 | -0.8713192 | 0.1973669 | 0.1597737 | -0.1131582 | -0.1507515 | -0.03759329 | 0.1785703 | -0.1319548
135499/113 | injected | Held noise removed | N | nearest | 22 | fixed | 39 / 39 / 39 / 39 | -1.24363 | -1.0536 | -1.230158 | -1.095201 | 0.19003 | 0.1349577 | 0.01347193 | -0.04160037 | -0.0550723 | 0.1624939 | -0.01406422
135499/113 | injected | Held noise removed | N | nearest | 22 | free | 39 / 44 / 6 / 44 | -1.24363 | -1.09815 | -1.259892 | -1.127433 | 0.1454801 | 0.1324589 | -0.01626205 | -0.02928324 | -0.01302119 | 0.1389695 | -0.02277265
135499/113 | injected | Held noise removed | C | nearest | 22 | fixed | 39 / 39 / 39 / 39 | -1.199805 | -1.002254 | -1.185874 | -1.04363 | 0.1975508 | 0.1422448 | 0.01393054 | -0.04137545 | -0.05530599 | 0.1698978 | -0.01372246
135499/113 | injected | Held noise removed | C | nearest | 22 | free | 39 / 44 / 6 / 44 | -1.199805 | -1.070283 | -1.283933 | -1.097091 | 0.1295219 | 0.1868427 | -0.08412845 | -0.02680764 | 0.0573208 | 0.1581823 | -0.05546804
135499/114 | control | Observed | N | Native | 15 | fixed | 14 / 14 / 14 / 14 | 0.0859004 | 0.2553727 | 0.2186205 | 0.3683606 | 0.1694723 | 0.14974 | 0.1327201 | 0.1129879 | -0.01973226 | 0.1596062 | 0.122854
135499/114 | control | Observed | N | Native | 15 | free | 14 / 21 / 21 / 22 | 0.0859004 | 0.1660118 | 0.03812356 | 0.004032116 | 0.08011137 | -0.03409144 | -0.04777685 | -0.1619797 | -0.1142028 | 0.02300996 | -0.1048783
135499/114 | control | Observed | N | Cubic | 15 | fixed | 14 / 14 / 14 / 14 | 0.0859004 | 0.2553727 | 0.2186205 | 0.3683606 | 0.1694723 | 0.14974 | 0.1327201 | 0.1129879 | -0.01973226 | 0.1596062 | 0.122854
135499/114 | control | Observed | N | Cubic | 15 | free | 14 / 21 / 21 / 22 | 0.0859004 | 0.1660118 | 0.03812356 | 0.004032116 | 0.08011137 | -0.03409144 | -0.04777685 | -0.1619797 | -0.1142028 | 0.02300996 | -0.1048783
135499/114 | control | Observed | C | Native | 15 | fixed | 14 / 14 / 14 / 14 | 0.04697217 | 0.2176719 | 0.1863803 | 0.3348658 | 0.1706998 | 0.1484854 | 0.1394082 | 0.1171938 | -0.02221436 | 0.1595926 | 0.128301
135499/114 | control | Observed | C | Native | 15 | free | 14 / 21 / 21 / 21 | 0.04697217 | 0.1357288 | 0.01321603 | -0.007895927 | 0.08875659 | -0.02111196 | -0.03375614 | -0.1436247 | -0.1098685 | 0.03382232 | -0.08869041
135499/114 | control | Observed | C | Cubic | 15 | fixed | 14 / 14 / 14 / 14 | 0.04697217 | 0.2176719 | 0.1863803 | 0.3348658 | 0.1706998 | 0.1484854 | 0.1394082 | 0.1171938 | -0.02221436 | 0.1595926 | 0.128301
135499/114 | control | Observed | C | Cubic | 15 | free | 14 / 21 / 21 / 21 | 0.04697217 | 0.1357288 | 0.01321603 | -0.007895927 | 0.08875659 | -0.02111196 | -0.03375614 | -0.1436247 | -0.1098685 | 0.03382232 | -0.08869041
135499/114 | control | Held noise removed | N | Native | 15 | fixed | 14 / 14 / 14 / 14 | -0.1495471 | -0.0193063 | -0.007552216 | 0.1029449 | 0.1302408 | 0.1104971 | 0.1419949 | 0.1222512 | -0.01974368 | 0.120369 | 0.132123
135499/114 | control | Held noise removed | N | Native | 15 | free | 14 / 14 / 14 / 21 | -0.1495471 | -0.0193063 | -0.007552216 | 0.0342796 | 0.1302408 | 0.04183181 | 0.1419949 | 0.0535859 | -0.08840898 | 0.0860363 | 0.09779039
135499/114 | control | Held noise removed | N | Cubic | 15 | fixed | 14 / 14 / 14 / 14 | -0.1495471 | -0.0193063 | -0.007552216 | 0.1029449 | 0.1302408 | 0.1104971 | 0.1419949 | 0.1222512 | -0.01974368 | 0.120369 | 0.132123
135499/114 | control | Held noise removed | N | Cubic | 15 | free | 14 / 14 / 14 / 21 | -0.1495471 | -0.0193063 | -0.007552216 | 0.0342796 | 0.1302408 | 0.04183181 | 0.1419949 | 0.0535859 | -0.08840898 | 0.0860363 | 0.09779039
135499/114 | control | Held noise removed | C | Native | 15 | fixed | 14 / 14 / 14 / 14 | -0.1905501 | -0.0589384 | -0.04167631 | 0.0678387 | 0.1316117 | 0.109515 | 0.1488738 | 0.1267771 | -0.02209671 | 0.1205634 | 0.1378255
135499/114 | control | Held noise removed | C | Native | 15 | free | 14 / 14 / 14 / 21 | -0.1905501 | -0.0589384 | -0.04167631 | 0.004641725 | 0.1316117 | 0.04631804 | 0.1488738 | 0.06358013 | -0.08529368 | 0.08896488 | 0.106227
135499/114 | control | Held noise removed | C | Cubic | 15 | fixed | 14 / 14 / 14 / 14 | -0.1905501 | -0.0589384 | -0.04167631 | 0.0678387 | 0.1316117 | 0.109515 | 0.1488738 | 0.1267771 | -0.02209671 | 0.1205634 | 0.1378255
135499/114 | control | Held noise removed | C | Cubic | 15 | free | 14 / 14 / 14 / 21 | -0.1905501 | -0.0589384 | -0.04167631 | 0.004641725 | 0.1316117 | 0.04631804 | 0.1488738 | 0.06358013 | -0.08529368 | 0.08896488 | 0.106227
135499/114 | injected | Observed | N | nearest | 30 | fixed | 14 / 14 / 14 / 14 | -3.087218 | -2.877147 | -2.392845 | -2.168039 | 0.2100707 | 0.224806 | 0.6943726 | 0.7091078 | 0.01473528 | 0.2174384 | 0.7017402
135499/114 | injected | Observed | N | nearest | 30 | free | 14 / 14 / 14 / 14 | -3.087218 | -2.877147 | -2.392845 | -2.168039 | 0.2100707 | 0.224806 | 0.6943726 | 0.7091078 | 0.01473528 | 0.2174384 | 0.7017402
135499/114 | injected | Observed | C | nearest | 30 | fixed | 14 / 14 / 14 / 14 | -3.18464 | -2.987242 | -2.45848 | -2.245768 | 0.1973974 | 0.2127115 | 0.7261601 | 0.7414742 | 0.01531412 | 0.2050544 | 0.7338172
135499/114 | injected | Observed | C | nearest | 30 | free | 14 / 14 / 14 / 14 | -3.18464 | -2.987242 | -2.45848 | -2.245768 | 0.1973974 | 0.2127115 | 0.7261601 | 0.7414742 | 0.01531412 | 0.2050544 | 0.7338172
135499/114 | injected | Held noise removed | N | nearest | 30 | fixed | 14 / 14 / 14 / 14 | -3.245025 | -2.915803 | -2.557836 | -2.202893 | 0.3292218 | 0.3549427 | 0.6871892 | 0.7129101 | 0.02572085 | 0.3420823 | 0.7000496
135499/114 | injected | Held noise removed | N | nearest | 30 | free | 14 / 14 / 14 / 14 | -3.245025 | -2.915803 | -2.557836 | -2.202893 | 0.3292218 | 0.3549427 | 0.6871892 | 0.7129101 | 0.02572085 | 0.3420823 | 0.7000496
135499/114 | injected | Held noise removed | C | nearest | 30 | fixed | 14 / 14 / 14 / 14 | -3.33901 | -3.017252 | -2.62126 | -2.273833 | 0.3217576 | 0.3474272 | 0.7177493 | 0.7434189 | 0.0256696 | 0.3345924 | 0.7305841
135499/114 | injected | Held noise removed | C | nearest | 30 | free | 14 / 14 / 14 / 14 | -3.33901 | -3.017252 | -2.62126 | -2.273833 | 0.3217576 | 0.3474272 | 0.7177493 | 0.7434189 | 0.0256696 | 0.3345924 | 0.7305841
135499/199 | control | Observed | N | Native | 5 | fixed | 1 / 1 / 1 / 1 | 0.4179791 | 0.7081129 | 0.155766 | 0.4044702 | 0.2901337 | 0.2487043 | -0.2622131 | -0.3036426 | -0.04142948 | 0.269419 | -0.2829279
135499/199 | control | Observed | N | Native | 5 | free | 1 / 12 / 1 / 12 | 0.4179791 | 0.4080998 | 0.155766 | 0.3214884 | -0.009879348 | 0.1657225 | -0.2622131 | -0.08661133 | 0.1756018 | 0.07792156 | -0.1744122
135499/199 | control | Observed | N | Cubic | 5 | fixed | 1 / 1 / 1 / 1 | 0.4179791 | 0.7081129 | 0.155766 | 0.4044702 | 0.2901337 | 0.2487043 | -0.2622131 | -0.3036426 | -0.04142948 | 0.269419 | -0.2829279
135499/199 | control | Observed | N | Cubic | 5 | free | 1 / 12 / 1 / 12 | 0.4179791 | 0.4080998 | 0.155766 | 0.3214884 | -0.009879348 | 0.1657225 | -0.2622131 | -0.08661133 | 0.1756018 | 0.07792156 | -0.1744122
135499/199 | control | Observed | C | Native | 5 | fixed | 1 / 1 / 1 / 1 | 0.3664692 | 0.6503837 | 0.1253005 | 0.3720705 | 0.2839144 | 0.24677 | -0.2411688 | -0.2783132 | -0.03714443 | 0.2653422 | -0.259741
135499/199 | control | Observed | C | Native | 5 | free | 1 / 12 / 1 / 12 | 0.3664692 | 0.409585 | 0.1253005 | 0.3172314 | 0.0431158 | 0.1919309 | -0.2411688 | -0.09235364 | 0.1488151 | 0.1175234 | -0.1667612
135499/199 | control | Observed | C | Cubic | 5 | fixed | 1 / 1 / 1 / 1 | 0.3664692 | 0.6503837 | 0.1253005 | 0.3720705 | 0.2839144 | 0.24677 | -0.2411688 | -0.2783132 | -0.03714443 | 0.2653422 | -0.259741
135499/199 | control | Observed | C | Cubic | 5 | free | 1 / 12 / 1 / 12 | 0.3664692 | 0.409585 | 0.1253005 | 0.3172314 | 0.0431158 | 0.1919309 | -0.2411688 | -0.09235364 | 0.1488151 | 0.1175234 | -0.1667612
135499/199 | control | Held noise removed | N | Native | 5 | fixed | 12 / 12 / 12 / 12 | 0.3609115 | -0.001226726 | 0.289391 | -0.07882587 | -0.3621382 | -0.3682169 | -0.07152046 | -0.07759914 | -0.006078676 | -0.3651776 | -0.0745598
135499/199 | control | Held noise removed | N | Native | 5 | free | 12 / 12 / 1 / 12 | 0.3609115 | -0.001226726 | 0.2750154 | -0.07882587 | -0.3621382 | -0.3538413 | -0.08589612 | -0.07759914 | 0.008296977 | -0.3579897 | -0.08174763
135499/199 | control | Held noise removed | N | Cubic | 5 | fixed | 12 / 12 / 12 / 12 | 0.3609115 | -0.001226726 | 0.289391 | -0.07882587 | -0.3621382 | -0.3682169 | -0.07152046 | -0.07759914 | -0.006078676 | -0.3651776 | -0.0745598
135499/199 | control | Held noise removed | N | Cubic | 5 | free | 12 / 12 / 1 / 12 | 0.3609115 | -0.001226726 | 0.2750154 | -0.07882587 | -0.3621382 | -0.3538413 | -0.08589612 | -0.07759914 | 0.008296977 | -0.3579897 | -0.08174763
135499/199 | control | Held noise removed | C | Native | 5 | fixed | 12 / 12 / 12 / 12 | 0.3496946 | -0.005678612 | 0.2761217 | -0.0873382 | -0.3553732 | -0.3634599 | -0.07357295 | -0.08165958 | -0.008086634 | -0.3594166 | -0.07761627
135499/199 | control | Held noise removed | C | Native | 5 | free | 12 / 12 / 1 / 12 | 0.3496946 | -0.005678612 | 0.2519486 | -0.0873382 | -0.3553732 | -0.3392867 | -0.09774608 | -0.08165958 | 0.01608649 | -0.34733 | -0.08970283
135499/199 | control | Held noise removed | C | Cubic | 5 | fixed | 12 / 12 / 12 / 12 | 0.3496946 | -0.005678612 | 0.2761217 | -0.0873382 | -0.3553732 | -0.3634599 | -0.07357295 | -0.08165958 | -0.008086634 | -0.3594166 | -0.07761627
135499/199 | control | Held noise removed | C | Cubic | 5 | free | 12 / 12 / 1 / 12 | 0.3496946 | -0.005678612 | 0.2519486 | -0.0873382 | -0.3553732 | -0.3392867 | -0.09774608 | -0.08165958 | 0.01608649 | -0.34733 | -0.08970283
135499/199 | injected | Observed | N | nearest | 33 | fixed | 5 / 5 / 5 / 5 | -2.643293 | -2.901018 | -2.227615 | -2.397463 | -0.2577254 | -0.1698477 | 0.415678 | 0.5035557 | 0.0878777 | -0.2137865 | 0.4596169
135499/199 | injected | Observed | N | nearest | 33 | free | 5 / 5 / 5 / 5 | -2.643293 | -2.901018 | -2.227615 | -2.397463 | -0.2577254 | -0.1698477 | 0.415678 | 0.5035557 | 0.0878777 | -0.2137865 | 0.4596169
135499/199 | injected | Observed | C | nearest | 33 | fixed | 5 / 5 / 5 / 5 | -2.477103 | -2.738771 | -2.100611 | -2.277383 | -0.2616683 | -0.1767718 | 0.3764918 | 0.4613883 | 0.08489651 | -0.2192201 | 0.4189401
135499/199 | injected | Observed | C | nearest | 33 | free | 5 / 5 / 5 / 5 | -2.477103 | -2.738771 | -2.100611 | -2.277383 | -0.2616683 | -0.1767718 | 0.3764918 | 0.4613883 | 0.08489651 | -0.2192201 | 0.4189401
135499/199 | injected | Held noise removed | N | nearest | 33 | fixed | 5 / 5 / 5 / 5 | -1.767113 | -1.90084 | -1.374703 | -1.422267 | -0.1337268 | -0.04756445 | 0.3924105 | 0.4785729 | 0.08616236 | -0.09064563 | 0.4354917
135499/199 | injected | Held noise removed | N | nearest | 33 | free | 5 / 5 / 5 / 12 | -1.767113 | -1.90084 | -1.374703 | -1.50511 | -0.1337268 | -0.1304076 | 0.3924105 | 0.3957297 | 0.003319194 | -0.1320672 | 0.3940701
135499/199 | injected | Held noise removed | C | nearest | 33 | fixed | 5 / 5 / 5 / 5 | -1.614253 | -1.751047 | -1.257581 | -1.310448 | -0.1367936 | -0.05286688 | 0.3566724 | 0.4405991 | 0.08392673 | -0.09483025 | 0.3986358
135499/199 | injected | Held noise removed | C | nearest | 33 | free | 5 / 5 / 5 / 12 | -1.614253 | -1.751047 | -1.257581 | -1.389878 | -0.1367936 | -0.132297 | 0.3566724 | 0.361169 | 0.004496563 | -0.1345453 | 0.3589207
38709/86 | injected | Observed | N | nearest | 1 | fixed | 6 / 6 / 6 / 6 | 0.6046288 | 0.1993094 | -0.2089112 | -0.6905713 | -0.4053194 | -0.4816601 | -0.81354 | -0.8898807 | -0.07634076 | -0.4434898 | -0.8517104
38709/86 | injected | Observed | N | nearest | 1 | free | 6 / 6 / 6 / 26 | 0.6046288 | 0.1993094 | -0.2089112 | -0.8481318 | -0.4053194 | -0.6392206 | -0.81354 | -1.047441 | -0.2339012 | -0.52227 | -0.9304906
38709/86 | injected | Observed | C | nearest | 1 | fixed | 6 / 6 / 6 / 6 | -0.7992544 | -1.2239 | -1.027098 | -1.487121 | -0.4246452 | -0.4600228 | -0.227844 | -0.2632216 | -0.03537763 | -0.442334 | -0.2455328
38709/86 | injected | Observed | C | nearest | 1 | free | 6 / 6 / 6 / 6 | -0.7992544 | -1.2239 | -1.027098 | -1.487121 | -0.4246452 | -0.4600228 | -0.227844 | -0.2632216 | -0.03537763 | -0.442334 | -0.2455328
38709/86 | injected | Held noise removed | N | nearest | 1 | fixed | 6 / 6 / 6 / 6 | 0.5784147 | 0.1785693 | -0.2476591 | -0.7209591 | -0.3998454 | -0.4732999 | -0.8260738 | -0.8995284 | -0.07345459 | -0.4365726 | -0.8628011
38709/86 | injected | Held noise removed | N | nearest | 1 | free | 6 / 6 / 6 / 6 | 0.5784147 | 0.1785693 | -0.2476591 | -0.7209591 | -0.3998454 | -0.4732999 | -0.8260738 | -0.8995284 | -0.07345459 | -0.4365726 | -0.8628011
38709/86 | injected | Held noise removed | C | nearest | 1 | fixed | 6 / 6 / 6 / 6 | -0.8170924 | -1.241163 | -1.043181 | -1.50381 | -0.4240709 | -0.4606289 | -0.2260883 | -0.2626463 | -0.03655805 | -0.4423499 | -0.2443673
38709/86 | injected | Held noise removed | C | nearest | 1 | free | 6 / 6 / 6 / 6 | -0.8170924 | -1.241163 | -1.043181 | -1.50381 | -0.4240709 | -0.4606289 | -0.2260883 | -0.2626463 | -0.03655805 | -0.4423499 | -0.2443673
38709/167 | control | Observed | N | Native | 44 | fixed | 43 / 43 / 43 / 43 | 0.6378812 | 0.1925995 | -0.2145067 | -0.6825719 | -0.4452817 | -0.4680652 | -0.8523879 | -0.8751714 | -0.02278355 | -0.4566735 | -0.8637797
38709/167 | control | Observed | N | Native | 44 | free | 43 / 43 / 43 / 43 | 0.6378812 | 0.1925995 | -0.2145067 | -0.6825719 | -0.4452817 | -0.4680652 | -0.8523879 | -0.8751714 | -0.02278355 | -0.4566735 | -0.8637797
38709/167 | control | Observed | N | Cubic | 43 | fixed | 44 / 44 / 44 / 44 | -0.6378812 | -0.1925995 | 0.2145067 | 0.6825719 | 0.4452817 | 0.4680652 | 0.8523879 | 0.8751714 | 0.02278355 | 0.4566735 | 0.8637797
38709/167 | control | Observed | N | Cubic | 43 | free | 44 / 44 / 44 / 44 | -0.6378812 | -0.1925995 | 0.2145067 | 0.6825719 | 0.4452817 | 0.4680652 | 0.8523879 | 0.8751714 | 0.02278355 | 0.4566735 | 0.8637797
38709/167 | control | Observed | C | Native | 44 | fixed | 43 / 43 / 43 / 43 | 0.5872696 | 0.1254957 | -0.2684595 | -0.7482862 | -0.4617739 | -0.4798267 | -0.8557291 | -0.8737819 | -0.0180528 | -0.4708003 | -0.8647555
38709/167 | control | Observed | C | Native | 44 | free | 43 / 43 / 43 / 43 | 0.5872696 | 0.1254957 | -0.2684595 | -0.7482862 | -0.4617739 | -0.4798267 | -0.8557291 | -0.8737819 | -0.0180528 | -0.4708003 | -0.8647555
38709/167 | control | Observed | C | Cubic | 43 | fixed | 44 / 44 / 44 / 44 | -0.5872696 | -0.1254957 | 0.2684595 | 0.7482862 | 0.4617739 | 0.4798267 | 0.8557291 | 0.8737819 | 0.0180528 | 0.4708003 | 0.8647555
38709/167 | control | Observed | C | Cubic | 43 | free | 44 / 44 / 44 / 44 | -0.5872696 | -0.1254957 | 0.2684595 | 0.7482862 | 0.4617739 | 0.4798267 | 0.8557291 | 0.8737819 | 0.0180528 | 0.4708003 | 0.8647555
38709/167 | control | Held noise removed | N | Native | 44 | fixed | 43 / 43 / 43 / 43 | 0.5582679 | 0.09462916 | -0.2802783 | -0.7694727 | -0.4636387 | -0.4891944 | -0.8385462 | -0.8641018 | -0.02555564 | -0.4764166 | -0.851324
38709/167 | control | Held noise removed | N | Native | 44 | free | 43 / 43 / 43 / 43 | 0.5582679 | 0.09462916 | -0.2802783 | -0.7694727 | -0.4636387 | -0.4891944 | -0.8385462 | -0.8641018 | -0.02555564 | -0.4764166 | -0.851324
38709/167 | control | Held noise removed | N | Cubic | 43 | fixed | 44 / 44 / 44 / 44 | -0.5582679 | -0.09462916 | 0.2802783 | 0.7694727 | 0.4636387 | 0.4891944 | 0.8385462 | 0.8641018 | 0.02555564 | 0.4764166 | 0.851324
38709/167 | control | Held noise removed | N | Cubic | 43 | free | 44 / 44 / 44 / 44 | -0.5582679 | -0.09462916 | 0.2802783 | 0.7694727 | 0.4636387 | 0.4891944 | 0.8385462 | 0.8641018 | 0.02555564 | 0.4764166 | 0.851324
38709/167 | control | Held noise removed | C | Native | 44 | fixed | 43 / 43 / 43 / 43 | 0.5063007 | 0.02657423 | -0.3350308 | -0.8355753 | -0.4797264 | -0.5005445 | -0.8413315 | -0.8621495 | -0.02081805 | -0.4901355 | -0.8517405
38709/167 | control | Held noise removed | C | Native | 44 | free | 43 / 43 / 43 / 43 | 0.5063007 | 0.02657423 | -0.3350308 | -0.8355753 | -0.4797264 | -0.5005445 | -0.8413315 | -0.8621495 | -0.02081805 | -0.4901355 | -0.8517405
38709/167 | control | Held noise removed | C | Cubic | 43 | fixed | 44 / 44 / 44 / 44 | -0.5063007 | -0.02657423 | 0.3350308 | 0.8355753 | 0.4797264 | 0.5005445 | 0.8413315 | 0.8621495 | 0.02081805 | 0.4901355 | 0.8517405
38709/167 | control | Held noise removed | C | Cubic | 43 | free | 44 / 44 / 44 / 44 | -0.5063007 | -0.02657423 | 0.3350308 | 0.8355753 | 0.4797264 | 0.5005445 | 0.8413315 | 0.8621495 | 0.02081805 | 0.4901355 | 0.8517405
38709/167 | injected | Observed | N | nearest | 6 | fixed | 44 / 44 / 44 / 44 | -30.81332 | -33.88299 | -29.70478 | -32.72629 | -3.069671 | -3.021518 | 1.108541 | 1.156694 | 0.04815295 | -3.045595 | 1.132618
38709/167 | injected | Observed | N | nearest | 6 | free | 44 / 44 / 44 / 43 | -30.81332 | -33.88299 | -29.70478 | -33.1107 | -3.069671 | -3.40592 | 1.108541 | 0.7722924 | -0.3362488 | -3.237796 | 0.9404168
38709/167 | injected | Observed | C | nearest | 6 | fixed | 44 / 44 / 44 / 44 | -30.87131 | -33.99807 | -29.7754 | -32.828 | -3.126759 | -3.052604 | 1.095919 | 1.170073 | 0.07415486 | -3.089681 | 1.132996
38709/167 | injected | Observed | C | nearest | 6 | free | 44 / 44 / 44 / 43 | -30.87131 | -33.99807 | -29.7754 | -33.2702 | -3.126759 | -3.49481 | 1.095919 | 0.7278678 | -0.3680508 | -3.310784 | 0.9118932
38709/167 | injected | Held noise removed | N | nearest | 6 | fixed | 44 / 44 / 44 / 44 | -30.36303 | -33.30049 | -29.23337 | -32.10247 | -2.93746 | -2.8691 | 1.129661 | 1.198021 | 0.06836 | -2.90328 | 1.163841
38709/167 | injected | Held noise removed | N | nearest | 6 | free | 44 / 44 / 44 / 43 | -30.36303 | -33.30049 | -29.23337 | -32.54585 | -2.93746 | -3.312478 | 1.129661 | 0.7546428 | -0.3750185 | -3.124969 | 0.942152
38709/167 | injected | Held noise removed | C | nearest | 6 | fixed | 44 / 44 / 44 / 44 | -30.42021 | -33.41468 | -29.3044 | -32.20387 | -2.994474 | -2.899473 | 1.115806 | 1.210808 | 0.0950016 | -2.946973 | 1.163307
38709/167 | injected | Held noise removed | C | nearest | 6 | free | 44 / 44 / 43 / 43 | -30.42021 | -33.41468 | -29.33396 | -32.706 | -2.994474 | -3.372036 | 1.086244 | 0.7086813 | -0.3775623 | -3.183255 | 0.8974624
38709/210 | control | Observed | N | Native | 38 | fixed | 22 / 22 / 22 / 22 | -0.08422449 | 0.5340416 | -0.006583918 | 0.6806232 | 0.6182661 | 0.6872071 | 0.07764057 | 0.1465816 | 0.06894101 | 0.6527366 | 0.1121111
38709/210 | control | Observed | N | Native | 38 | free | 22 / 37 / 21 / 44 | -0.08422449 | 0.08966393 | -0.01965047 | -0.1983422 | 0.1738884 | -0.1786917 | 0.06457402 | -0.2880061 | -0.3525801 | -0.002401652 | -0.1117161
38709/210 | control | Observed | N | Cubic | 37 | fixed | 22 / 22 / 22 / 22 | -0.3028188 | 0.4443777 | -0.1377238 | 0.7360785 | 0.7471965 | 0.8738023 | 0.1650951 | 0.2917009 | 0.1266058 | 0.8104994 | 0.228398
38709/210 | control | Observed | N | Cubic | 37 | free | 22 / 38 / 21 / 44 | -0.3028188 | -0.08966393 | -0.1507903 | -0.1428868 | 0.2131549 | 0.007903491 | 0.1520285 | -0.05322291 | -0.2052514 | 0.1105292 | 0.0494028
38709/210 | control | Observed | C | Native | 38 | fixed | 30 / 30 / 30 / 30 | -0.0649923 | 0.1961012 | 0.03740089 | 0.3897934 | 0.2610935 | 0.3523925 | 0.1023932 | 0.1936922 | 0.09129898 | 0.306743 | 0.1480427
38709/210 | control | Observed | C | Native | 38 | free | 30 / 37 / 22 / 44 | -0.0649923 | 0.0315457 | 0.01223301 | -0.1751267 | 0.096538 | -0.1873597 | 0.0772253 | -0.2066724 | -0.2838977 | -0.04541085 | -0.06472355
38709/210 | control | Observed | C | Cubic | 37 | fixed | 30 / 30 / 30 / 30 | -0.2442541 | 0.1645555 | -0.08322733 | 0.4709964 | 0.4088097 | 0.5542237 | 0.1610268 | 0.3064409 | 0.145414 | 0.4815167 | 0.2337338
38709/210 | control | Observed | C | Cubic | 37 | free | 30 / 38 / 38 / 44 | -0.2442541 | -0.0315457 | -0.1206282 | -0.09392372 | 0.2127084 | 0.0267045 | 0.1236259 | -0.06237802 | -0.1860039 | 0.1197065 | 0.03062395
38709/210 | control | Held noise removed | N | Native | 38 | fixed | 37 / 37 / 37 / 37 | -0.04728026 | -0.1371603 | -0.125575 | -0.2689778 | -0.08988009 | -0.1434028 | -0.07829473 | -0.1318175 | -0.05352273 | -0.1166415 | -0.1050561
38709/210 | control | Held noise removed | N | Native | 38 | free | 37 / 37 / 37 / 43 | -0.04728026 | -0.1371603 | -0.125575 | -0.6194154 | -0.08988009 | -0.4938405 | -0.07829473 | -0.4822551 | -0.4039604 | -0.2918603 | -0.2802749
38709/210 | control | Held noise removed | N | Cubic | 37 | fixed | 38 / 38 / 38 / 38 | 0.04728026 | 0.1371603 | 0.125575 | 0.2689778 | 0.08988009 | 0.1434028 | 0.07829473 | 0.1318175 | 0.05352273 | 0.1166415 | 0.1050561
38709/210 | control | Held noise removed | N | Cubic | 37 | free | 38 / 44 / 44 / 43 | 0.04728026 | 0.02400093 | 0.02518223 | -0.3504376 | -0.02327933 | -0.3756199 | -0.02209803 | -0.3744386 | -0.3523405 | -0.1994496 | -0.1982683
38709/210 | control | Held noise removed | C | Native | 38 | fixed | 37 / 37 / 37 / 37 | -0.092859 | -0.1993584 | -0.1407251 | -0.2963459 | -0.1064994 | -0.1556208 | -0.04786608 | -0.09698753 | -0.04912144 | -0.1310601 | -0.07242681
38709/210 | control | Held noise removed | C | Native | 38 | free | 37 / 37 / 37 / 43 | -0.092859 | -0.1993584 | -0.1407251 | -0.6235991 | -0.1064994 | -0.482874 | -0.04786608 | -0.4242408 | -0.3763747 | -0.2946867 | -0.2360534
38709/210 | control | Held noise removed | C | Cubic | 37 | fixed | 38 / 38 / 38 / 38 | 0.092859 | 0.1993584 | 0.1407251 | 0.2963459 | 0.1064994 | 0.1556208 | 0.04786608 | 0.09698753 | 0.04912144 | 0.1310601 | 0.07242681
38709/210 | control | Held noise removed | C | Cubic | 37 | free | 38 / 43 / 44 / 43 | 0.092859 | 0.1120323 | 0.05303023 | -0.3272532 | 0.01917329 | -0.3802835 | -0.03982877 | -0.4392855 | -0.3994567 | -0.1805551 | -0.2395571
38709/210 | injected | Observed | N | nearest | 10 | fixed | 22 / 22 / 22 / 22 | -0.8387578 | -0.6713284 | -0.7047626 | -0.7106779 | 0.1674294 | -0.005915345 | 0.1339952 | -0.03934957 | -0.1733448 | 0.08075704 | 0.04732282
38709/210 | injected | Observed | N | nearest | 10 | free | 22 / 22 / 44 / 44 | -0.8387578 | -0.6713284 | -1.039521 | -1.464029 | 0.1674294 | -0.4245085 | -0.200763 | -0.7927009 | -0.5919379 | -0.1285395 | -0.4967319
38709/210 | injected | Observed | C | nearest | 10 | fixed | 22 / 22 / 22 / 22 | -0.8212648 | -0.6635812 | -0.6915519 | -0.7013152 | 0.1576836 | -0.009763278 | 0.1297129 | -0.037734 | -0.1674469 | 0.07396017 | 0.04598944
38709/210 | injected | Observed | C | nearest | 10 | free | 22 / 22 / 44 / 44 | -0.8212648 | -0.6635812 | -1.032869 | -1.43568 | 0.1576836 | -0.4028105 | -0.2116047 | -0.7720988 | -0.5604942 | -0.1225635 | -0.4918518
38709/210 | injected | Held noise removed | N | nearest | 10 | fixed | 44 / 44 / 44 / 44 | -1.651422 | -1.2961 | -2.04674 | -2.276065 | 0.3553212 | -0.2293259 | -0.395318 | -0.9799651 | -0.5846471 | 0.06299767 | -0.6876415
38709/210 | injected | Held noise removed | N | nearest | 10 | free | 44 / 44 / 44 / 44 | -1.651422 | -1.2961 | -2.04674 | -2.276065 | 0.3553212 | -0.2293259 | -0.395318 | -0.9799651 | -0.5846471 | 0.06299767 | -0.6876415
38709/210 | injected | Held noise removed | C | nearest | 10 | fixed | 43 / 43 / 43 / 43 | -1.591029 | -1.248363 | -1.918299 | -2.155999 | 0.3426665 | -0.2376994 | -0.3272701 | -0.907636 | -0.5803659 | 0.05248352 | -0.6174531
38709/210 | injected | Held noise removed | C | nearest | 10 | free | 43 / 43 / 44 / 44 | -1.591029 | -1.248363 | -2.023467 | -2.23426 | 0.3426665 | -0.2107927 | -0.4324377 | -0.9858969 | -0.5534592 | 0.06593686 | -0.7091673
