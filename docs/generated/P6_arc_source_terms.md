# D-393 · Removing simulated errors from the score maps

[Design](../research/P6_arc_source_terms.md) · [Terms](../../results/p6/s3_arc_source_design_v1.json) · [Measured bounds](P6_arc_source_hull.md)

Simulation-only interventions. Each label names the errors retained. All scores keep their signed injection term and template penalty. Fits still depend on noise. Weights in the diagnostic bound can differ by site. No blind location or alarm test.

## Nearby sites

Errors kept | Family | Single map possible | Blend possible | Ruled out | Unresolved | Shared rival
--- | --- | ---: | ---: | ---: | ---: | ---:
Both | Native | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Both | Whole | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Both | Full | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Noise only | Native | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Noise only | Whole | 0/3 | 1/3 | 2/3 | 0/3 | 2/3
Noise only | Full | 0/3 | 1/3 | 2/3 | 0/3 | 2/3
Smooth only | Native | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Smooth only | Whole | 0/3 | 0/3 | 3/3 | 0/3 | 3/3
Smooth only | Full | 0/3 | 0/3 | 3/3 | 0/3 | 2/3
Neither | Native | 2/3 | 2/3 | 1/3 | 0/3 | 1/3
Neither | Whole | 2/3 | 2/3 | 1/3 | 0/3 | 1/3
Neither | Full | 2/3 | 2/3 | 1/3 | 0/3 | 1/3

## All sites with the full family

Best single and blend bounds are nearest minus strongest rival. The last columns count unique nearest wins and increases in the matched control peak relative to the measured control with that same map. The maps share pixels and fits.

Site | Nearby | Errors kept | Best single | Lower | Upper | Shared rivals | Wins | Controls up
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Both | -3.18621 | -2.960142 | -2.960142 | 29 | 0/128 | 0/128
40818/147 | False | Noise only | -0.1278534 | -0.1278534 | -0.1278534 | 2 | 0/128 | 40/128
40818/147 | False | Smooth only | -3.602321 | -3.364114 | -3.364114 | 30 | 0/128 | 32/128
40818/147 | False | Neither | -0.05027814 | -0.05027814 | -0.05027814 | 9 | 0/128 | 40/128
40818/162 | False | Both | -1.49422 | -1.49422 | -1.49422 | 25 | 0/128 | 0/128
40818/162 | False | Noise only | -0.4306101 | -0.4306101 | -0.4306101 | 44 | 0/128 | 0/128
40818/162 | False | Smooth only | -1.284967 | -1.284967 | -1.284967 | 20 | 0/128 | 56/128
40818/162 | False | Neither | -0.1941419 | -0.1941419 | -0.1941419 | 44 | 0/128 | 0/128
135499/113 | True | Both | -0.1346586 | -0.1346586 | -0.1346586 | 2 | 0/128 | 0/128
135499/113 | True | Noise only | -0.01418633 | -0.01418633 | -0.01418633 | 2 | 0/128 | 32/128
135499/113 | True | Smooth only | -0.04032757 | -0.02808622 | -0.02808622 | 0 | 0/128 | 0/128
135499/113 | True | Neither | 0.01953615 | 0.0200468 | 0.0200468 | 0 | 128/128 | 0/128
135499/114 | True | Both | -1.164607 | -1.164607 | -1.164607 | 15 | 0/128 | 0/128
135499/114 | True | Noise only | -0.133746 | -0.133746 | -0.133746 | 6 | 0/128 | 0/128
135499/114 | True | Smooth only | -0.9886144 | -0.9886144 | -0.9886144 | 12 | 0/128 | 8/128
135499/114 | True | Neither | -0.006749357 | -0.006749357 | -0.006749357 | 1 | 0/128 | 0/128
135499/199 | False | Both | -1.088526 | -1.053796 | -1.053796 | 18 | 0/128 | 0/128
135499/199 | False | Noise only | -0.312268 | -0.312268 | -0.312268 | 26 | 0/128 | 0/128
135499/199 | False | Smooth only | -0.8003536 | -0.7371314 | -0.7371314 | 11 | 0/128 | 88/128
135499/199 | False | Neither | -0.001184251 | -0.001184251 | -0.001184251 | 1 | 0/128 | 0/128
38709/86 | False | Both | 0.2594225 | 0.2594225 | 0.2594225 | 0 | 8/128 | 0/128
38709/86 | False | Noise only | -0.01616026 | 0.03218585 | 0.03218585 | 0 | 0/128 | 128/128
38709/86 | False | Smooth only | -0.1355828 | -0.1355828 | -0.1355828 | 2 | 0/128 | 80/128
38709/86 | False | Neither | -0.001680899 | 0.02074014 | 0.02074014 | 0 | 0/128 | 128/128
38709/167 | False | Both | -27.95694 | -27.95694 | -27.95694 | 29 | 0/128 | 0/128
38709/167 | False | Noise only | -1.042485 | -1.042485 | -1.042485 | 21 | 0/128 | 4/128
38709/167 | False | Smooth only | -27.54511 | -27.54511 | -27.54511 | 29 | 0/128 | 0/128
38709/167 | False | Neither | -0.7216387 | -0.7216387 | -0.7216387 | 19 | 0/128 | 0/128
38709/210 | True | Both | -0.05765583 | -0.05765583 | -0.05765583 | 1 | 0/128 | 0/128
38709/210 | True | Noise only | -0.03797486 | 0.03303963 | 0.03303963 | 0 | 0/128 | 84/128
38709/210 | True | Smooth only | -0.1507491 | -0.09644914 | -0.09644914 | 1 | 0/128 | 75/128
38709/210 | True | Neither | 0.06690937 | 0.1270601 | 0.1270601 | 0 | 112/128 | 52/128
