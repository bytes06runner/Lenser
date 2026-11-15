# P3 methods review: what to fix before the models are trained for good

Date: 2026-11-15 (Account A). Trigger: the Kaggle-copy ResNet-18 missed its pre-stated tolerance
(D-032) and Srijeet asked for a last review of the training and evaluation logic before the v2
diagnostic and the final training runs. Every paper named here is in `paper/refs.bib`
(entered through `configs/p1_lit_search_v3.yaml`). This page contains **no result numbers**:
committed numbers are in `results/` and the generated pages; trials on the Mac are described
in words only because they are not committed results.

How the review was done: (1) read every line of `lenser.{data,models,train,metrics,baselines}`;
(2) read the upstream recipe we compare with (domain-adaptation project at `0f17e80`, read-only);
(3) read the definitions of the estimators in their source papers (formulas checked in the PDFs);
(4) two exploratory trials on the Mac: a three-recipe training trial on a small subset of the
Kaggle copy, and the new estimators applied to the saved v1 logits; (5) fixes with tests.

## 1. Training

| Finding | Evidence | Action |
|---|---|---|
| ResNet-18 from scratch sits at chance level for many epochs before it starts to learn, then improves until the last epoch. v1 simply ran out of epochs while the cosine schedule had already lowered the learning rate. | v1 training histories in `results/kaggle/p3_baselines_kaggle/.../results.json`; Mac trial: both the v1 recipe and the upstream recipe stayed at chance on a small subset. | v2 arm 1: upstream recipe (Adam with L2 weight decay, one-cycle schedule `smith2017`, 50 epochs). `lenser.train` now has `optimizer` and `schedule` options. |
| Starting from ImageNet weights removes most of the plateau. | Mac trial: the pretrained network left chance level within a few epochs on the same subset. Pre-training is also reported to help robustness and calibration (`hendrycks2019a`). | New model `resnet18_pt` (v2 arm 2). It also removes an asymmetry: in v1 the transformer was pretrained and the CNN was not, which would confound any CNN-vs-transformer statement about calibration (`minderer2021`). |
| ViT-Tiny also reached its best validation NLL in its last epochs. | v1 histories. | For the final runs, give every model enough epochs that the best epoch is clearly before the end (check in the histories; decide after v2). |
| Weight decay was applied to normalisation weights and biases. | Code reading. With AdamW (`loshchilov2017`) decay on these parameters only fights the normalisation layers. | Option `decay_norm_and_bias: false`, used by `resnet18_pt` in v2. v1 behaviour is unchanged by default. |
| Model selection by validation NLL is right for a calibration study (NLL is a proper score; accuracy is not). Upstream selects on its test loader, which is optimistic. | Upstream `supervised.py`. | Keep our rule. Never select on test data or on shifted data (`gulrajani2020`). |
| Per-image min-max scaling, float16 storage, the 8 square symmetries, the standard ResNet stem. | Checked: float16 resolution is finer than the images' own grey levels; the symmetries are label-preserving. | Unchanged. Min-max scaling is sensitive to single noisy pixels: it is part of the pipeline under test and must be stated in the pre-registration. |

## 2. Evaluation: estimators added as a tested library (`lenser.uncertainty`, `lenser.stats`)

All are **candidates**. P4 decides which are confirmatory, with which bins and coverages.

| Topic | Problem with the simple version | What is now implemented | Source |
|---|---|---|---|
| Calibration error | The plug-in binned ECE is biased upward on finite test sets and depends on the bins; a well-calibrated model never scores zero. On the v1 logits (exploratory) the ResNet's plug-in ECE was indistinguishable from zero after debiasing, while the ViT's was not. | Equal-mass bins (ties share a bin, so the value does not depend on data order); debiased squared calibration error; class-wise ECE; reliability table. | `nixon2019`, `kumar2019`, `roelofs2020`, `kull2019` |
| Proper scores | ECE can be gamed and is estimator-dependent. | NLL and Brier (already in `lenser.metrics`) should be the primary calibration-sensitive scores; ECE variants are diagnostics. Compare methods after temperature scaling as well as before. | `guo2017`, `ashukha2020` |
| Abstention | A single threshold is arbitrary. AURC mixes ranking quality with accuracy and over-weights the most confident failures. | Risk-coverage curve, AURC, excess AURC (exact optimum), AUGRC, selective accuracy at fixed coverage, coverage at fixed risk. The AUGRC identity with the failure-AUROC is a unit test. | `geifman2018`, `traub2024`, `jaeger2022`, `geifman2017` |
| Temperature scaling | Needs a clean, deterministic fit. | Bisection on the slope of the NLL (convex in 1/T); fitted on in-distribution validation logits only. Each baseline run now records its temperature and the after-scaling metrics. | `guo2017` |
| Ensembles | Averaging already-calibrated members makes the ensemble under-confident (seen on the v1 logits, exploratory). | `ensemble_probs` (mean of probabilities). Plan: scale the temperature after pooling, not before. | `lakshminarayanan2016`, `rahaman2020` |
| Statistics | Seed noise and test-set noise are different things. | Bootstrap interval over images (paired by construction, optionally stratified by class), exact McNemar, Holm correction. Seed spread is reported separately. | `bouthillier2021` |
| Not implemented (later list) | Binning-free smooth ECE. | Noted for P4 as an optional robustness check. | `basiok2023` |

## 3. Proposals for the next runs (need Srijeet's approval where they cost GPU time)

1. **v2 diagnostic (approved, launched as `p3_baselines_kaggle_v2`):** two ResNet-18 arms on the Kaggle
   copy, 3 seeds each. It answers whether the v1 gap is a training-recipe effect.
2. **Final in-distribution models on the simulator (proposal, not started):** after v2 and the running
   `p3_baselines_sim` job are read, train the study models once with the chosen recipe and
   **5 seeds per model**. Five members is the usual deep-ensemble size and gives a usable seed spread;
   training them now avoids a second training round in P6.
3. **P4 pre-registration inputs from this review:** primary scores NLL and Brier; debiased calibration
   error with equal-mass bins as the calibration headline; AUGRC and selective accuracy at fixed
   coverages for abstention; paired stratified bootstrap and McNemar with Holm correction; temperature
   fitted on in-distribution validation only; ensembles scaled after pooling; model selection never
   uses shifted data.

## 4. Limits of this review

- The Mac trials used a small subset and few epochs; they show behaviour, not performance.
- That the Kaggle copy equals the upstream project's source set is still inferred from class sizes only.
- The estimator choices are informed by one finished run (v1); they are not yet pre-registered, and
  looking at v1's in-distribution logits does not touch any shifted test set.
