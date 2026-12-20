# Does the exact physical template win?

D-357 · [Archive](../../results/p6/s3_arc_oracle_grid_v1.json) · [Design](../research/P6_arc_response.md)

Selected simulations. The supplied center is excluded from every grid ranking. Its score is checked separately against the best grid trial. Every arm uses the same fitted exterior, residual and metric. Removing direct noise leaves the fit noise dependent.

Template | Terms | Nearest grid wins | Median winner distance (arcsec) | Supplied center beats grid
---|---|---:|---:|---:
native | All terms | 0/6 | 0.275069 | 0/6
native | No direct noise | 0/6 | 0.274264 | 0/6
native | No smooth mismatch | 0/6 | 0.237787 | 0/6
native | Signal only | 4/6 | 0.0324346 | 0/6
padded | All terms | 0/6 | 0.257783 | 0/6
padded | No direct noise | 0/6 | 0.274264 | 0/6
padded | No smooth mismatch | 0/6 | 0.237787 | 0/6
padded | Signal only | 4/6 | 0.0324346 | 0/6
fit_scan | All terms | 0/6 | 0.277438 | 0/6
fit_scan | No direct noise | 0/6 | 0.275069 | 0/6
fit_scan | No smooth mismatch | 0/6 | 0.234272 | 0/6
fit_scan | Signal only | 6/6 | 0.0159342 | 5/6
fit_profile | All terms | 0/6 | 0.277438 | 0/6
fit_profile | No direct noise | 0/6 | 0.275069 | 0/6
fit_profile | No smooth mismatch | 0/6 | 0.212548 | 0/6
fit_profile | Signal only | 5/6 | 0.0159342 | 4/6
true_scan | All terms | 0/6 | 0.277438 | 0/6
true_scan | No direct noise | 0/6 | 0.275069 | 0/6
true_scan | No smooth mismatch | 0/6 | 0.234272 | 0/6
true_scan | Signal only | 6/6 | 0.0159342 | 6/6
true_profile | All terms | 0/6 | 0.277438 | 0/6
true_profile | No direct noise | 0/6 | 0.275069 | 0/6
true_profile | No smooth mismatch | 0/6 | 0.234272 | 0/6
true_profile | Signal only | 6/6 | 0.0159342 | 6/6

## Supplied light, rays and profile

Distances in arcseconds. Positive gap means the supplied center scores higher than the grid maximum.

Galaxy | Stream | Site | Nearest | All terms winner | Signal only winner | All terms gap | Signal only gap
---|---|---:|---:|---:|---:|---:|---:
135499 | A | 113 | 0.0324346 | 0.234272 | 0.0324346 | -0.41556 | 0.00113893
135499 | A | 114 | 0.0157838 | 0.304233 | 0.0157838 | -0.978756 | 0.000185419
135499 | B | 113 | 0.0324346 | 0.274264 | 0.0324346 | -0.465625 | 0.000949126
135499 | B | 114 | 0.0157838 | 0.280612 | 0.0157838 | -0.50894 | 0.000191938
38709 | A | 210 | 0.0159342 | 0.304202 | 0.0159342 | -0.43593 | 0.00494212
38709 | B | 210 | 0.0159342 | 0.12822 | 0.0159342 | -0.198323 | 0.00407435
