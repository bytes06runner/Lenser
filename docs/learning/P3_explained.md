# P3 explained: the baseline (calibrating the instruments)

*Written while P3 runs; results are added when the Kaggle jobs finish. Numbers live only in results files.*

## What P3 does, in plain words

Before testing how classifiers behave on harder images (P5), we need classifiers that are **as good as the
published ones on the easy images**. Otherwise, a later failure could just mean our models were badly trained.
*Like checking a new thermometer against a reference thermometer in ice water and boiling water before using
it in an experiment.*

We train two standard models, three times each with different random starts (seeds), on two datasets:
1. **Our simulator** (DeepLenseSim Model I recipe, seeded): this is the data the whole stress test is built on.
2. **The Kaggle copy** of the GSoC test data: used only because published numbers exist for data like it.

Then we compare with published numbers, under **tolerances written down before training** (`configs/p3_*.yaml`).
If we land outside the tolerance, P3's gate requires an explanation, not a retry until it fits.

## The pieces (code walkthrough)

| File | What it does |
|---|---|
| `src/lenser/data.py` | loads the Kaggle copy (no pickle), simulates our data in parallel, scales each image to [0, 1] |
| `src/lenser/models.py` | ResNet-18 (from scratch, 1 channel) and ViT-Tiny (ImageNet-pretrained, 1 channel, resized to 224) |
| `src/lenser/train.py` | the training loop: AdamW, warm-up + cosine learning rate, 8 rotations/flips as augmentation, keep the epoch with the best **validation** NLL |
| `src/lenser/metrics.py` | accuracy, macro AUC, NLL, Brier, ECE, confusion matrix (pure numpy, tested on hand examples) |
| `src/lenser/baselines.py` | runs everything as resumable chunks; saves weights and logits; compares with published numbers |
| `kaggle/jobs/p3_*` | Kaggle GPU jobs; the code arrives as a git bundle from a private Kaggle dataset (D-029) |

## Key ideas

- **Seeds and repeats.** One training run can be lucky or unlucky. Three seeds give a mean and a spread, so we
  can tell a real difference from noise. *Like weighing something three times.*
- **Validation vs test.** Model choices (which epoch to keep) use validation data only. The test set is looked at
  once, at the end. *Mock exam vs final exam.*
- **Why rotations and flips are allowed in training.** A lens rotated by 90° is still the same kind of lens, so
  showing the network rotated copies teaches it something true. (Adding blur or noise would be different: that
  is one of the P6 *fixes*, and must not leak into the baseline.)
- **Why the ViT is pretrained.** Vision transformers need a lot of data to learn from scratch. Starting from
  ImageNet weights is standard practice, and upstream DeepLense transformer projects do it too.
- **Why logits are saved.** P6's temperature scaling is fitted on validation logits. Saving them now means the
  frozen models never need to be re-run to fit it.

## Five questions

1. Why must the comparison tolerance be written down before training?
2. Why do we keep the epoch with the lowest validation NLL instead of the lowest test error?
3. Why is adding noise as augmentation *not* allowed in the baseline, but rotation is?
4. What could explain a gap between our ResNet-18 on the Kaggle copy and the published ResNet-18?
5. Why train three seeds instead of one?

<details>
<summary>Answers</summary>

1. Otherwise we could choose the tolerance after seeing the result, so that any result "agrees".
2. Choosing by test error would tune the model to the test set; the test score would then be optimistic.
3. Rotation does not change what a lens *is*. Noise augmentation is one of the fixes we want to test in P6;
   putting it in the baseline would hide the very effect we want to measure.
4. Different training recipes (epochs, learning rate, augmentation, preprocessing), a different AUC definition,
   different train/test splits, or the copy not being exactly the published source set.
5. To measure how much results vary by chance, and to report a mean with a spread instead of one lucky number.

</details>
