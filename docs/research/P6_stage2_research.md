# P6 research: weaknesses of the five fixes, and what a second, registered stage should test

Date: 2026-11-24 (Account A). Written at Srijeet's request ("do proper research ... find if there are any fixes
can be done. Do major fixes if needed"). Three independent research agents (post-hoc methods under shift;
training-time and lensing literature; a critical review of our own fixes against the repo). This note types no
result numbers: the review's exploratory numbers came from scratch scripts and stay hypotheses until a committed
script reproduces them (rule 1).

**Literature status.** Every paper named below is a LEAD, not a citation. The agents checked each arXiv ID
against its abstract page (title and first author) but did not re-read full texts. A paper may be cited only after
it enters through `scripts/lit_search.py` (a dated config) and `scripts/make_bib.py`, and passes
`make verify-bib-online` (rule 5). Leads marked UNVERIFIED have no arXiv ID or DOI and may not be cited at all.

## 1. What the literature says about our stage-1 results

- **Temperature scaling fitted in distribution does not carry over to shift.** Under shift, calibration of every
  method degrades and deep ensembles degrade least (Ovadia et al., arXiv:1906.02530; ensembles:
  Lakshminarayanan et al., arXiv:1612.01474; Minderer et al., arXiv:2106.07998). Our fixes 1 and 5 fit this
  pattern; a calibrator that sharpens (T < 1) is the risky direction.
- **ReLU networks become confident far from the data** (Hein et al., arXiv:1812.05720). This explains why
  calibrators that only see logits cannot fix confident errors on clean-looking images.
- **Domain adaptation helps on the target it saw, not on unseen shifts, and often leaves the target overconfident**
  (DomainBed, Gulrajani and Lopez-Paz, arXiv:2007.01434; TransCal, Wang et al., arXiv:2007.08259; in lensing,
  Swierc and Zhao, arXiv:2311.17238; Agarwal et al., arXiv:2411.03334; Alexander et al., arXiv:2112.12121).
- **Closest lensing result to ours:** neural ratio and posterior estimators of subhalo populations are significantly
  biased under slight shifts, including source morphology (Filipp et al., arXiv:2411.05905). The lensing agent found
  no paper on calibration of substructure CLASSIFIERS under shift; this supports C001 but needs a formal P1-style
  re-check before any novelty wording.
- **The realistic-subhalo (pyHalo) failure is likely a simulator-physics gap, not a robustness gap:** a realistic
  CDM population is dominated by many low-mass haloes with a weak, diffuse signal, partly degenerate with the line of
  sight (leads: O'Riordan et al., arXiv:2509.02660; Dhanasingham et al., arXiv:2511.17732; Coogan et al.,
  arXiv:2209.09918; pyHalo, Gilman et al., arXiv:1908.06983). No augmentation or adaptation can teach a class
  boundary the training simulator never contains.

## 2. Weaknesses of stage 1 that must be fixed IN stage 1 (post hoc, labelled)

These do not change any registered test; they change how the results are read and shown. Status: hypotheses from
the review until `scripts/p6_posthoc.py` (to be written) reproduces them.

1. **Collapse.** On several shifted rungs every member of an ensemble gives (almost) every image one class with
   confidence near 1. There top-label ECE is at its maximum and cannot move, so ECE changes are ceiling effects.
2. **NLL depends on the clip.** On collapsed rungs a large share of images sit at the probability clip of
   `lenser.metrics.nll`, so NLL sizes (not directions) are artefacts of the clip. On R0, a small share of images
   carries most of the NLL. Brier score barely moves under fix 1 on collapsed rungs.
3. **Some S5 outcomes are fixed by mathematics.** Fix 2: the ensemble's NLL can never exceed the mean of its
   members' NLL (convexity of -log, Jensen's inequality), so "lower NLL on every rung" (C020) is guaranteed; only its
   size and the ECE rows are informative. Fix 1: when nearly all answers are confidently wrong, any T > 1 lowers NLL
   and any T < 1 raises it, so C019's pattern is the sign of T - 1.
4. **Fix 1's backfire for the scratch ResNet depends on the order** "pool, then scale" (registered) versus "scale
   each member, then pool": pooled ensembles are under-confident on R0, so the pooled temperature is below the
   members'. Report both orders (the registered one as registered).
5. **Seed variance is ignored**: S5 resamples images with the models fixed; at 7,500 images almost every row reaches
   the p-value floor. Report a seed-level bootstrap beside it.
6. **Reference points are missing**: the uniform predictor (NLL ln 3) and the lensing-blind floor must be shown
   beside every fix; fix 5's gains on the strongest blur and noise are the uniform answer.
7. **Fix 4 diagnostic** uses thresholded domain accuracy; a value far below 0.5 also means the domains are
   separable. Use |AUC - 0.5| or a fresh probe on frozen features (post hoc).
8. **Instrument rungs**: their prior-aware S/N is higher than R0's, yet the networks collapse there. That points to a
   pixel-scale, resampling or flux-scale mismatch rather than a harder image; worth a post-hoc diagnostic and a
   control rung in stage 2.
9. **The ideal-observer ceiling Phi(d/2) is saturated on every rung** and cannot separate rungs; an empirical
   in-domain ceiling (a network trained on each rung's own distribution) would be informative.
10. **Feature-space check for the pyHalo rung**: if realistic-CDM images fall inside the no-substructure feature
    cluster, no post-hoc method can flag them, which is itself a finding.

## 3. Candidate methods for stage 2 (ranked within each group)

Post-hoc, on frozen models, CPU only (leads):
1. **Feature-space abstention / OOD gating**: Mahalanobis or relative Mahalanobis (arXiv:1807.03888,
   arXiv:2106.09022), DDU feature density (arXiv:2102.11582), density-aware calibration (arXiv:2302.05118), SIRC
   (arXiv:2207.07506); with the caution that softmax confidence and ensembles often win for failure detection
   (arXiv:2211.15259). Risk-coverage curves / AURC (selective classification, arXiv:1705.08500).
2. **Last-layer Laplace** (arXiv:2002.10118; Laplace Redux arXiv:2106.14806): bounded confidence far from data.
3. **Guarded condition temperature (fix 5b)**: never below the R0-validation temperature, monotone in blur and
   noise; combined with a feature-distance term so shifts the metadata does not describe can still raise T.
   Successors in the literature: perturbation-based calibration (arXiv:2012.10988), multi-domain temperature
   scaling (arXiv:2206.02757), calibration for domain generalisation (arXiv:2104.00742).
4. **Pool-then-calibrate vs calibrate-then-pool** for ensembles (arXiv:2007.08792).
5. **Batch-norm statistics at test time** (arXiv:2006.16971, arXiv:2006.10963): ResNets only (ViT uses LayerNorm);
   transductive, labelled so. Not TENT (entropy minimisation sharpens, the wrong direction for us).
6. Weighted conformal prediction (arXiv:1904.06019) only as an illustration of its limits: our shifts change
   P(x | y), which is neither covariate nor label shift.

Training-time, GPU (leads):
1. **Domain-randomised training simulator** (arXiv:1703.06907): lens population, real and smooth sources, PSF,
   noise, pixel scale and resampling drawn over wide ranges, with whole shift families held out
   (leave-one-factor-out), so generalisation claims rest on unseen factors.
2. **Deep ensemble of that model** (5 seeds), without mixup (mixup + ensembles underconfident, arXiv:2010.09875).
3. **Shortcut control**: per-image flux normalisation or randomisation, a brightness-balanced validation set, and
   the brightness probe as a registered test (shortcut learning, arXiv:2004.07780; DFR last-layer retraining,
   arXiv:2204.02937).
4. **Weight averaging (SWAD)** (arXiv:2102.08604): the one domain-generalisation technique that helped consistently
   on DomainBed.
5. **Empirical in-domain ceiling**: one network trained on fresh renders of each key rung's own distribution.
6. Optional: AugMix-style consistency with lensing-physical operations (arXiv:1912.02781); multi-target DANN
   (expensive, least likely to fix calibration).
7. **pyHalo-trained check**: train on a realistic subhalo population; if its AUC is near chance at this image
   quality, the honest conclusion is "the classes are not separable here; low confidence is the right answer".

## 4. How stage 2 can be fair

Everything designed after seeing the v1 sealed results is post hoc on v1. Stage 2 is confirmatory only if:
its plan, configs and the SEAL.json files of a FRESH ladder (new base seed and split ids, and new held-out real
galaxies) are committed and tagged (`prereg-v2`) before any stage-2 model or method sees them; methods are designed
on training and validation data only; and the v1 sealed sets are declared a development set for stage 2.

Rough cost (projections, not results): the fresh ladder on CPU (about the v1 generation budget); post-hoc methods on
CPU; GPU for fix 3 (registered, stage 1), domain-randomised ensemble, in-domain ceilings and the pyHalo-trained check,
within about one or two weeks of free Kaggle quota.
