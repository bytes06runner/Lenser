# What changed when the injected image was refitted?

D-345 · [Archive](../../results/p6/s3_arc_bank_split_v1.json) · [Method](../research/P6_arc_bank_error.md) · Reused development disks only.

Contributions to the change in the D-343 high-overlap correction at the nearest trial. A positive total reduces the paired score difference. Fit includes the changed templates, filters, variance and exterior prediction. Counterfactual combinations are diagnostic only.

Galaxy | Stream | Site | Direct | Shot change | Mask | Fit | Total | Largest absolute
---|---|---|---:|---:|---:|---:|---:|---
135499 | A | 113 | 0.0003103 | -0.0000208 | 0.0000000 | 0.0300978 | 0.0303873 | fit
135499 | A | 114 | 0.0002651 | 0.0000188 | 0.0131272 | 0.0321053 | 0.0455165 | fit
135499 | B | 113 | 0.0005072 | -0.0000196 | 0.0169112 | 0.1112775 | 0.1286763 | fit
135499 | B | 114 | 0.0005080 | -0.0000146 | 0.0053486 | 0.0720918 | 0.0779339 | fit
38709 | A | 210 | 0.0014455 | 0.0001203 | -0.0274860 | -0.4213866 | -0.4473068 | fit
38709 | B | 210 | -0.0007346 | 0.0000907 | 0.0106345 | -0.1449634 | -0.1349727 | fit

## Use the entire pool instead of selecting donors

Screen **fail**. Lower smooth contrast error than all prior alternatives in 1/6 groups. Against unchanged scores, control peak no higher in 7/16, winner closer in 2/6, frozen response preserved in 2/6 and refit change preserved in 2/6.

Group | none | self | low | high | pool
---|---:|---:|---:|---:|---:
40818 A | 1.2672853 | 1.0800767 | 1.3251355 | 1.2334957 | 1.2243218
40818 B | 3.1336398 | 2.7570518 | 2.9354085 | 2.8593736 | 2.8327820
135499 A | 0.6112335 | 0.5220583 | 0.4078557 | 0.3847865 | 0.3724729
135499 B | 0.5755903 | 0.5076165 | 0.3886550 | 0.4077430 | 0.3970899
38709 A | 1.0482870 | 0.8981299 | 1.1815746 | 0.6343799 | 0.7503468
38709 B | 1.1364843 | 0.7924961 | 1.2355224 | 0.8990028 | 0.8555475
