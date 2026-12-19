# Can the fitted lens family describe the rays?

D-296 · [Original control peaks](P6_arc_swap.md) · [Archive](../../results/p6/s3_arc_geometry_v1.json). Hold each no-halo winner and its weighted template fixed. Refit the light for each geometry using the same noisy image, weights and source translation.

COSMOS | Noise | Unbounded outside | Fitted RMS (″) | Projected RMS (″) | Fitted term | Projected term | Supplied term | Fitted MSE | Projected MSE | Supplied MSE
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | False | 0.00205 | 0.00088 | 7.24929 | 6.69164 | 4.39018 | 0.26452 | 0.26324 | 0.25757
40818 | B | False | 0.00127 | 0.00088 | 5.54093 | 5.50899 | 3.44494 | 0.26559 | 0.26386 | 0.25788
135499 | A | False | 0.00236 | 0.00021 | 0.38012 | 0.32423 | 0.37141 | 0.25064 | 0.24399 | 0.24400
135499 | B | False | 0.00267 | 0.00021 | 1.16992 | 1.16159 | 0.79344 | 0.25077 | 0.24229 | 0.24215
38709 | A | False | 0.00186 | 0.00102 | 8.01197 | 7.90650 | 0.90938 | 0.21314 | 0.21936 | 0.20703
38709 | B | False | 0.00106 | 0.00102 | 2.58374 | 2.64450 | 1.82352 | 0.21331 | 0.21813 | 0.20472

RMS weights ray errors by positive simulated brightness and detector throughput. Projection approximates supplied deflections in the bounded isothermal angular basis by annular least squares. Term is the signed smooth mismatch along the old direction. MSE is the mean squared noise-weighted smooth image error. These are diagnostic substitutions with no new search or recalibrated scores.
