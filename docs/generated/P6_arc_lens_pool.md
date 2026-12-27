# D-429 · Pool the pixel covariance within each scene

[Protocol](../research/P6_arc_lens_pool.md) · [D-428](P6_arc_lens_metric.md)

Existing simulated development disks. Native uses each exterior fit’s own covariance. Pool uses the mean over all exterior fits on that scene and disk. Neither uses the matched twin to score. A and B share clean hidden light and Pool also shares fitted weights. These are dependent comparisons. A nearest win requires a unique positive peak at the closest trial. A regional win uses the inherited radius. Clear is a nearest win above the matched control maximum and zero.


## Individual outcomes

Direct uses the known injection. Lift subtracts the control at the same target. Gap subtracts the strongest rival or zero from the full target. The control peak includes zero.

Disk | Nearby | Pair | Mode | Nearest | Leader | Rivals | Target | Gap | Direct | Lift | Control peak | Direct win | Nearest win | Regional | Clear
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | Native | 3 | 40 | 40 | -1.122661 | -10.99901 | 0.2595782 | 4.648128 | 2.882462 | False | False | False | False
40818/147 | False | A | Pool | 3 | 33 | 33 | 0.4683268 | -12.06589 | 0.2511189 | 4.735147 | 4.439258 | False | False | False | False
40818/147 | False | B | Native | 3 | 33 | 33 | 0.4061689 | -10.76432 | 0.2768087 | 2.600735 | 8.186908 | False | False | False | False
40818/147 | False | B | Pool | 3 | 33 | 33 | 0.8995694 | -10.60541 | 0.2435745 | 7.251601 | 5.516369 | False | False | False | False
40818/162 | False | A | Native | 6 | 11 | 11 | 0.7349229 | -9.387497 | -0.05333385 | -0.3220923 | 10.34271 | False | False | False | False
40818/162 | False | A | Pool | 6 | 11 | 11 | 0.7689966 | -8.550105 | -0.06097052 | -0.4189625 | 9.062492 | False | False | False | False
40818/162 | False | B | Native | 6 | 11 | 11 | 0.1384841 | -9.645688 | -0.06745086 | -0.3607275 | 10.11005 | False | False | False | False
40818/162 | False | B | Pool | 6 | 11 | 11 | 0.1195868 | -8.998742 | -0.05878382 | -0.576737 | 8.957132 | False | False | False | False
135499/113 | True | A | Native | 22 | 12 | 12 | -0.5081595 | -1.028722 | 0.5141731 | 0.4315086 | 0.5163709 | True | False | False | False
135499/113 | True | A | Pool | 22 | 12 | 12 | -0.2904189 | -0.6404722 | 0.4492889 | 0.6803345 | 0.2756771 | True | False | False | False
135499/113 | True | B | Native | 22 | 13 | 13 | -0.2319531 | -0.5182752 | 0.5410644 | 0.7901349 | 0.03229894 | True | False | True | False
135499/113 | True | B | Pool | 22 | 13 | 13 | 0.09244393 | -0.529805 | 0.4581985 | 0.6369012 | 0.3058536 | True | False | True | False
135499/114 | True | A | Native | 30 | 25 | 25 | 1.95729 | -1.262135 | 0.447205 | 1.48432 | 2.145538 | False | False | True | False
135499/114 | True | A | Pool | 30 | 25 | 25 | 1.196342 | -1.433809 | 0.370471 | 0.8802671 | 1.90487 | False | False | True | False
135499/114 | True | B | Native | 30 | 25 | 25 | 0.6383598 | -1.720264 | 0.4196057 | 0.451799 | 2.165593 | False | False | True | False
135499/114 | True | B | Pool | 30 | 25 | 25 | 1.310231 | -1.367845 | 0.380741 | 0.6962326 | 2.005246 | False | False | True | False
135499/199 | False | A | Native | 33 | 1 | 1 | 1.156003 | -2.20719 | 0.1478845 | 0.1301619 | 3.389372 | False | False | False | False
135499/199 | False | A | Pool | 33 | 1 | 1 | 0.920364 | -2.231041 | 0.1230952 | 0.1077619 | 3.095184 | False | False | False | False
135499/199 | False | B | Native | 33 | 1 | 1 | 0.2551224 | -2.125146 | 0.1282659 | 0.05532932 | 2.063614 | False | False | False | False
135499/199 | False | B | Pool | 33 | 1 | 1 | 0.1675706 | -2.481612 | 0.1185129 | 0.1074265 | 2.445369 | False | False | False | False
38709/86 | False | A | Native | 1 | none | zero | -24.86353 | -24.86353 | 0.07241062 | -0.5951088 | 0 | True | False | False | False
38709/86 | False | A | Pool | 1 | none | zero | -22.92339 | -22.92339 | -0.05626489 | -4.29481 | 0 | False | False | False | False
38709/86 | False | B | Native | 1 | none | zero | -26.02565 | -26.02565 | 0.06252385 | -1.624939 | 0 | False | False | False | False
38709/86 | False | B | Pool | 1 | none | zero | -21.60716 | -21.60716 | -0.05615661 | -3.022364 | 0 | False | False | False | False
38709/167 | False | A | Native | 6 | 43 | 43 | -30.76118 | -33.75391 | -0.212034 | -2.257191 | 3.918642 | False | False | False | False
38709/167 | False | A | Pool | 6 | 43 | 43 | -33.7732 | -35.68547 | -0.2603502 | -6.441622 | 7.967368 | False | False | False | False
38709/167 | False | B | Native | 6 | none | zero | -38.70615 | -38.70615 | -0.2557032 | -2.593097 | 0 | False | False | False | False
38709/167 | False | B | Pool | 6 | 43 | 43 | -32.08412 | -32.65978 | -0.2296642 | -6.23415 | 6.747855 | False | False | False | False
38709/210 | True | A | Native | 10 | 44 | 44 | -0.225454 | -1.432682 | 1.83398 | 2.192028 | 1.417955 | True | False | False | False
38709/210 | True | A | Pool | 10 | 43 | 43 | -0.4451199 | -1.04174 | 1.512294 | 1.700515 | 1.094979 | True | False | False | False
38709/210 | True | B | Native | 10 | 42 | 42 | -0.6322437 | -0.911752 | 1.69914 | 1.738581 | 0.4844152 | True | False | False | False
38709/210 | True | B | Pool | 10 | 43 | 43 | 0.05672986 | -0.3832604 | 1.531686 | 1.627288 | 0.8918287 | True | False | False | False

## Margin accounting

Pool minus Native. Compare the target with the original best rival. Average exact ties. Subtract the reopening cost to recover the actual margin change. Fixed direct and fixed smooth are target-minus-rival changes. The remaining columns measure changes at the target or control peak.

Disk | Nearby | Pair | Direct | Lift | Peak | Gap | Target | Fixed direct | Fixed smooth | Reopening cost
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | -0.008459298 | 0.08701891 | 1.556796 | -1.06688 | 1.590987 | -0.001158091 | -0.8337726 | 0.2319496
40818/147 | False | B | -0.03323417 | 4.650866 | -2.670538 | 0.1589166 | 0.4934004 | -0.01782585 | 0.1767424 | 0
40818/162 | False | A | -0.007636675 | -0.09687023 | -1.280222 | 0.8373918 | 0.0340737 | -0.002912926 | 0.8403047 | 0
40818/162 | False | B | 0.008667036 | -0.2160095 | -1.152918 | 0.6469456 | -0.01889732 | 0.008960558 | 0.6379851 | 0
135499/113 | True | A | -0.06488419 | 0.2488259 | -0.2406938 | 0.3882497 | 0.2177407 | -0.001786334 | 0.3900361 | 0
135499/113 | True | B | -0.08286588 | -0.1532338 | 0.2735547 | -0.01152978 | 0.324397 | -0.06210346 | 0.05057369 | 0
135499/114 | True | A | -0.07673397 | -0.6040527 | -0.2406676 | -0.1716738 | -0.7609477 | -0.01549641 | -0.1561774 | 0
135499/114 | True | B | -0.03886469 | 0.2444335 | -0.1603473 | 0.3524188 | 0.6718709 | -0.01032959 | 0.3627484 | 0
135499/199 | False | A | -0.02478927 | -0.02240001 | -0.2941887 | -0.02385092 | -0.235639 | -0.02696353 | 0.003112604 | 0
135499/199 | False | B | -0.009752934 | 0.05209716 | 0.381755 | -0.3564662 | -0.08755185 | -0.01430606 | -0.3421602 | 0
38709/86 | False | A | -0.1286755 | -3.699702 | 0 | 1.940139 | 1.940139 | -0.1286755 | 2.068814 | 0
38709/86 | False | B | -0.1186805 | -1.397425 | 0 | 4.418491 | 4.418491 | -0.1186805 | 4.537171 | 0
38709/167 | False | A | -0.04831629 | -4.184432 | 4.048727 | -1.931566 | -3.012014 | 0.001643536 | -1.933209 | 0
38709/167 | False | B | 0.02603901 | -3.641054 | 6.747855 | 6.046369 | 6.622026 | 0.02603901 | 6.595987 | 0.5756574
38709/210 | True | A | -0.3216862 | -0.4915125 | -0.3229753 | 0.3909427 | -0.2196659 | -0.2312703 | 0.7050594 | 0.08284631
38709/210 | True | B | -0.1674544 | -0.1112928 | 0.4074135 | 0.5284916 | 0.6889736 | -0.154857 | 0.7536032 | 0.0702546

## Nearest and regional results

Repeat requires both pairs on the same disk. Losses and gains count individual pairs against Native.

Group | Omit | Mode | Direct win | Nearest | Regional | Clear | Repeat nearest | Repeat clear | Nearest lost | Nearest gained | Regional lost | Regional gained
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | none | Native | 5/16 | 0/16 | 3/16 | 0/16 | 0/8 | 0/8 | 0/16 | 0/16 | 0/16 | 0/16
All | none | Pool | 4/16 | 0/16 | 3/16 | 0/16 | 0/8 | 0/8 | 0/16 | 0/16 | 0/16 | 0/16
All | 135499 | Native | 3/10 | 0/10 | 0/10 | 0/10 | 0/5 | 0/5 | 0/10 | 0/10 | 0/10 | 0/10
All | 135499 | Pool | 2/10 | 0/10 | 0/10 | 0/10 | 0/5 | 0/5 | 0/10 | 0/10 | 0/10 | 0/10
All | 38709 | Native | 2/10 | 0/10 | 3/10 | 0/10 | 0/5 | 0/5 | 0/10 | 0/10 | 0/10 | 0/10
All | 38709 | Pool | 2/10 | 0/10 | 3/10 | 0/10 | 0/5 | 0/5 | 0/10 | 0/10 | 0/10 | 0/10
All | 40818 | Native | 5/12 | 0/12 | 3/12 | 0/12 | 0/6 | 0/6 | 0/12 | 0/12 | 0/12 | 0/12
All | 40818 | Pool | 4/12 | 0/12 | 3/12 | 0/12 | 0/6 | 0/6 | 0/12 | 0/12 | 0/12 | 0/12
Nearby | none | Native | 4/6 | 0/6 | 3/6 | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/6 | 0/6
Nearby | none | Pool | 4/6 | 0/6 | 3/6 | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/6 | 0/6
Nearby | 135499 | Native | 2/2 | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 | 0/2 | 0/2 | 0/2 | 0/2
Nearby | 135499 | Pool | 2/2 | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 | 0/2 | 0/2 | 0/2 | 0/2
Nearby | 38709 | Native | 2/4 | 0/4 | 3/4 | 0/4 | 0/2 | 0/2 | 0/4 | 0/4 | 0/4 | 0/4
Nearby | 38709 | Pool | 2/4 | 0/4 | 3/4 | 0/4 | 0/2 | 0/2 | 0/4 | 0/4 | 0/4 | 0/4

## Mean changes

Signed changes, averaging pairs per disk, disks per galaxy and galaxies equally. Same definitions as the individual margin accounting.

Group | Omit | Direct | Lift | Peak | Gap | Target | Fixed direct | Fixed smooth | Reopening cost
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | none | -0.06209219 | -0.39568 | 0.2933395 | 0.6908097 | 0.7620647 | -0.04201059 | 0.792636 | 0.0598157
All | 135499 | -0.06831404 | -0.5739925 | 0.4633915 | 1.021452 | 1.132275 | -0.05210043 | 1.163276 | 0.08972356
All | 38709 | -0.02990713 | 0.5335982 | -0.4667425 | 0.08680904 | 0.273268 | -0.01253249 | 0.1283352 | 0.0289937
All | 40818 | -0.08805539 | -1.146646 | 0.8833694 | 0.9641679 | 0.8806516 | -0.06139884 | 1.086297 | 0.06072986
Nearby | none | -0.1552037 | -0.1837047 | -0.02490969 | 0.2995417 | 0.1739595 | -0.1077463 | 0.4455632 | 0.03827523
Nearby | 135499 | -0.2445703 | -0.3014026 | 0.0422191 | 0.4597172 | 0.2346538 | -0.1930636 | 0.7293313 | 0.07655046
Nearby | 38709 | -0.06583718 | -0.06600676 | -0.09203848 | 0.1393662 | 0.1132652 | -0.02242895 | 0.1617952 | 0

## Response checks

Counts of changes beyond the inherited tolerance. New repeat requires a repeated nearest win above control where Native lacked a repeated nearest win.

Group | Omit | Direct down | Lift down | Control up | Gap up | New repeat
--- | --- | --- | --- | --- | --- | ---
All | none | 14/16 | 11/16 | 6/16 | 10/16 | 0/8
All | 135499 | 8/10 | 8/10 | 4/10 | 8/10 | 0/5
All | 38709 | 9/10 | 5/10 | 3/10 | 5/10 | 0/5
All | 40818 | 11/12 | 9/12 | 5/12 | 7/12 | 0/6
Nearby | none | 6/6 | 4/6 | 2/6 | 4/6 | 0/3
Nearby | 135499 | 2/2 | 2/2 | 1/2 | 2/2 | 0/1
Nearby | 38709 | 4/4 | 2/4 | 1/4 | 2/4 | 0/2

## Screen

Every requirement must pass before independent development testing.

Requirement | Pass
--- | ---
New nearby repeated nearest above control | False
Keep nearby nearest wins | True
Keep nearby regional wins | True
Protect nearby signed direct target | False
Protect nearby paired lift | False
No increased control maximum anywhere | False
Nearby mean margin improves including omissions | True
Carry forward | False
