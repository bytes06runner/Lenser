# Can an image-only lens restart reduce the false peaks?

D-303 · [Input controls](P6_arc_tail.md) · [Run](../../results/p6/s3_arc_starts_v1.json). Previously examined controls selected by the earlier search. Choose the smallest padded objective before scanning for a halo. A boundary case set an earlier cutoff.

COSMOS | Role | Original | Rigid | Flexible | Circular | Selected | Initial lens bound | Selected lens bound
---|---|---:|---:|---:|---:|---|---|---
17088 | boundary | 2329.0793 | 2329.8240 | 2330.0508 | 2327.8877 | circular | False | False
106815 | boundary | 1532.8484 | 1532.6969 | 1532.8142 | 4849.6462 | rigid | False | False
138303 | alarm | 15579.7262 | 2215.1334 | 2214.6074 | 2219.9228 | flexible | False | False
84163 | alarm | 6243.1778 | 1609.1076 | 1609.9939 | 1602.2768 | circular | False | False
142721 | alarm | 4479.9523 | 1241.1724 | 1241.2989 | 6083.4486 | rigid | False | False
43992 | alarm | 4888.5865 | 1718.7922 | 1719.7028 | 1719.3154 | rigid | False | False

The old site column uses the selected fit at the original mass and location. The new maximum allows any mass and location in the original search. MSE compares the fitted smooth image with the simulated mean in squared noise units. It does not enter selection.

COSMOS | Old maximum | Old site | New maximum | Old index | New index | Old MSE | New MSE
---|---:|---:|---:|---:|---:|---:|---:
17088 | 9.7448 | 9.5770 | 9.5770 | 105 | 105 | 0.32912 | 0.32987
106815 | 19.9338 | 21.1258 | 21.1258 | 170 | 170 | 0.29099 | 0.28944
138303 | 118.0122 | 0.0403 | 2.5101 | 171 | 82 | 7.02390 | 0.29232
84163 | 71.4215 | -1.5632 | 1.7997 | 233 | 19 | 2.54637 | 0.26385
142721 | 144.2696 | -6.9426 | 1.8767 | 235 | 248 | 2.23241 | 0.41057
43992 | 46.8806 | -1.0316 | 2.7190 | 43 | 8 | 1.79822 | 0.22389

Among 4 prior alarm controls, 4 have a lower maximum and 4 have a lower MSE. Median maximum 94.7168 → 2.1934. Median MSE 2.38939 → 0.27808. The old thresholds do not apply. No halo recovery or false alarm rate is estimated.
