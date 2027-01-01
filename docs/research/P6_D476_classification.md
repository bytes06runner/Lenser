# D-476 A · Equal-access classification

**Design lock only · execution NO-GO.** [Manifest](../../configs/p6_s3_d476_design_v1.yaml)
· [Earlier recipe inventory](P6_D453_comparison.md) · [Historical estimates](../generated/P6_D475_evidence.md).
The question is how accurately and reliably the models classify the **same**
whole images. No class score implies a subhalo position. Freeze this choice
before any new comparison. Public and historical results are already known.

## Data audit

The [ML4SCI index][index] now links public cards. This supersedes the
link-availability finding in the [historical inventory](../data_cards.md).
Only documentation and code were read. The release commit in each link is
the card response revision. Sizes below describe the format.

|Official card|Images and documented split names|Role|
|---|---|---|
|[I][i]|Synthetic, Gaussian PSF, single 150 × 150 int64 plane, train/test|Closest classification task. The independent matched study below uses the documented local simulation recipe. No assertion of file equivalence.|
|[II][ii]|Synthetic Euclid-like, single 64 × 64 float64 plane, train/test|Separate instrument condition only.|
|[III][iii]|Synthetic HST-like, single 64 × 64 float64 plane, train/test|Separate instrument condition only.|
|[IV][iv]|Galaxy10 DECaLS background light, simulated Euclid-like lenses, 64 × 64 float64, train/validation|No independent test split identified. Verify parent images and derivatives before any reuse.|

All four document original-scale images and a filename stem as sample ID.
The card indices axion / CDM / no_sub map to canonical indices 2 / 1 / 0.
Require independent verification of each generator's labels, including
axion versus simulated vortex, before use. Ignore auxiliary mass columns
(linear in I–III, logarithmic in IV), names, IDs and file metadata. No
approved data grant, group map for source and deflector, or compatible
weight lineage established from these cards. Missing evidence blocks all
four. File-hash separation alone cannot exclude rendered relatives.
No third-party mirror, public weight or target-domain training access.

## Classifier matrix

|Candidate|Source protocol at fixed revision|Use and unresolved evidence|
|---|---|---|
|Frozen Lenser M0|[Reference training](../../configs/p4_final_models_v1.yaml), [head](../../src/lenser/models.py), [trainer](../../src/lenser/train.py). Direct scratch residual head, pretrained residual and ViT-Tiny. Best validation NLL.|Scratch residual ensemble is the sole target. Pretrained models stay historical unless identical pretraining access, rights and compute can be demonstrated. Preserve M5 and the [Stage 3 plan](P6_stage3_plan.md) separately.|
|**DLens cnn_medium_s4**|[ML4SCI paper protocol][cnn], [generator][gen], [backend][backend], [MIT][cl]. Four stages with depths 2/3/3/4 and widths 32/64/128/256. Search and refinement, augmentation, fresh test and training-set normalization. Benchmark generation used distinct test seeds and file-overlap checks.|Primary external challenge. It is a compact supervised network for the same simulated classes. Freeze the published architecture, exclude model search. The reported split and historical development data cannot be presumed identical to ours. Verify actual layer graph, channels, normalization and parameter count against its run manifest before use.|
|Projected ResNet-18 and equivariant network|[Networks][nets], [supervised loop][sup], [transforms][aug], [MIT][dal]. One-channel 150-pixel resize and flips. ResNet uses a 256-dimensional projection. The loader named test drives accuracy selection.|Mandatory source-only controls. The loader name does not establish the authors' split. Route selection to validation only. Exclude target-aware adaptation.|
|CvT and LeViT|[Main][main], [loader][loader], [CvT][cvt], [LeViT][levit], [MIT][tl]. Per-image min–max, sorted folders, random training split, one-channel 224 input. Default and tuning batches differ.|Mandatory supervised Transformer controls. Freeze standard architecture configs. No random image split, augmented validation or model selection on evaluation data.|

## One matched protocol if cleared

1. Use the historical scratch recipe only if the [training manifests](../../configs/p4_final_data_v1.yaml)
   and access-controlled checkpoint hashes can be independently authenticated.
   Externals must receive exactly those authorized train and validation images,
   labels, presentations, ordering, augmentations, training seeds, optimizer
   schedule, precision, update count and checkpoint criterion. Keep the scratch
   model frozen. Treat external fits as architecture adaptations. No search,
   transfer learning, extra unlabeled data or teacher. Match single-channel
   min–max input, global training standardization and training-only dihedral
   views. Bilinear resize with aligned corners disabled is internal to models
   requiring 224. Record preprocessing digests. If training exposure cannot
   be reconstructed or rights differ, leave the comparison unavailable.
2. Require new, independently authorized, disjoint simulation groups for
   evaluation, separate from localization and all earlier use. Build connected
   components of source parents, lens draws, cutouts, render variants, repeated
   noise, aliases and exact/content-equivalent duplicates using permitted
   manifests. Include explicit generation records for fixed foreground laws.
   A repeated fixed lens must be disclosed as conditional inference and
   cannot support a disjoint-lens claim. Block this benchmark on any shared
   lens identity, even if pixels differ. Require equality of example hashes
   **between models within split**, disjoint identities and digests **across
   splits**. Neither old ladders nor reserved material supply this test.
   The [historical recipe](../../src/lenser/sim/deeplense_like.py#L82-L105)
   repeats the same foreground and analytic source shape while changing
   offsets. Independent RNG keys do not turn it into distinct lens geometries.
   Shared instrument constants are permissible. Repeated physical parents
   cannot cross splits. The strict disjoint-lens comparison is therefore
   unavailable with the historical recipe. Any study requiring newly
   trained Lenser weights changes the question and requires a separate plan.
3. Freeze anonymous predictions before the evaluator joins test labels.
   For each fixed condition and seed archive probabilities, true-class counts,
   confusion matrix and failures. Evaluate the equal-weight probability
   ensemble on the same examples. Report top-one accuracy, macro one-vs-rest
   ROC-AUC (tie credit half), class recalls, mean and maximum true-class Brier,
   signed gaps by predicted class, equal-count calibration error and reliability
   tables using the [initial calibration specification](../preregistration.md).
   Include the entire risk–coverage curve sorted by decreasing maximum
   probability with ties together, class coverage and risk, plus the integrated
   generalized risk. Missing classes and empty denominators are undefined.
   Retain failures and block verdicts on invalid scores. Record wall time for
   fitting, preprocessing, cold and sustained inference, card-seconds, peak
   memory and each failed trial on identical hardware.
4. Compare by paired group bootstrap with complete condition vectors,
   seed agreement, clean safeguards and [D-453 multiplicity and effect requirements](P6_D453_comparison.md).
   Any eventual claim needs a separate powered, costed, rights-cleared
   registration specifying the new test manifest, conditions, hypothesis
   family, effect bounds and budgets before any draw. No classification
   alpha is borrowed from localization. All matched metrics currently
   unavailable. No comparison of published percentages across datasets.

[index]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b
[i]: https://huggingface.co/datasets/DeepLense/gravitational-lensing-model-i/blob/aa6351890933c24187077209f7b56a29d2caaac3/README.md
[ii]: https://huggingface.co/datasets/DeepLense/gravitational-lensing-model-ii/blob/bff5f25e714763a59f74515f9391d720e2e2d2c9/README.md
[iii]: https://huggingface.co/datasets/DeepLense/gravitational-lensing-model-iii/blob/69a8160d34f5c4e2efb99b6589541aa695286db7/README.md
[iv]: https://huggingface.co/datasets/DeepLense/gravitational-lensing-model-iv/blob/b47b8bc553b8b5b65cbf4f81ee3c46cdbebf5644/README.md
[cnn]: https://github.com/ML4SCI/DeepLense-AI-Scientist/blob/a23a3243d0016e86f749d4acdd31c7f825c86ae0/docs/PAPER_RUN_RESULTS.md
[backend]: https://github.com/ML4SCI/DeepLense-AI-Scientist/blob/a23a3243d0016e86f749d4acdd31c7f825c86ae0/src/dlens/tools/_torch_backends.py
[gen]: https://github.com/ML4SCI/DeepLense-AI-Scientist/blob/a23a3243d0016e86f749d4acdd31c7f825c86ae0/scripts/gen_model1_dataset.py
[cl]: https://github.com/ML4SCI/DeepLense-AI-Scientist/blob/a23a3243d0016e86f749d4acdd31c7f825c86ae0/LICENSE
[nets]: https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/networks
[sup]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/algorithms/supervised.py
[aug]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/data/augmentations.py
[dal]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/LICENSE
[main]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev/main.py
[loader]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev/utils/dataset.py
[cvt]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev/config/cvt_config.py
[levit]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev/config/levit_config.py
[tl]: https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Transformers_Classification_DeepLense_Kartik_Sachdev/LICENSE
