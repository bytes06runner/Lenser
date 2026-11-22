# P4 explained: the pre-registration and its tools (D-052, D-053)

For Srijeet, written 2026-11-16. Code: `src/lenser/information.py` (prior-aware limit), `src/lenser/confirmatory.py`
(statistics). Plan: `docs/preregistration.md` (v1, frozen by the tag `prereg-v1`), amendments in
`docs/preregistration_amendments.md`, build plan `docs/P4_build_plan.md`. No numbers here.

## 1. Pre-registration in one paragraph

Before any trained model sees a shifted test image, we write down exactly what we will measure, how, on how many
images, and what result would count AGAINST each prediction. Then we lock it with a git tag. Anything we think of
later is labelled "post hoc". This stops us (even unconsciously) choosing the analysis that gives the nicest story.

## 2. A fourth yardstick: the prior-aware information limit

*Analogy (the dented car again, see `P3_information_limit_explained.md`).* The oracle knows the exact undented car;
the flat-prior limit knows nothing about the car. A real mechanic is in between: they know **what cars of this
model usually look like**. If every car in the showroom is the same model and colour, the mechanic effectively knows
the undented car. If the showroom has many models, they know less.

In our simulator the "showroom" is the population of lenses and sources a rung draws from. In R0 every lens has the
same mass and shape, so an observer trained on R0 legitimately knows the lens: using the ring size there is not
cheating. On the lens-diversity rung (F3) lenses vary, and the same habit becomes an error. The prior-aware limit
measures exactly that.

**Formula.** b = the dark-matter signal divided by the noise (per pixel), A = how the image changes when each lens or
source parameter changes (divided by the noise), Sigma = how much each parameter varies in the population:

    S/N^2 = b^T (I + A Sigma A^T)^-1 b

Read it as: the signal measured against the noise PLUS the extra variation that the population of lenses adds.
Equivalent form (what the code computes): the smallest value of ||b - A x||^2 + x^T Sigma^-1 x over parameter shifts x,
i.e. "how well can a plausible shift of the lens and source imitate the signal, with a penalty for implausible
shifts". Sigma = 0 gives the oracle; Sigma very large gives the flat-prior limit.

**Where Sigma comes from.** `nuisance_prior_from_settings` reads it from the simulator settings, following the
simulator's own drawing rules (for example the Einstein radius is lognormal because the lens mass is drawn on a log
scale; the source position is uniform in a box, variance = width^2 / 12). Nothing is typed in. A test draws thousands
of lenses from the simulator and checks each variance against the formula.

**Best possible accuracy.** If two classes differ by a signal of S/N d, no classifier can beat accuracy Phi(d/2)
(Phi = the normal distribution's cumulative function) in this simplified Gaussian picture. A Monte Carlo test checks
both this and the formula above.

## 2b. Line-of-sight haloes (WP2, D-055, D-056)

*Analogy:* looking at a dented car through a window with smudges on it. The smudges (dark-matter haloes between us
and the lensed galaxy, at many distances) are there whatever the car looks like, so every class gets them.

- They come from pyHalo, drawn from their OWN random stream, so switching them on changes nothing else about an image
  (the same subhaloes, lens and galaxy: the rungs stay paired).
- If an observer knew exactly where every smudge was, they would not matter, and our first version of the yardstick
  silently assumed that. A real observer does not know them. So we draw dozens of OTHER possible sets of smudges for
  the same lens, measure how much they make the image wobble, and count that wobble as extra noise:
  S/N^2 = s^T (N + J Sigma J^T + C_LOS)^-1 s. This drops the available signal a lot.
- With only a few dozen samples the wobble is under-estimated, so we compute it with 16, 32 and 64 samples from the
  same draws and require the answer to settle (median change below 5% from 32 to 64), a rule written down before the
  run.

## 2c. The corrected line-of-sight estimate (D-057, D-058)

*Analogy:* judging how much a window's smudges blur a view from only 64 photos of other windows. With few photos you
underestimate how varied smudges can be, so you think you see more clearly than you really would. The plug-in
estimate is exactly that: always a bit too optimistic, and comparing 32 photos with 64 cannot reveal by how much.

The fix comes from random-matrix theory: stretch the measured variability by a computed factor t* (from the photos
themselves) so that, on average, it behaves like the true variability. A toy with a known answer shows the stretched
value is right within 1% while the plain one was up to 19% too optimistic. When the photos are too few for any
stretch to work, the image is flagged instead of reported. Two other numbers bracket it: the plain value (too
optimistic) and a "cross-fit" (build the detector from some photos, test it on the others: a conservative value).

## 2d. The sealed ladder (WP3, D-059, D-060)

*Analogy:* exam papers printed in advance and put in sealed envelopes, one envelope per difficulty level, all asking
about the same set of lenses. `scripts/p4_ladder.py generate` prints a level block by block (a power cut only loses
the block being printed); `seal` closes the envelope only if every page is there, nothing extra is inside, the pages
were printed from committed code with the current settings, and the print log matches; `SEAL.json` (the list of page
fingerprints) is committed to git before the pre-registration tag, so nobody, including us, can swap a page later.
`disjoint` checks that no exam page is also in the study material (training images). `estimate` times a few pages
of every level on separate practice lenses to project the cost before printing anything.

## 2e. Running the 16 tests (WP5, D-060)

The 16 confirmatory tests are written in a file (`configs/prereg_family_v1.yaml`), not just in prose, and
`lenser.evaluate` computes them from the models' answers. `scripts/p4_family.py` checks the file against the
pre-registration (same count, same hypotheses) and that 10,000 bootstrap resamples are enough to reach the strictest
Holm level (0.05 / 16). A "dry run" test does the whole thing on a toy ladder with toy models inside a throw-away git
repository, including the seals and tags, and then proves that changing one bit of an exam page is still caught.
That dry run found one gap: one undefined test used to stop all others; now it simply counts as "not supported".

## 2f. Update of 21 November: 19 tests, the tag, and the first amendment (D-083 to D-095)

- **19 tests, not 16.** P-6 was added before the tag (D-083): on the large lens-shift rung, does the physical
  information in each image (the prior-aware S/N) predict which images the ensemble gets wrong better than the
  ensemble's own confidence does? If yes, the model "does not know when it is wrong" in a measurable way: something
  outside the model knows better. It is the paper's title question turned into a test (one per architecture: 3 more).
- **The tag.** `prereg-v1` (commit `a173c27`) now fixes the plan. Think of it as a sealed envelope posted to
  yourself: the date stamp proves what you wrote before the exam. It was made after three independent checks, with
  two verified copies of every exam set, and only once the test suite also passed on a fresh, minimal install.
- **Amendment A1.** While writing family S1 (a secondary family), a test found that it could never pass: with 2,000
  resamples a two-sided p-value cannot be smaller than about 1 in 1,000, but Holm's first bar for 60 tests is 1 in
  1,200 (question 5 below is exactly this). The fix (10,000 resamples) is written in
  `docs/preregistration_amendments.md`, dated and tagged `prereg-v1-a1`, before any model exists. Honest science
  does not hide a mistake in the plan; it fixes it in the open, says when, and shows it could not have been chosen
  to get a nicer result.
- **Checks on the evaluation script.** `scripts/p5_evaluate.py` only accepts inputs it can trace: predictions made by
  the frozen models (weights hashes), on the sealed images in the right order (image-array hash), with temperatures
  fitted on validation images only, and information values from exactly the registered runs. A reviewer found four
  holes in the first version (D-094); each now has a test.
- **Two new measuring sticks (D-092):** *smooth ECE* replaces the bins of the usual ECE with a smooth kernel, so the
  number does not depend on where bin edges fall; *failure-detection AUROC* asks only "are the wrong answers the
  less confident ones?", independent of how many wrong answers there are.

## 2g. Update of 22 November: the descriptive analyses (D-107)

Beside the 19 tests, the plan promised five plain descriptions, now coded (`scripts/p5_descriptive.py`):
- **Answering only when confident.** Each model gets one confidence cut-off, set on the practice (validation) images
  so that it answers 80% of them. The same cut-off is then used on every exam set. On a shifted set, a model that
  knows it is out of its depth should answer fewer images, and be right more often on those it answers.
- **Worst group.** Lenses are split into small, medium and large Einstein radius (the radius of the ring). Which
  class and size does the model fail most often? Averages can hide one group that always fails.
- **Flips.** The same lens in two populations: how often does the answer change, and does it change from right to
  wrong or from wrong to right?
- **The physics ceiling.** If a lens carries a signal-to-noise of d, no method can tell "clumps" from "no clumps"
  more accurately than Φ(d/2) (Φ is the bell-curve area). The model's accuracy on the same lenses sits beside it:
  the gap is room for improvement; a model above the ceiling would mean a bug or a shortcut.
- **A cheating baseline.** A simple classifier that sees only brightness numbers (total light, ring size, a radial
  profile), never the shape of the arcs. If it does well, the classes differ in something trivial and the networks'
  accuracy must be read against it.

## 3. The confidence gap, and a mistake the tests caught

**Gap for class c** = (how sure the model is, on average, when it says "c") minus (how often it is right when it
says "c"). Positive = overconfident.

The first version (D-052) averaged over images whose TRUE class is c. A test with a perfectly honest toy model
(labels drawn from its own probabilities) showed that version is not zero when classes differ in difficulty: looking
only at images that really are "c" quietly favours the cases the model got right. Conditioning on what the model SAID
removes that bias. We fixed it before any evaluation (D-053). This is why tests come before results.

## 4. The statistics, in plain words

- **Paired bootstrap:** the same lens appears on every rung, so we resample lenses (with replacement) thousands of
  times and recompute the difference each time. The share of resamples that do not show the effect is the p-value.
  When rows from several rungs are pooled (P-3), a lens and all its rungs are drawn together: treating four copies
  of one lens as four independent images would make us four times too sure (the reviewer caught this).
- **Linearity check:** the prior-aware limit assumes the image changes linearly when a lens or source parameter
  changes by its typical spread. We render the image at plus and minus one spread and measure how far it departs
  from the straight-line prediction; that number is reported next to the limit.
- **Exact McNemar (one-sided):** among lenses where the answer changed between two rungs, did it change from right to
  wrong more often than from wrong to right? Under "no effect" each change is a coin flip.
- **Intersection-union test (P-1):** P-1 needs two things at once (accuracy falls AND the gap grows), so its p-value
  is the larger of the two.
- **AUC difference (P-3):** does the refit S/N rank right-versus-wrong answers better than the oracle S/N?
- **Holm correction:** 16 confirmatory tests at once would produce false alarms by chance; Holm raises the bar
  step by step so the chance of even one false alarm stays at 5%.
- **Lensing-blind floor:** a simple classifier that only sees brightness, ring size, shape and a radial profile,
  without any lensing model. If it does well, the classes differ in trivial ways and the deep models must be judged
  against it.

## 5. Questions (answers at the bottom)

1. Why can a model that is near-perfect on vortex images in R0 still be honest there?
2. What happens to the prior-aware limit when the population of lenses gets wider?
3. Why condition the gap on the predicted class rather than the true class?
4. Why is P-1's p-value the larger of two p-values and not their product?
5. What is the smallest p-value a bootstrap with B resamples can give, and why does it matter for Holm?

---

<details><summary>Answers</summary>

1. In R0 every lens is identical, so the ring size really does reveal the class; an observer who knows the
   population knows that. The prior-aware limit treats the lens as known there (only the source position still
   varies, so it sits a little below the oracle).
2. It falls towards the flat-prior limit, because more of the signal can be imitated by a plausible lens.
3. For a perfectly calibrated model, the share of correct answers among "c" predictions equals the average
   confidence of those predictions, so the gap is zero; grouping by the true class selects on the outcome and is
   biased when classes differ in difficulty.
4. Both effects must hold; rejecting "not both" needs each one rejected, and the test is valid at the level of its
   weakest part. A product would be far too optimistic.
5. 1 / (B + 1). If that is above the smallest Holm level, the test can never pass, whatever the data.

</details>
