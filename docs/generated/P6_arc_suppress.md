# Suppressing smooth-lens response directions

D-292 · [Source transfer](P6_arc_transfer.md). Estimated lens and source from each single exposure. Original uses the D-291 transferred pattern. Adjusted projects out smooth lens directions after the same transfer.

COSMOS | Method | Error (″) | Gap | Injection peak | Control peak | Near
---|---|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_suppress_v1_0.json) | original | 1.8454 | -4.0513 | +1.9762 | +1.4717 | no
[40818](../../results/p6/s3_arc_suppress_v1_0.json) | adjusted | 1.8454 | -4.6353 | +5.0290 | +3.0075 | no
[135499](../../results/p6/s3_arc_suppress_v1_1.json) | original | 1.8352 | -2.4160 | +0.5984 | +0.3167 | no
[135499](../../results/p6/s3_arc_suppress_v1_1.json) | adjusted | 1.8352 | -1.3679 | +2.7989 | +1.5650 | no
[38709](../../results/p6/s3_arc_suppress_v1_2.json) | original | 0.2817 | +0.1497 | -1.3373 | -1.2292 | yes
[38709](../../results/p6/s3_arc_suppress_v1_2.json) | adjusted | 0.1916 | +0.3046 | +3.0107 | +9.2015 | yes

Near means within 0.3 arcsec. Gap is best nearby minus best distant. Locations are forced. No alarm calibration.

## Direct source refits after scoring

COSMOS | Lens rank | Injection relative error | Cosine | Worst winner error | Minimum cosine
---|---:|---:|---:|---:|---:
40818 | 12 | 0.00048 | 1.000000 | 0.26538 | 0.968478
135499 | 12 | 0.00072 | 1.000000 | 0.00164 | 0.999999
38709 | 12 | 0.00290 | 0.999996 | 0.01427 | 0.999898

Errors compare the D-291 source transfer to a finite subtraction and new nonnegative source fit at fixed lens. Winners include both methods on both exposures. These checks do not validate finite changes of the lens.
