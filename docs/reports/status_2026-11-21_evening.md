# Status report, 21 Nov 2026 (evening)

Plain-language summary for Srijeet: what is done, what is running, what is left. No results exist yet (no model has
been trained on the final recipe), so this report contains no scientific numbers.

## Where we are in the phases

| Phase | Status |
|---|---|
| P0 Setup | done (gate passed again today on a fresh clone) |
| P1 Literature and novelty | done (120 references, all verified online) |
| P2 Learn + data | done |
| P3 Baseline | done |
| **P4 Pre-registration and freeze** | plan **locked** (`prereg-v1`), two amendments (`prereg-v1-a1`, `-a2`); **final training started tonight**; freeze after training |
| P5 Shift-ladder evaluation | code written and reviewed twice; waits for frozen models and information runs |
| P6 Fixes | settings fixed in the plan; code for fix 1 (temperature) exists; fixes 2-5 to run after P5 |
| P7 Paper | not started (numbers will be injected by script) |
| P8 GSoC pack | not started (after the paper, as you said) |

## Done today
- The plan is fixed by a public git tag; every sealed test set has two verified copies; the tests run on Mac and
  Linux (GitHub) and pass.
- Two independent code reviews of the evaluation code; all findings fixed and tested.
- Two amendments, both made before any model exists, so they cannot have been tuned to results: A1 (one secondary
  family could never have shown anything with the planned number of resamples) and A2 (direction of two families).
- Evaluation and secondary-analysis scripts are ready and refuse any input they cannot trace to the seals, the frozen
  models and the registered runs.

## Running now
| Job | Where | Expected |
|---|---|---|
| Final training, ResNet-18 from scratch, 5 seeds | Kaggle GPU (queued at 20:53 IST) | under 12 h |
| Final training, ResNet-18 pretrained, 5 seeds | Kaggle GPU (queued at 20:53 IST) | under 12 h |
| Information limits a1, a2, b, d on the sealed lenses | Kaggle CPU (since 16:20 IST) | within their 12 h sessions or one resume |
| Information limit e (real galaxies + line of sight) | Mac, 4 cores | about 7 of 20 blocks done; early morning |

## GPU budget (your 30 hours)
The committed estimate for all 15 training runs is about 22.75 T4-hours, plus about one hour per session to
re-render the training images (checked against the stored hashes). That is about 26-27 hours: tight. So the two
ResNet sessions go first; their real speed decides how the two ViT sessions are run. If the quota cannot cover five
ViT seeds, the plan already allows a 3-seed ensemble for that architecture (§2), which would be used and reported.

## Your questions, answered
- **Your explanations:** you are right that they need not come from you. Every decision now gets a plain-language
  explanation, marked as drafted for you (so nobody mistakes it for your words). Read them before talking to a mentor:
  you will be asked to defend the choices.
- **No reply from ML4SCI (CERN):** we never depended on their files. DeepLense's own datasets are themselves
  simulations. We re-implemented their Model I recipe (seeded, checked) and inventoried a public Kaggle copy of the
  GSoC test data for the baseline comparison (P2, P3).
- **"Actual data, not synthetic":** an important honest point. No real telescope image anywhere comes with a
  ground-truth label "this lens has CDM subhalos / vortices / none"; that is exactly what the field is trying to
  measure. So training and the labelled stress test must be simulations; ours use as much reality as possible: real
  galaxy images from the Hubble Space Telescope (COSMOS) as the lensed sources, and real instrument settings for
  Euclid and Hubble.
- **Real data we can and will use:** the plan already registers an exploratory look at real lens images (§9, U11;
  D-068): about 120 Hubble lenses (SLACS, BELLS, BELLS GALLERY, public at MAST) and 250 grade-A lenses from Euclid's
  first public data release (Q1). For 28 of the Hubble lenses, published detailed analyses found no detectable
  subhalo, and one (SDSS J0946+1006) has a contested detection. These are weak tags, not labels; the paper will say
  "exploratory, label-free", never "validated". What we can measure: whether the frozen models are confident or
  unsure on real images, whether the ensemble members agree, and whether the models flag real images as unfamiliar,
  i.e. whether they "know when they are wrong" on real data. To keep this honest it is specified in writing (an
  amendment) before any frozen model sees a real image.

## What is left (in order)
1. Training finishes (two more GPU sessions for the ViT, then a CPU assembly job), then **freeze** the models with
   the tag `models-frozen-v1`.
2. Information runs finish and are committed.
3. Real-data protocol (amendment A3) and the scripted, checksummed download of the real lens images (needs your OK
   for the downloads; sizes below).
4. P5: predictions, the 19 confirmatory tests, secondary families, descriptive analyses, independent audit.
5. P6: the fixes (temperature scaling, ensembles, augmentation, domain adaptation, condition-aware temperature).
6. Real-data exploratory report (U11).
7. P7 paper (4-page workshop version + full journal version), audit, then P8 GSoC pack.

## Downloads that need your OK
- Euclid Q1 strong-lens cutouts: Zenodo record 10.5281/zenodo.15025832, file `lens.zip`, about 3.1 GB, plus the
  catalogue CSV (about 0.4 MB). ESA's non-commercial terms recorded.
- Hubble cutouts of the SLACS, BELLS and BELLS GALLERY lenses from MAST (public; small cutouts around each lens;
  the script records every file size and checksum before anything is used).
