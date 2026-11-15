# Where the project stands, in plain words, and how to make it stronger

Date: 2026-11-16 (Account A), written at Srijeet's request. No result numbers here (rule 1).
Checked again on this date: upstream ML4SCI/DeepLense is still at `0f17e80` and DeepLenseSim at
`a0c0191` (no changes since P1/P2); two fresh web searches found no new paper on calibration or
abstention of substructure classifiers under shift. The novelty verdict (gap open but narrow) stands.

## 1. What we are doing, in simple terms

- Dark matter cannot be seen. A galaxy full of it bends the light of a galaxy behind it into arcs.
  Small dark clumps leave tiny wiggles in those arcs, and different dark-matter theories predict
  different wiggles.
- DeepLense trains neural networks on **simulated** arc images to say which theory made the wiggles
  (no clumps / cold-dark-matter clumps / axion-like vortices).
- **We do not find or explain dark matter.** We test the testers: when the images become more like real
  telescope data (blur, noise, real galaxy shapes, clumps along the line of sight), does the network
  (a) stay accurate, (b) stay honest about how sure it is, (c) know when to say "I don't know",
  and (d) do the usual repairs bring honesty back, or only accuracy?
- Analogy: a medical test validated only on textbook cases. We check it on messy patients, and we
  check whether its "95% sure" still means 95%.

## 2. Honest answers

- **Will our outcome beat everything in the field?** No, and the paper must not say so (rules 6, 12).
  It is a careful measurement study of one narrow, useful question. Its value is trust: fixed rules
  before results, every number reproducible, negative results reported. That is publishable at a
  workshop (ML4PS) and, with the full ladder, a journal such as RASTI; it is not a breakthrough claim.
- **Is this GSoC level?** The engineering discipline (provenance, sealed tests, audits, verified
  citations) is above what a typical student project shows. The science is not there yet: we have no
  shifted-data result, and our first ResNet-18 baseline is below the published number (D-032; the v2
  diagnostic is running). Judge again after P5.
- **Can we email ML4SCI / get into GSoC after this?** Emailing is fine at any time through
  ml4-sci@cern.ch (their pages say not to contact mentors directly). Getting into GSoC is a separate
  process and not guaranteed: for 2026, applicants had to submit a CV, a proposal and **solutions to
  the project's test tasks** through a form, and proposals must fit an idea on the organisation's
  list. The 2027 ideas, tests and dates are not published yet (unverified until they are).
  Our P3 baseline on the Kaggle copy is the same kind of task as their classification test, so that
  work carries over.

## 3. What the DeepLense repository does and does not do (from P1/P2 evidence)

| DeepLense has | DeepLense does not have (our room) |
|---|---|
| Many classifiers for the 3-class task (CNN, transformers, equivariant, physics-informed, self-supervised) | Any calibration metric, abstention, or out-of-distribution evaluation in code (upstream scan: zero matches) |
| Domain adaptation between two simulated sets, judged by accuracy and AUROC | Whether adaptation restores honest confidence |
| Simulators "Model I-IV" (DeepLenseSim) | Working dataset links (all dead), seeds, checksums; Models II/III do not add noise as coded; point-mass subhalos only |
| Real-image work for lens *finding* and super-resolution | Real-image or realistic-image tests of the dark-matter *classification* |

## 4. How to make the science stronger (ranked; items marked * need Srijeet's decision)

1. **Sound baselines first.** Finish the v2 diagnostic; then train the study models once on the
   simulator with the chosen recipe and 5 seeds (CNN and transformer both pretrained, plus the
   from-scratch CNN for comparison with upstream).*
2. **Turn each rung into a dose-response curve.** Not one step per factor but several severities
   (e.g. noise level, blur width, number of line-of-sight halos), as in corruption benchmarks
   (`hendrycks2019b`). A curve shows *where* honesty breaks, which is far more informative than one point.*
3. **Ground every rung in physics.** Instrument settings for Euclid- and HST-like images from
   lenstronomy's published observation settings (and actually add the noise, unlike upstream Models
   II/III); real galaxy sources with a checked licence; line-of-sight halos from pyHalo; lens-model
   complexity (multipoles) as an extra factor (`oriordan2023`).
4. **Shortcut audit.** Before the ladder, test whether the classifier uses physics or simulator
   quirks (brightness, fixed lens shape, fixed subhalo count: P2 findings H1-H5), e.g. by matching
   those nuisance statistics across classes. If accuracy collapses, that is itself a result.*
5. **More realistic clumps.** Point-mass subhalos are a crude stand-in; an extra factor with extended
   (NFW-type) subhalos from pyHalo tests whether conclusions survive better physics.*
6. **Evaluation that cannot be gamed.** Proper scores (NLL, Brier) as primary, debiased calibration
   error, risk-coverage areas, paired statistics with multiple-test correction
   (`docs/research/P3_methods_review.md`). Fix all of it in the P4 pre-registration.
7. **A use-case for abstention.** Frame "I don't know" as triage: which lenses deserve expensive
   follow-up modelling. Report how many confident-and-wrong cases a survey would follow up.
8. **A first look at real images (later list unless approved).** Run the frozen models on real lens
   cutouts with no labels and report only label-free quantities (confidence distribution, abstention
   rate). It cannot validate anything, but it shows whether real data look "in distribution".*
9. **Give back upstream (drafts only; Srijeet sends).** A small calibration/abstention evaluation
   utility for DeepLense classifiers, a data note with checksums, and the reproducibility findings
   (EMAIL-002, ISSUE-001). These are natural GSoC-proposal material.

## 5. What would make a GSoC 2027 application strong (plan, not a promise)

- Solve the official 2027 test tasks early and well (watch the ML4SCI ideas page; unverified dates).
- Attach evidence: this repository (make it public once the paper draft exists), the workshop paper
  or preprint, and one coordinated upstream contribution.
- Fit an idea on their list. Likely homes for our angle: foundation-model generalisation across
  observing conditions, domain adaptation, or physics-guided learning on real images, with our
  stress test as the evaluation part.
- Email ml4-sci@cern.ch first (EMAIL-002 now; EMAIL-001 with results after P5).
