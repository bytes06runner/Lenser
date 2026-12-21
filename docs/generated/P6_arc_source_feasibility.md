# D-400 · Can scaling down errors restore a clear nearest win?

[Plan](../research/P6_arc_source_feasibility.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · [Endpoints](P6_arc_source_residuals.md)

Each optimum is a gap in normalized linear response. Positive permits a win, negative excludes one, and magnitudes up to 1e-07 are unresolved. Local includes rivals and zero. Clear adds all matched control positions. Smooth only and Noise only require a clear win with the other error unchanged. Together requires the same two fractions across nearby sites. Equal limit is the supremum of simultaneous equal fractions continuously clear from zero, N/A when the isolated response fails or is unresolved. The endpoint need not win. Blockers count individual constraints strictly violated throughout the square. This is an idealized bound with known signal and frozen fits.

Site | Nearby | Basis | Local | Clear | Smooth only | Noise only | Equal limit | Blockers | First blocker
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---
40818/147 | False | Native | -0.02733282 | -0.02733282 | -0.197352 | -6.157081 | N/A | 4 | 40818/147 trial 2
40818/147 | False | Cubic | -0.04046092 | -0.04046092 | -0.09567835 | -8.353931 | N/A | 3 | 40818/147 trial 2
40818/162 | False | Native | -0.2297417 | -0.2297417 | -1.391971 | -9.409259 | N/A | 55 | 40818/162 trial 0
40818/162 | False | Cubic | -0.2515643 | -0.2515643 | -1.080422 | -11.83105 | N/A | 57 | 40818/162 trial 0
135499/113 | True | Native | 0.04052227 | 0.04052227 | -0.2077664 | -1.661474 | 0.1507917 | 0 | none
135499/113 | True | Cubic | 0.04604703 | 0.04604703 | -0.331558 | -1.297952 | 0.1567712 | 0 | none
135499/114 | True | Native | -0.004741409 | -0.004741409 | -0.6650585 | -2.953517 | N/A | 0 | none
135499/114 | True | Cubic | 0.001629867 | 0.001629867 | -0.8445373 | -1.982287 | N/A | 0 | none
135499/199 | False | Native | -0.05132714 | -0.05132714 | -0.970341 | -1.815452 | N/A | 14 | 135499/199 trial 4
135499/199 | False | Cubic | -0.05714008 | -0.05714008 | -1.240989 | -1.387747 | N/A | 8 | 135499/199 trial 4
38709/86 | False | Native | -0.03349019 | -0.03349019 | -0.6134098 | -17.33302 | N/A | 1 | 38709/86 null
38709/86 | False | Cubic | -0.07679192 | -0.07679192 | -0.8342789 | -25.50797 | N/A | 2 | 38709/86 null
38709/167 | False | Native | -0.7600338 | -0.7600338 | -1.188562 | -30.30597 | N/A | 72 | 38709/167 null
38709/167 | False | Cubic | -0.9034155 | -0.9034155 | -1.512173 | -32.22643 | N/A | 73 | 38709/167 null
38709/210 | True | Native | 0.03799366 | 0.03799366 | -0.1506849 | -1.747418 | 0.09834404 | 0 | none
38709/210 | True | Cubic | 0.04488394 | 0.04488394 | -0.108687 | -1.370039 | 0.3398677 | 0 | none
Nearby together | True | Native | -0.004741409 | -0.004741409 | -0.6650585 | -2.953517 | N/A | 0 | none
Nearby together | True | Cubic | 0.001629867 | 0.001629867 | -0.8445373 | -1.99448 | N/A | 0 | none
