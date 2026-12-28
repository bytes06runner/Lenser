# D-453 · What would prove that Lenser finds more small haloes?

**Decision · Stop before compute.** Phase 6 stays open. No independent
source groups are qualified. No improved detector, external win or paper
submission follows from this review. The first test worth running, once
eligible, is whether a better lens mapping predicts the same galaxy's
light more accurately in a hidden region. A classifier score cannot
answer that question.

[Assignment](P6_D453_plan.md) · [Evidence through D-452](P6_D452_scope.md) ·
[Independent review](../audits/P6_D453_review.md) · [Design counts](../generated/P6_field.md)

## What has to change before work can resume

The [prior-use check](../generated/P6_arc_source_inventory.md) exhausted
the packed sources. The [field veto](P6_field.md) ruled out the proposed
southern field conservatively. It did not demonstrate a shared galaxy.
The [photometry screen](../generated/P6_field_photometry.md) counts rows
in AEGIS and UDS. Neither clean flags nor repeated visits establish
distinct galaxies. [Wider imaging](P6_field_outskirts.md) did not bound
how assigning or missing a neighbour's light shifts its Hubble centre.

**Reopen only on new evidence.** A future intake review needs a named,
licensed release with independent source support and auditable uncertainty.
For the existing fields require a validated Hubble-band reference for
extended neighbours, individual position and registration errors including
shared terms, and simultaneous bounds covering blending, signed background
errors, light beyond the aperture and any spectral or frame transfer.
Set an error budget independently of candidate counts. Preserve unresolved
pairs in quarantine. An alternative release must independently pass the
same relevant provenance, error and overlap checks. No repeat instrument
survey, data request or candidate screening on current evidence.

1. Reconcile prior-use manifests, field footprints, aliases and all
   neighbours including faint rejects under [D-435](P6_D435_plan.md)
   and [D-437](P6_D437_plan.md). Group transitive matches, all twins,
   observations and injections together. Require separate ingest approval
   before verifying content duplicates, masks, morphology, blur, noise
   and twin fits. No image work at the metadata step.
2. Use the [fixed design](../../configs/p6_s3_field_v1.yaml) and
   [generated minimum and shortfall](../generated/P6_field.md). Geometry
   and evaluation are disjoint. The attrition allowance is for planning.
   Keep surplus locked. Do not substitute rotations, synthetic sources,
   failed entries or reserved data. Training, selection and alarm calibration
   require additional independent support and an approved allocation
   before assignment. Enlarge the design prospectively if necessary.
3. Freeze eligibility and the deterministic group manifest before any
   scores. No backfill. Retire the evaluation cohort after a single use.
   The sealed v3 holdout is outside this entire exercise.

## Baseline audit

Local references are relative to [Lenser e10ff6e](https://github.com/bytes06runner/Lenser/tree/e10ff6edd3cc0b8b59dc9a36f8fe28fa3c239026)
([MIT](../../LICENSE)). Upstream paths below refer to [ML4SCI/DeepLense
e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b][index]. The reviewed classifier subtrees agree with
the earlier `0f17e80` snapshot. Project licences apply separately from
dataset, pretrained weight and dependency rights. No code was imported.
Settings below identify source recipes. See the linked records for
measurements. This is a methods inventory, not a bibliography update.

**Reproducible** means the stated record can be checked from committed
summaries. **Adaptation needed** means the implementation or specification
requires an audited change to run the matched task. **Blocked** means
rights, provenance or a necessary implementation are unresolved. None
is cleared for a new evaluation.

### Whole-image classification

The common label set is smooth, CDM population and vortex. Verify the
physical generator and class order before mapping any files. An axion
or vortex label alone does not establish equivalence. Unless specified,
the operating decision is multiclass argmax, with no position or alarm.
For the external rows no matched physical-group interval or repeated-fit
uncertainty was verified.

| Reference, rights and status | Images, labels and training record | What the comparison would require |
|---|---|---|
| [Original](../../configs/p3_baselines_kaggle_v1.yaml) and [revised](../../configs/p3_baselines_kaggle_v2.yaml) scratch ResNet-18. **Reproducible** for archived summaries. | [P3 producer pins and seed SD](../generated/P3_evidence.md) `18ba9ca` and `e98efc9`. Grayscale, per-image min–max on the third-party copy, inferred class mapping. Batch 128, seeds 0–2, AdamW cosine 30 epochs vs Adam OneCycle 50. Direct head, dihedral views, best validation negative log likelihood (NLL). | Revision post hoc. [Unverified copy](../data_cards.md) blocks reuse of its images, labels, outputs and weights here. Adapt both recipes from scratch on permitted data. |
| [ViT-Tiny](../../configs/p3_baselines_sim_v1.yaml) · **Reproducible** for archived summary | Same P3 original pin. Regenerated Model I classes, single channel, ImageNet start, internal resize, AdamW 20 epochs, batch 128, same seed set and validation choice. | Seed SD only. Keep as a pretrained control with separately verified weights. [Published comparison](../../README.md#image-classification-compared-with-ml4sci-deeplense) uses different images. |
| [DeepLense ResNet-18 and equivariant network][da] · MIT · **Adaptation needed** | [Source-only study, Tables II–IV](https://arxiv.org/pdf/2112.12121#page=5). Model A Sérsic simulations, single 150-pixel side, smooth/CDM/vortex. 30,000 training and 7,500 validation images per domain. Adam (LR 1e-3, decay 5e-5), cyclic schedule, flips, cap 200 epochs, patience 15, accuracy selection. Original batch, initialization and split IDs unresolved. | Retain both. The equivariant model leads on source accuracy in that table. The reported macro-AUROCs tie at the displayed precision. Route the selection loader to validation only. Domain adaptation with access to target examples is a separate information budget. |
| [Supervised CvT and LeViT][transform] · MIT · **Adaptation needed** | Simulated Models I–III, axion/CDM/smooth. `main.py`, `config/{cvt,levit}_config.py` and `models/{cvt,levit}.py`. Standard configs use a single channel, resize to 224, AdamW, batch 64, 15 epochs. Both Ray configs specify batch 128. | CvT is competitive across families. LeViT leads the Model I table. Require both to avoid an easy reference. Historical row-to-config mapping, independent split and selection are unverified. A random training split cannot certify physical separation. |
| [LensPINN-large][pinn] · **Blocked** for direct reuse | `Notebooks/lenspinn.ipynb`, `Notebooks/lenspinn_large_dataset.ipynb` and `components/Decoder.py`. [Workshop method][pinnmethod] uses HST-like 64-pixel Sérsic simulations, smooth/CDM/axion, 3,000 per class, 80/20 split, learned inversion and EfficientNet-B0, AdamW (LR 1e-4) 50 epochs. | Project names Model II and declares MIT but the linked licence file was missing at the pin. Reconcile dataset, selection and permission before reuse. Keep LensCoAt distinct. A fresh paper-based implementation must declare intensity and negative-pixel handling. |
| [Lensiformer][lensiformer] · MIT · **Adaptation needed** | `models/lensiformer.py` and `models/rpi_encoder.py`. Galaxy10 DECaLS source simulations, Real-Galaxy-Tiny, binary smooth/CDM, AdamW 3000 epochs in project documentation. | A three-class head and retraining change this task. Do not attribute the separate [Sérsic experiment](https://ml4physicalsciences.github.io/2023/files/NeurIPS_ML4PS_2023_214.pdf) (400 images, three classes, 300 epochs, exact class counts unclear) to this binary run. |
| [Lens-LeJEPA][fm] · **Blocked** for direct reuse | `configs/downstream/classification.yaml` and [method description][fmabstract]. Unlabelled Model I pretraining for 100 epochs, ViT-S/16, labelled Model II/III three-class adaptation with rsLoRA, 50 epochs, batch 128. Single seed, validation accuracy. | No project licence verified. Supervised access to the target changes the claim. Test only in a separately matched transfer study. |

[Upstream architecture][da] paths under `deeplense_domain_adaptation/`
are `networks/resnet.py`, `networks/equivariant.py`, `algorithms/supervised.py`
and `data/{augmentations,hyperparams}.py`. The ResNet projects to a
256-dimensional feature before its classifier. [Lenser](../../src/lenser/models.py)
uses a direct output layer. The upstream `dataloader_test` determines
the best accuracy checkpoint. Its name alone cannot establish how an
author split the data. Archive the actual validation IDs and route
no final test examples to it.

**Choice.** No reviewed external classifier meets exact reproduction
requirements today. For a matched study the minimum serious challenge
includes the source-only equivariant model, CvT and LeViT alongside
the required ResNet. Keep the physics-informed challenger visible
until rights and recipe are settled. No ranking across unlike tables.

### Blind halo location

| Reference, rights and status | Input, fitting budget and output | Limits and required changes |
|---|---|---|
| [Native `70cb3b8`](../../scripts/s3_arc_lens_pool.py), MIT · **Adaptation needed** | [D-429](P6_arc_lens_pool.md) Cubic source prediction and transferred template, each exterior fit's own pixel covariance. No training. Positive peak over local trials. | Selected disks and clean hidden counts after noisy fits. Paired diagnostic only. Cannot score this archive as blind recovery. |
| [Earlier blind search `58ca0b7`](../../scripts/s3_arc_scale.py), MIT · **Reproducible** for summary | [Locked banks](../../configs/p6_s3_arc_scale_v1.yaml) `both_fine` vs `reference_coarse`, simulated COSMOS background, smooth companion or one truncated halo. No training. [Grid, threshold rank, angular tolerance and observed counts](../generated/P6_arc_scale.md). | Retain both banks as historical controls. Previously studied sample, no fresh-source precision. Recalibration on separate groups required for a new matched comparison. |
| [Tsang et al. v1, sections 2–3][tsang] · **Blocked** for exact reuse | PALTAS COSMOS sources, power-law lens with shear and multipoles, no lens light, F160W simulation, smooth or one truncated NFW halo on a bright arc. U-Net segmentation, target disk radius 2/2/4 pixels at 80/20/10 mas. Adam, cross-entropy, 500k training images, batch 16. | No verified licensed detector revision, weights, exact source IDs, total updates or checkpoint rule. Independent implementation would be a Tsang-style adaptation. Threshold on image maximum, location at argmax. Table 2 reports system detection at 10% smooth false positives. Position statement conditions on detections at high concentration and resolution. No verified group intervals. |
| [PyAutoLens paper workspace][auto], MIT, `6537736571db428e01a7b04a6dfe682e3886d628` · **Adaptation needed** | [Grid scan, section 3.7][scan], Hubble SLACS/BELLS lenses, image, noise and PSF, lens light and mass, reconstructed source, smooth vs lens-plane NFW. No supervised training. Nested fits in a 5 × 5 grid followed by refinement of the highest-evidence cell. | `PyAuto/` contains the paper-associated source snapshot, without a verified complete environment. Results workspace does not certify a complete matched runner. Replace visual box choice with the shared blind footprint. Lock profile, evidence statistic, reported coordinate, sampler effort and failure cap. Posterior position uncertainty does not give population recovery uncertainty. |

**Choice.** Carry forward the interpretable grid fit and the learned
segmentation challenge separately. Both need fixed runnable versions,
permissions and independent fixture checks before use. A saliency map
from a class prediction cannot replace either. An alarm in the wrong
part of a galaxy is a localization miss.

**Which Native?** The label also occurs in a [basis comparison](P6_arc_source_cubic.md)
and an [exterior prediction study](P6_arc_detail.md). Preserve those
controls within their original tasks. For the later blind arm, propose
the D-429 unpooled rule, subject to explicit review against the original
design. At trial position u, exposure i has observed pixels y, fit μ,
transferred template t and covariance K. Use the [paired normalization](../../scripts/s3_arc_lens_pool_report.py)

    qᵢ(u) = tᵢᵀ Kᵢ⁻¹ (yᵢ − μᵢ)
    Eᵢ(u) = tᵢᵀ Kᵢ⁻¹ tᵢ
    z(u) = meanᵢ qᵢ(u) / sqrt(meanᵢ Eᵢ(u)).

This proposed **image-only adaptation** must use actual noisy withheld
pixels for y and fit only on the exterior. Fit each prediction, template
and positive definite K without the withheld values. Do not pool across
companions or borrow simulated clean light, known lens rays, oracle disks
or a true position. Fix exposure grouping, candidate bank and search
area before data. Preserve invalid fits as failures. Require a reviewed
mapping to the intended frozen Native before calling any change a gain
over Native. No substitution by the best historical row.

## Contract for a future registered test

**First isolate the cause.** On geometry groups only, compare supplied
smooth rays with fitted rays on the same reciprocal strips, freezing
basis, priors, regularization, masks, optics and draws. Evaluate on clean
smooth light. Average losses within a physical group before computing
relative reduction. Require valid fits, positive reference loss, the
[coverage checks](../../configs/p6_s3_arc_detail_v1.yaml) mapped in
advance and the [specified reduction](../generated/P6_field.md). Failures
lose. Proceed with a constrained exterior deflection correction only
if the lower bound for the win fraction exceeds half. Otherwise examine
the source mean. If mean prediction improves but residual variances or
predictive log scores still fail, isolate covariance next. Change one
component against its own unchanged pipeline. A [high-frequency bypass](https://deeplense.org/news) motivated by texture classification would
also require its own off control and matched source knots and smooth
images. Select on disjoint development material only.

**Keep the physics identical across methods.** Use the same images and
permitted metadata. Specify a common information budget for a single
exposure or a fixed stack. Test additional exposure access separately.
Fix pixel centre, handedness, masks, angular support, redshifts, source,
main lens and [parent mass convention before truncation](P6_bending.md).
Do not equate an enclosed mass with a truncated total. Map concentration,
truncation and projection explicitly. The [earlier bank](../generated/P6_arc_scale.md)
and [U-Net study][tsang] use different truncation ratios and placement
distributions. Preserve a common blind search footprint, including regions
outside bright arcs. Report unsupported regions. Share optics, sampling,
sky and read-noise treatment within each pair. Couple shot noise through
common random inputs respecting each intensity law. Record seeds and
covariance. Keep controls and positives invisible to one another during
prediction.

**Separate endpoints.** One common sky grid and tie rule must be fixed
beforehand. For a continuous prediction use a predeclared nearest-cell
map and also report the original angular error. For score maps freeze
any resampling and reduction over nuisance templates. No truth-dependent
crop or recentering.

| Question | Locked outcome to require |
|---|---|
| Does it rank the right location first? | For Native and its paired variant, the unique signed peak must beat the zero no-halo option and fall at the nearest grid point. Preserve this unthresholded [D-435 endpoint](P6_field.md). Resolve target-boundary ties prospectively. Ties for first, no positive peak, invalid fits and unsupported regions are misses. A softmax score is positive by construction. Report external argmax ranks separately unless an equivalent null is fixed. |
| Does it actually locate a halo at an acceptable alarm rate? | Calibrate each method on separate smooth groups using the maximum over its entire search. Use the same predeclared smooth alarm budget and calibration confidence rule. Freeze each cutoff. Count alarm **and** angular hit among **all** injected cases. Report alarms anywhere, angular hits, conditional accuracy, quiet paired recoveries, smooth alarms, failures and coverage separately. No equalization using evaluation scores. |
| Does a real injection survive the correction? | After blind prediction, evaluate direct signed response to the known injection with the injected fit and filter held fixed. Separately measure paired target-score lift after fitting injected and smooth images independently. The latter includes refitting effects. Compare change vs unchanged pipeline in common fixed score units. For incompatible scales use only predeclared independently calibrated units or within-method signs. Report smooth maxima and adverse shifts. Predeclare separate margins. Mark undefined direct response unavailable for other architectures. Neither a missing measure nor lift alone establishes protection. |

Evaluate all contrasts per physical group, averaging repeated draws
within group. Require the [planned paired gain](../generated/P6_field.md)
over frozen Native on nearest wins **and** an adjusted lower bound above
zero. That does not establish a population gain as large as the planning
target. For external spatial superiority require a separate adjusted
positive lower bound against each named rival for unconditional
alarm-plus-location recovery and the registered minimum useful effect.
Require the alarm upper bound, distinct signed-transfer lower bounds and coverage
limits to pass too. Charge failures to the method, publish every attempt
and test worst-case treatment of missing outputs. Silence due to a crash
cannot earn an alarm advantage. Report strata by parent mass, concentration,
arc brightness and independently defined source complexity. Test
multipoles, nearby masses, foreground light and telescope changes on
paired controls. Freeze strata and stress-test decision rules before use.

**Classifier claims stay separate.** Preserve the [amended Stage 3
proposal, sections 3–4 and D-160](P6_stage3_plan.md). Start with M0, M5 and M7.
Keep covered conditions separate. Preserve Holm adjustment, minimum
effect, absolute worst-class Brier limit, seed agreement, strict-majority
family rule and clean non-inferiority to M0 on both accuracy and
worst-class Brier. For an external win require the same clean safeguards
against each rival and a paired adjusted lower bound above zero for
rival minus Lenser worst-class Brier on the prespecified unseen-family
aggregate, with a useful effect fixed before scoring. A claim of higher
accuracy needs its own paired win. Report classwise risk and coverage,
including abstentions and failures. Never average classification and
location into a single winner.

- Separate equal-budget architecture tests from recipe-faithful and
  full-system tests. Match labelled IDs, physical splits, exposure access,
  initialization policy, augmentations, example presentations, updates,
  tuning trials, paired training seeds and validation-NLL checkpoint
  rule within the architecture test. Freeze preprocessing and resizing.
  Report pretraining, FLOPs, wall time and inference cost separately.
  A privileged teacher, pretrained features or target labels require
  matched access or a separate comparison.
- Factor schedule and duration independently of optimizer, head, decay
  and augmentation. Replace the obsolete consistency ablation with
  teacher on/off holding bank, clean fraction, pairing and compute fixed.
  Test the clean fraction separately. Isolate group weighting, conditions
  and source diversity. Keep brightness, metadata-only and arc-masked
  controls. Separate teacher calibration fitting, validation and selection
  by lens and source.
- For independent bounded group contributions of range R, a conservative
  simultaneous half-width for k two-sided contrasts is
  `R sqrt(log(2k/α)/(2n))` by a union bound on [D-435](P6_field.md).
  Geometry indicators span one unit, paired win differences two.
  This applies to averages of independent bounded contributions.
  Worst-class Brier is a maximum. Use simultaneous class-risk bounds
  propagated through the maxima and difference, or a justified joint
  procedure. Do not take the worst class separately within each galaxy.
  Propagate threshold calibration uncertainty separately from evaluation.
  The design counts alone cannot certify an expanded claim.
  Recompute precision and power with calibration uncertainty, common
  fields, shared lenses, training draws and multiplicity. Avoid treating
  correlated visits as extra galaxies. If field independence cannot be
  supported, restrict the claim or stop.

**Independent checks before a future run.** Verify that perturbing held
pixels leaves each fitted prediction, template and covariance unchanged,
while allowing the score to change. Require a second implementation of
the whitened projection and a null test with zero injected signal.
Check the fixed-filter response against the difference of scores at
identical fitted parameters. Independently reproduce group assignments,
sky-to-grid transforms, threshold ties, failed fits and the denominators
for all injections. Use approved fixtures only after the data decision.
These are proposed checks, not results.

**Still to lock before any evaluation.** Pin manifests, runnable adapters,
dependency versions, data rights, fixture parity, identities, calibration
sizes, alarm budget and confidence bound, effect and transfer margins,
failure and coverage limits, bin edges, angular tolerance, seeds, costs,
trial count, primary aggregates and joint error control. Independently
review and register before freezing candidates. This document sets no
new thresholds. The [venue checks](P6_D453_plan.md#venue-decision--checked-27-december-2026)
cannot override the stop. Recheck calls, eligibility and overlap before
any owner decision. No model run, new survey or submission is authorized.

[index]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b
[da]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball
[transform]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev
[pinn]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/DeepLense_Physics_Informed_Neural_Network_for_Dark_Matter_Morphology_Ashutosh_Ojha
[pinnmethod]: https://ml4physicalsciences.github.io/2024/files/NeurIPS_ML4PS_2024_78.pdf
[lensiformer]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Physics_Informed_Transformers_For_Dark-Matter_Morphology_Lucas_Jose
[fm]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/DeepLense_Gravitational_FM_Arnesh_Batra/Lens-FM-DeepLense-main
[fmabstract]: https://representations-physical-sciences.github.io/workshop-2026/papers/paper-54.html
[tsang]: https://arxiv.org/html/2401.16624v1
[auto]: https://github.com/Jammy2211/autolens_subhalo/tree/6537736571db428e01a7b04a6dfe682e3886d628
[scan]: https://arxiv.org/pdf/2209.10566#page=7
