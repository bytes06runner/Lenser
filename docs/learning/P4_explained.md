# P4 explained: the pre-registration and its tools (D-052, D-053)

For Srijeet, written 2026-11-16. Code: `src/lenser/information.py` (prior-aware limit), `src/lenser/confirmatory.py`
(statistics). Plan: `docs/preregistration.md` (draft v2) and `docs/P4_build_plan.md`. No numbers here.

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
