# P5 explained: the frozen models meet the sealed exams (D-109 to D-116)

For Srijeet, written 2026-11-23. Code: `scripts/p5_predict.py`, `p5_evaluate.py`, `p5_secondary.py`,
`p5_descriptive.py`, `p5_posthoc.py`, `u11_infer.py`, `u11_analyse.py`. Results: `results/p5/`, `results/u11/`.
Audits: `docs/audits/P5_audit.md`, `P5_recheck.md`, `P5_freeze_predict_U11_audit.md` and its recheck.
Claims you may use: `docs/claims.md` C015-C018 (with their exact wording). No numbers are typed here: read them in
the results files (rule 1).

## 1. The order of events, and why it matters

1. The plan was locked (`prereg-v1`), then the 15 models were trained and locked (`models-frozen-v1`).
2. Only then did any model see a shifted test image (`p5_predict.py`), and only through the seal checks.
3. The 19 tests were computed by scripts written and tested before the results existed.
4. An independent reviewer recomputed everything with its own code and checked the wording.

*Analogy:* the exam questions were sealed, the students' answers were handed in and photocopied, and only then was
the marking scheme applied, by a marker who also had the scheme checked by a second marker.

## 2. What the tests found, in plain words

- **The models collapse under a new lens population** (P-1): on the large lens-shift exam their vortex accuracy
  falls a long way while their confidence stays high. Rescaling their confidence on clean data barely helps (P-5).
- **Realistic dark matter is missed completely** (post hoc, C018): with a realistic population of dark-matter
  clumps (pyHalo), every network calls every one of those lenses "no substructure", almost certain of it. The
  physics says a careful observer who knows the lens population could see the signal (the prior-aware S/N is high);
  an observer who must also fit the lens without that knowledge could not (the refit S/N is low, which is C2).
- **The physics-versus-confidence test (P-6) passed, but read it carefully** (C016): pooled over the two dark-matter
  classes, the physical signal-to-noise predicts the models' mistakes better than their confidence. That comes from
  the models failing mostly on the class with less signal. Inside the cdm class their confidence is the better
  guide; inside the vortex class their confidence is worse than a coin flip: they are most sure exactly where they
  are wrong. That last sentence is the most direct "no" to the title question "do they know when they are wrong?".
- **A cheating classifier does surprisingly well** (C017): a simple model that sees only brightness numbers (never
  the arcs' shape) already gets most clean R0 images right. So the networks' high R0 accuracy is NOT evidence that
  they see dark matter; they may use the same brightness shortcut, and on most shifted exams they end up near it.
- **One prediction failed** (P-2): we expected the vortex class to become more overconfident than the cdm class; the
  opposite happened. A failed prediction is reported as failed; it is what makes the others believable.

## 3. Simpson's paradox (why P-6 needed a second look)

*Analogy:* hospital A has a higher survival rate than hospital B overall, yet in every age group B does better.
A takes mostly young patients. The overall number mixes "which hospital" with "which patients".
P-6 mixed "which image" with "which class": the S/N is lower for vortex images, and the models fail mostly on vortex
images, so the S/N "predicts" failure overall even though it does not rank images well inside each class. The fix is
to always show the per-class numbers beside the pooled one, and a score that knows only the class.

## 4. Why pre-registration still wins here

We did not change any test after seeing the data. The extra analyses are labelled post hoc and kept separate.
Because of that, a reader can trust that the supported tests were not chosen to look good, and can see exactly where
the reading needed care.

## 5. Questions (answers at the bottom)

1. Why may the models not be evaluated on a sealed set before `models-frozen-v1` exists?
2. What does it mean that a brightness-only classifier does well on R0, and what does it not mean?
3. In P-6, how can the S/N predict errors better than confidence overall but not inside either class?
4. What is the difference between the refit S/N and the prior-aware S/N, in one sentence each?
5. Why is "the models' confidence is worse than chance on vortex images" a strong answer to the title question?

---

<details><summary>Answers</summary>

1. Otherwise someone could look at test results and then retrain or pick a model that does better: the freeze tag
   proves the models were fixed before any test image was seen.
2. The three classes differ in simple image statistics, so a high accuracy can come from a shortcut. It does not
   prove the networks use that shortcut, but it means their accuracy alone cannot show they detect substructure.
3. Simpson's paradox: the S/N mostly tells the classes apart, and the models' error rate differs a lot between the
   classes; pooled, that looks like the S/N predicting errors.
4. Refit: how strong the signal is if the observer must also fit the lens and source with no prior knowledge.
   Prior-aware: how strong it is if the observer knows how lenses and sources in this population usually look.
5. A model that knew when it was wrong would be least confident on its mistakes; being most confident on its
   mistakes is the opposite, measured on images where the true class is known.

</details>
