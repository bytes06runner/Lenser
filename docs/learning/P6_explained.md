# P6 explained: trying to repair the models, then testing better repairs on new exams (D-117 to D-145)

For Srijeet. DRAFT, started 2026-11-28 while the last stage-2 data were rendering. Sections 1-4 cover stage 1 (the
five registered fixes) and the design of stage 2. Section 5 is filled in only after the stage-2 confirm run and the
final P6 audit. No numbers are typed here: read them in the results files (rule 1). Claims you may use:
`docs/claims.md` C019-C022 once the P6 audit has marked them PASS, with their exact wording.

## 1. Stage 1: the five registered fixes, and what they did

Pre-registration (`prereg-v1`, amendment A5) named five repairs before any result existed. Each one was run exactly as
written, including the ones that came out badly. A fix that fails as registered is a finding, not a mistake to hide
(D-127).

| Fix | What it does, in plain words | What happened (files) |
|---|---|---|
| 1. Temperature scaling | divide the logits by one number T, chosen on clean validation images, so confidence matches accuracy there | `results/p6/s5_fix1_fix2_v1.json`, `posthoc_v1.json`. Helps the pretrained ResNet and the ViT; makes the scratch ResNet worse, because its pooled T is below 1 (it sharpens instead of softening) |
| 2. Deep ensemble | average five networks trained from different seeds | same files. Always better than the average member, but convexity guarantees that, so only the size of the gain says anything |
| 3. Augmentation | train on images with random blur, noise and lens changes | Kaggle GPU run `lenser-p6-fix3-aug-v1-s1` (frozen, `fixes-frozen-v1`); S5 on the sealed v1 ladder after `prereg-v2`: `results/p6/s5_fix3_fix4_v1.json` |
| 4. Domain adaptation (DANN) | train the network so a "which domain is this?" detector cannot tell clean from realistic images | `results/kaggle/p6_fix4_dann_v1/v1/results.json`, `results/p6/dann_probe_v1.json`, S5: `results/p6/s5_fix3_fix4_v1.json`. The built-in detector is fooled, but a fresh simple detector still tells the domains apart perfectly: the information was hidden, not removed |
| 5. Condition-aware temperature | a temperature that depends on the known blur width and noise level | `results/p6/s5_fix5_v1.json`. Helps on blur and noise rungs (mostly by moving towards "one third each"), hurts on the lens, source, dark-matter and line-of-sight rungs |

**The headline (C022, post hoc):** on almost every shifted exam, every uncorrected ensemble's Brier score is at or
above that of a model that always says "one third each" (Brier 2/3 for three classes). In plain words, under almost
every shift the models' probabilities are worse than honestly saying "I don't know".

*Analogy:* a weather forecaster who says "90% rain" every day of a drought is worse than one who always says "no
idea, 50/50". The first one sounds sure but misleads you.

## 2. Looking inside the networks (D-129 to D-132, post hoc)

- **Realistic dark matter looks like no dark matter to them.** On the pyHalo (F5) and line-of-sight (F6) exams, the
  true cdm images sit closest to the no-substructure group in the network's internal features. So the network's
  confidence cannot warn about them. A different signal can: how unfamiliar the image is to the network (the
  relative Mahalanobis score, below). It ranks the ResNets' mistakes much better than their confidence does.
- **The telescope-style exams fail for a mundane reason.** After the standard per-image brightness scaling, those
  images look much more contrasty than the training images. That is a preprocessing mismatch, not harder physics.
  Stage 2 adds a control exam (C2) to test exactly this.

## 3. Why a second stage, and why it is separately locked

Changing stage-1 fixes after seeing their results would be the real flaw (rule 2). So better repairs are tested in
stage 2, which has:
- its own written plan (`docs/preregistration_v2.md`, tag `prereg-v2`);
- its own locked models (`models-frozen-v2`, strictly after `prereg-v2`);
- a FRESH sealed test ladder (v2: new seeds, new held-out real galaxies, 25 rungs, seals committed before the tag).
  The v1 exams become a declared development set: we may look at them to design methods, and §8 of the plan lists
  every choice informed that way.

*Analogy:* stage 1 exams were used as practice papers. The real exam for stage 2 is a brand-new paper nobody has
seen, set before the students study.

## 4. The stage-2 methods and checks, in plain words

| Name | Idea | Plain words |
|---|---|---|
| M0 | baseline | the frozen stage-1 ensembles, unchanged |
| M1 | feature-gated abstention | measure how unfamiliar each image is in the network's features (relative Mahalanobis: distance to the nearest class group minus distance to a broad "everything" group). Refuse any image less familiar than 80% of clean validation images; score the rest. How many images it refuses depends on the exam: on clean images about a fifth, on far-shifted exams most or all of them |
| M2 | last-layer Laplace | treat the last layer's weights as uncertain (a bell curve around the trained values), so predictions get less sure far from the training data |
| M3 | guarded temperature | dropped before the tag (D-148): it had no confirmatory test. Listed only so the numbering makes sense |
| M4 | calibrate-then-pool | scale each member's temperature first, then average (the order that worked better in stage 1) |
| M5 | domain-randomised training | retrain the pretrained ResNet on images with randomly varied blur, noise, lens population and source brightness, with whole shift families held out to test true generalisation |
| M6 | M5 + M1 | both together |
| K1 | in-domain reference | train one model directly on each hard family's own images: how good could a model be if it had seen this shift? |
| K2 | separability check | train on pyHalo images: can this network tell realistic dark matter from none at all? If not, no repair could help on F5 |

**The main score** is the worst-class Brier: the Brier score of the class the model does worst on. It stops a method
from looking good by softening one class's mistakes while the other two stay broken.

**When does a method count?** (plan §4-§5)
- It **helps** on an exam if it is significantly better than its comparator: a paired bootstrap test, Holm-corrected
  for the many exams, with images resampled in whole galaxies where real galaxies are reused. At least 4 of the 5
  seeds must also point the same way.
- A significant change smaller than a pre-set minimum (0.01 in worst-class Brier, or 10% of the comparator's
  AUGRC for M1/M6) is labelled **negligible change**, not helps (D-151).
- It **fixes** the exam if, in addition, its worst-class Brier is clearly below the pre-set bar of 0.60 (safely
  better than the uniform 2/3).
- A family (for example "blur") is fixed if most of its severities are fixed.
- The verdict is "yes, post hoc" if one post-hoc method fixes at least 5 of the 10 families on the pretrained
  ResNet and at least 3 on each other network. It is "yes, by retraining" if M5 or M6 fixes at least 3 of the 5
  families it never saw in training.
- Either way, the method must not make clean images (R0) worse beyond a small, pre-set margin.

## 5. Stage-2 results (to be written after the confirm run and the P6 audit)

Placeholder. Filled in from `results/p6/stage2_confirm_*.json`, `stage2_stats_*.json` and `stage2_checks_v1.json`.

**How the README shows results (D-152).** `scripts/make_readme.py` reads the committed results files and the
claims register and rewrites one marked section of `README.md`, plus two figures. Think of it like the paper's
auto-generated macros: nobody types a number into the README, and `tests/test_readme.py` fails if the section and
the files disagree. Only claims whose audit says PASS are written out in full.

## 6. Questions (answers at the bottom)

1. Why is a fix that made things worse still reported, unchanged?
2. Why does averaging five models "always help", and why is that not impressive on its own?
3. The DANN detector was fooled. Why does that not mean the domains now look the same to the network?
4. Why can a network's softmax confidence never flag the realistic dark-matter images, while an unfamiliarity score can?
5. Why does stage 2 need brand-new test images instead of the v1 ladder?

---
---
---

**Answers**

1. Because it was registered before the results. Changing or dropping it afterwards would let us pick only the good
   outcomes, which is exactly the bias pre-registration exists to stop. A registered failure is evidence.
2. The log loss and Brier score are convex: the score of an average is at most the average of the scores (Jensen's
   inequality). So the ensemble cannot lose to its average member; only how much it wins is informative.
3. Because a fresh, simple detector trained afterwards on the same features still separates them. The network
   learned to defeat one particular adversary, not to remove the difference.
4. In feature space those images sit next to the no-substructure group, so the classifier is confidently "no_sub".
   But they are a bit less typical than real training images, and a distance-based score sees that.
5. We used the v1 results to choose and tune stage-2 methods. Testing on the same images would reward tuning to
   those images. A fresh, sealed ladder gives an honest test.
