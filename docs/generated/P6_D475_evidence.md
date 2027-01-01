# Evidence for the anonymous draft · ICML and IAU working table

Internal source key only. Remove identifying links before anonymous circulation.
[Outline](../research/P6_D475_outline.md) · [Claim register](../claims.md)
· [P5 recheck](../audits/P5_recheck.md) · [P6 recheck](../audits/P6_recheck.md).

## A1 · Same images, different classifiers

[First evaluation](../../results/p5/descriptive_v1.json) · C017 · descriptive.
All numbers are fractions. The brightness-only logistic control used only
clean training statistics. Brackets give its 95% percentile interval
from 2,000 true-class-stratified lens resamples. Network entries
are ensemble accuracy estimates. These intervals do not test the difference
between classifiers. Reused sources can narrow lens-level intervals.
No brightness control is inferred for the fresh evaluation.

|Condition|Brightness only [interval]|resnet18_pt|resnet18_scratch|vit_tiny|
|---|---:|---:|---:|---:|
|R0|0.7877 [0.7791, 0.7965]|0.9848|0.9664|0.9760|
|F1_psf_0.2|0.5636 [0.5547, 0.5729]|0.5548|0.5679|0.7705|
|F1_psf_0.45|0.3332 [0.3329, 0.3333]|0.3333|0.3587|0.3333|
|F1_psf_0.6|0.3332 [0.3329, 0.3333]|0.3333|0.3379|0.3333|
|F2_noise_x2|0.3336 [0.3333, 0.3340]|0.6676|0.6479|0.7189|
|F2_noise_x4|0.3333 [0.3333, 0.3333]|0.3677|0.3359|0.3335|
|F2_noise_x8|0.3333 [0.3333, 0.3333]|0.3471|0.3333|0.3333|
|F3_lens_large|0.3656 [0.3555, 0.3760]|0.3988|0.4105|0.3655|
|F3_lens_medium|0.4032 [0.3928, 0.4135]|0.4211|0.4155|0.4007|
|F3_lens_small|0.4721 [0.4612, 0.4837]|0.4540|0.4495|0.4468|
|F4_cosmos|0.4808 [0.4699, 0.4921]|0.3923|0.3801|0.4236|
|F4_cosmos_twin|0.4128 [0.4017, 0.4228]|0.3488|0.3476|0.3560|
|F5_pyhalo_0.025|0.5723 [0.5659, 0.5788]|0.6615|0.6563|0.6583|
|F5_pyhalo_0.05|0.5723 [0.5657, 0.5785]|0.6615|0.6563|0.6583|
|F5_pyhalo_0.1|0.5723 [0.5657, 0.5788]|0.6615|0.6563|0.6584|
|F6_los_0.5|0.5624 [0.5556, 0.5693]|0.6307|0.6244|0.6339|
|F6_los_1|0.5509 [0.5441, 0.5579]|0.5888|0.5803|0.6065|
|F7_euclid_vis|0.3333 [0.3333, 0.3333]|0.3333|0.3333|0.3631|
|F7_hst_f160w|0.3333 [0.3333, 0.3333]|0.3333|0.3333|0.4275|
|R4a|0.3444 [0.3380, 0.3511]|0.3333|0.3391|0.3364|
|R4b|0.3219 [0.3148, 0.3288]|0.3333|0.3324|0.3339|

### Calibration under the original shifts

[Registered hypotheses](../preregistration.md) · [complete results](../../results/p5/confirmatory_v1.json) · C015.
Gap is confidence minus precision **among predictions of the class**.
P-1 combines loss of true vortex recall with growth in the vortex gap
under F3-large. Its interval describes the gap component. P-2 compares
that growth to CDM gap growth. P-3 compares refit and oracle S/N for
ranking correct answers. P-4 measures the change in the predicted CDM gap
on F5-fiducial. P-5 measures the vortex gap after temperature scaling on
F3-large. P-6 compares prior-aware S/N and confidence for ranking correct
answers pooled over CDM and vortex images. C2 tests the share of CDM
images below the refit S/N cutoff.

19 tests, Holm family level 0.05, 10,000
paired bootstrap resamples for applicable contrasts. Intervals are pointwise.
P-3 includes 26,000 lens-condition rows. The planned F2 subset
excluded 9,000 rows. Nonfinite exclusions numbered 0.
[Secondary index](../../results/p6/s3_d475_index_v1.json) ·
[underflow and missingness audit](../audits/P5_audit.md#low).
Resample lenses within class and keep repeated conditions together for
pooled analyses. The seed column counts members with the specified effect.
A dash indicates an inapplicable measure or missing interval. C2 uses an exact upper bound on the adjusted binomial tail.
Supported model comparisons reached the bootstrap resolution floor.
Adjusted p-values are rounded for display.

|Hypothesis|Model|Estimate [95% interval]|Holm p|Seeds|Supported|Nonfinite exclusions|
|---|---|---:|---:|---:|---|---:|
|C2|—|0.9984|&lt; 1e-300|—|True|0|
|P-1|resnet18_scratch|0.3325 [0.3013, 0.3640]|0.0018|5/5|True|—|
|P-1|resnet18_pt|0.3811 [0.3305, 0.4309]|0.0018|5/5|True|—|
|P-1|vit_tiny|0.1781 [0.1204, 0.2367]|0.0018|5/5|True|—|
|P-2|resnet18_scratch|-0.2089 [-0.2416, -0.1770]|1|0/5|False|—|
|P-2|resnet18_pt|-0.1839 [-0.2364, -0.1325]|1|0/5|False|—|
|P-2|vit_tiny|-0.4172 [-0.4755, -0.3587]|1|0/5|False|—|
|P-3|resnet18_scratch|0.2044 [0.1952, 0.2135]|0.0018|5/5|True|0|
|P-3|resnet18_pt|0.1660 [0.1576, 0.1744]|0.0018|5/5|True|0|
|P-3|vit_tiny|0.2456 [0.2363, 0.2551]|0.0018|5/5|True|0|
|P-4|resnet18_scratch|0.6875 [0.6608, 0.7157]|0.0018|5/5|True|—|
|P-4|resnet18_pt|0.7366 [0.6893, 0.7872]|0.0018|5/5|True|—|
|P-4|vit_tiny|0.7065 [0.6728, 0.7425]|0.0018|5/5|True|—|
|P-5|resnet18_scratch|0.3403 [0.3089, 0.3710]|0.0018|5/5|True|—|
|P-5|resnet18_pt|0.3781 [0.3267, 0.4285]|0.0018|5/5|True|—|
|P-5|vit_tiny|0.1730 [0.1151, 0.2312]|0.0018|5/5|True|—|
|P-6|resnet18_scratch|0.1642 [0.1440, 0.1847]|0.0018|5/5|True|0|
|P-6|resnet18_pt|0.1962 [0.1744, 0.2188]|0.0018|5/5|True|0|
|P-6|vit_tiny|0.0564 [0.0404, 0.0721]|0.0018|5/5|True|0|

## A2 · Fresh simulated evaluation

[C022–C024](../claims.md) · [registered replication](../../results/p6/stage2_stats_confirm_v1.json).
Lower multiclass Brier is better. The uniform forecast scores 2/3.
Count only conditions shared with the first evaluation. The original
pattern was post hoc. The fresh replication was prespecified and
descriptive. Conditions share examples and are not independent trials.

|Frozen ensemble|At or above uniform|Below uniform|
|---|---:|---|
|resnet18_pt|19/20|F2_noise_x2|
|resnet18_scratch|19/20|F2_noise_x2|
|vit_tiny|18/20|F1_psf_0.2, F2_noise_x2|

## A3 · Remedy decisions

[Predeclared rules](../preregistration_v2.md) · [all estimates and intervals](../../results/p6/stage2_stats_confirm_v1.json).
M0 is the fixed ensemble. M1 can decline an answer. M2 uses a last-layer
Laplace approximation. M4 calibrates before pooling. M5 randomizes training
conditions and M6 adds abstention to M5. Each tested remedy has
its own Holm family at 0.05/3 over matched comparisons.
Use 20,000 paired resamples stratified by class,
clustered by source on F4 and R4. Models are fixed. Require agreement
in at least four of five seeds for directional labels. Family counts below
apply the additional fix criteria. M1 and M6 use area under the generalized risk–coverage curve.
M5 and M6 counts cover unseen families only. M6 inherits the M5 clean gate.
M1 leaves probabilities unchanged and has no clean non-inferiority test.

|Method|Families fixed by architecture or unseen count|Clean gate|Overall criterion|
|---|---|---|---|
|M1|resnet18_pt 2, resnet18_scratch 2, vit_tiny 0|N/A|False|
|M2|resnet18_pt 0, resnet18_scratch 0, vit_tiny 0|True|False|
|M4|resnet18_pt 0, resnet18_scratch 0, vit_tiny 0|True|False|
|M5|0|False|False|
|M6|0|False|False|

M1 on F5-fiducial illustrates why conditional error needs coverage.
These are all-class summaries. Class composition is a separate
[post hoc audit, C023](../audits/P6_recheck.md), including clean CDM refusals.

|Model|Fraction answered|Error among answers|Error without abstention|
|---|---:|---:|---:|
|resnet18_pt|0.6167|0.00108|0.3380|
|resnet18_scratch|0.5735|0.00535|0.3428|
|vit_tiny|0.8857|0.36128|0.3427|

The following counts transcribe [the original audit, C023](../audits/P6_recheck.md)
via the [secondary index](../../scripts/s3_d475_index.py). They are
post hoc, without a new analysis of predictions. Clean percentages
are approximate. The audit lacks an equivalent transformer breakdown.

|M1 model|True CDM declined on F5-fiducial|Clean true CDM declined|
|---|---:|---:|
|resnet18_pt|2,499 / 2,500|about 45%|
|resnet18_scratch|2,500 / 2,500|about 33%|

## A4 · Can a pooled ranking hide different class behaviour?

[First evaluation post hoc breakdown](../../results/p5/posthoc_v1.json) · C016 and C018.
Each cell reports AUC for predicting a correct classification on F3-large,
**confidence / prior-aware signal-to-noise**. The registered P-6 contrast
above is pooled. The within-class interpretation is post hoc. True-class
membership and oracle signal estimates cannot serve as deployment inputs.

|Model|Pooled|True CDM|True vortex|
|---|---:|---:|---:|
|resnet18_scratch|0.5436 / 0.7078|0.7875 / 0.6787|0.2703 / 0.3530|
|resnet18_pt|0.5379 / 0.7340|0.7879 / 0.6209|0.1788 / 0.4095|
|vit_tiny|0.7354 / 0.7918|0.9173 / 0.7201|0.1874 / 0.5071|

P-4 tests a change in the gap among CDM predictions. The table below
examines their composition post hoc. All true CDM images on the fiducial
condition were assigned to the smooth class. Low signal after a flexible
refit coexisted with high oracle and approximate linear-Gaussian prior-aware
signal under the fixed lens. See the C2 context in the linked record.

|Model|Condition|Predicted CDM|True smooth|True CDM|True vortex|
|---|---|---:|---:|---:|---:|
|resnet18_pt|R0|2464|1|2425|38|
|resnet18_pt|F5_pyhalo_0.025|39|1|0|38|
|resnet18_scratch|R0|2404|1|2326|77|
|resnet18_scratch|F5_pyhalo_0.025|78|1|0|77|
|vit_tiny|R0|2446|1|2383|62|
|vit_tiny|F5_pyhalo_0.025|63|1|0|62|


## A5 · Calibration methods

[C019–C021](../claims.md) · [Pooled temperature and ensemble comparisons](../../results/p6/s5_fix1_fix2_v1.json)
· [order sensitivity](../../results/p6/posthoc_v1.json)
· [blur and noise temperature](../../results/p6/s5_fix5_v1.json).
Negative log loss can move substantially near the probability floor.
Pooling has a convexity advantage over the average individual loss.
Neither observation demonstrates recovery of physical information.

## A6 · Retraining and the limits of the apparent gains

[Pretrained residual model](../../results/p6/diagnosis_v1.json) · C027–C029.
Worst-class Brier change is M5 minus the frozen M0. Negative favours M5.
Intervals are pointwise paired bootstrap intervals, distinct from the
simultaneous decision rule. Training coverage is descriptive. A method
can improve a score and still miss the absolute or family criteria.

|Shift|Training coverage|M5 worst-class Brier|Change [95% interval]|Registered label|
|---|---|---:|---:|---|
|F1_psf_0.2|covered|0.4586|-1.0479 [-1.0760, -1.0193]|fixes|
|F1_psf_0.45|covered|0.6944|-1.3055 [-1.3109, -1.3000]|helps|
|F1_psf_0.6|covered|0.7383|-1.2617 [-1.2668, -1.2566]|helps|
|F2_noise_x2|covered|0.5240|-0.9265 [-0.9569, -0.8964]|fixes|
|F2_noise_x4|covered|0.6061|-1.1501 [-1.1616, -1.1383]|helps|
|F2_noise_x8|covered|0.6589|-0.8663 [-0.8698, -0.8584]|helps|
|F3_lens_small|covered|0.3643|-1.3927 [-1.4204, -1.3648]|fixes|
|F3_lens_medium|covered|0.3440|-1.4814 [-1.5057, -1.4567]|fixes|
|F3_lens_large|covered|0.3587|-1.4196 [-1.4441, -1.3953]|fixes|
|F4_cosmos_twin|unseen|1.2979|-0.6118 [-0.6500, -0.5734]|helps|
|F4_cosmos|unseen|1.6231|-0.1614 [-0.1999, -0.1223]|helps|
|F5_pyhalo_0.025|unseen|1.3593|-0.6407 [-0.6519, -0.6301]|helps|
|F5_pyhalo_0.05|unseen|1.3973|-0.6027 [-0.6139, -0.5917]|helps|
|F5_pyhalo_0.1|unseen|1.5551|-0.4449 [-0.4565, -0.4330]|helps|
|F6_los_0.5|unseen|1.3619|-0.6373 [-0.6484, -0.6264]|helps|
|F6_los_1|unseen|1.3648|-0.6331 [-0.6444, -0.6218]|helps|
|F7_euclid_vis|contrast-covered|1.4361|-0.5639 [-0.5905, -0.5386]|helps|
|F7_hst_f160w|contrast-covered|0.3631|-1.6369 [-1.6561, -1.6176]|fixes|
|R4a|contrast-covered|1.6987|-0.3011 [-0.3282, -0.2727]|helps|
|R4b|unseen|1.6986|-0.3011 [-0.3281, -0.2734]|helps|
|N1_lumpy_source|unseen|1.7695|-0.1715 [-0.1838, -0.1589]|helps|
|N2_psf_0.3_noise_x3|covered|0.6877|-1.2998 [-1.3045, -1.2951]|helps|

On clean images, the one-sided upper bounds for the M5 worst-class
Brier increase and accuracy drop were 0.3417
and 0.1723 respectively.
The clean safeguard failed. No matched new brightness-only comparison
was available for these fresh images. The instrument-grid and contrast
decisions are in the same confirmation record under `control_reading`.
The additional augmentation comparison did not meet its joint criterion.
On the optical survey simulation the pooled comparison was significant
but lacked agreement across seeds. See [C028](../audits/P6_recheck.md).

## A7 · Limits on generalization

[Within-condition and fixed-lens experiments](../../results/p6/stage2_checks_v1.json)
· C025 and C026 · [source and rights notes](../data_cards.md)
· [selection and serialization history](../audits/P6_recheck.md).
Repeated source identities across training and validation in the
observed-source auxiliary check affect checkpoint selection. Its test
galaxies were separate. The binary auxiliary experiment fixed the lens.

## A8 · Localization evidence kept separate

|Evidence|Measured result|Permitted inference|
|---|---|---|
|[Physical engineering](P6_D475.md)|8 excluded circular pairs passed controls. 16 serial jobs, 0 protected batches accepted. Overall NO-GO.|Configuration and serial evidence only.|
|Prospective blind detection on independent simulations|No training, no calibrated arms and no recovery estimate.|Paired-control hypothesis untested.|
|[Historical injections on observed source light](P6_D474_evidence.md#historical-comparison-on-the-same-development-galaxies)|Exploratory Guarded results and galaxy-bootstrap intervals only.|Previously examined sources and simulated lenses.|
|Fresh observed-source injections|Unrun.|Rights, identity, light attribution and independence remain mandatory.|
|Actual observations|No validated result.|No detection claim.|

The [earlier table](P6_D474_evidence.md) supplies the development
denominators and uncertainty. The [comparison inventory](../research/P6_D474_evidence.md)
specifies implementation and licensing limitations. No paired external
comparison has been run. [Prospective screen specification](../research/P6_D472_screen.md).
The calibration and shift findings in A1–A7 stand independently of this proposal.
