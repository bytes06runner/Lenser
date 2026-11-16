# P4 build plan: from the closed decisions (D-052) to the `prereg-v1` tag

Written 2026-11-16 (Account B) for the coding session that follows. It turns `docs/preregistration.md` (draft v2)
into work packages. Each package: what to build, the formulation, how to know it is right, and what it must not do.
General rules for all packages: no number typed into code or docs that a script can derive (settings come from
`SimSettings`, configs and the registry; counts and levels are printed by scripts); commit configs before running;
tests on tiny fixtures; heavy CPU runs on the Mac, resumable (`lenser.checkpoint`); no code edits while a run is
writing results (D-050); explain every new file in `docs/decisions.md` and the P4 learning note; one independent
code check per package (research → code → QA).

## WP1. Prior-aware information limit (`lenser.information`)

**Why:** the flat-prior limit treats the lens as completely unknown, so it does not change when the lens
population widens (design v3, F3). But an observer trained on a population knows that population. In R0 the
lens is identical in every image, so knowing it is legitimate there; the shortcut only becomes an error when the
population widens. The yardstick must follow that.

**Formulation.** s = whitened signal, J = whitened Jacobian for m nuisance parameters, Σ = their covariance in
the rung's generating population. Marginalising Gaussian nuisance gives data covariance I + JΣJᵀ, hence
S/N² = sᵀ(I + JΣJᵀ)⁻¹s = sᵀs − sᵀJ(Σ⁻¹ + JᵀJ)⁻¹Jᵀs (Woodbury). Compute it in the m-dimensional form;
parameters with zero population spread are removed from J (infinite precision), parameters with a flat or
unbounded population keep zero precision.

**Build.** (a) `nuisance_prior_from_settings(settings, nuisance)` → per-parameter variance read from the
`SimSettings` fields that generate that parameter (Gaussian spreads directly; uniform ranges through the variance
of a uniform; relative-step parameters converted consistently with the Jacobian's units; real-galaxy source
parameters from the selection and placement ranges). A parameter the function cannot map raises an error; nothing
defaults silently. (b) `snr_prior` returned next to the existing measures by `image_information` and stored by
`scripts/p3_information.py`. (c) the ideal-observer ceiling Φ(d/2) as a small pure function with its assumptions
in the docstring.

**Right when:** tests show Σ → 0 equals the oracle and Σ → large equals the flat-prior value (to numerical
tolerance derived from the condition number, not a typed constant); the value is monotone in Σ; a toy Monte Carlo
(linear model, nuisance drawn from Σ, matched filter built with the marginal covariance) reproduces the predicted
detectability within its Monte Carlo error; on a tiny R0 fixture `snr_prior` is close to the oracle and on an
F3-large fixture it lies between the flat-prior value and the oracle.

**Then:** re-run the design variants R0 and F3 (new versioned config, new design split, Mac) to show the
prior-aware limit falling with F3 severity. This is descriptive and does NOT change the F3 severities.

## WP2. Line of sight for all classes (F6) and the combined rungs

**Build.** Let the no-substructure and vortex classes carry a pyHalo line-of-sight realisation without subhaloes
when `pyhalo_los_normalization > 0`, with the same per-ingredient random stream idea (the line-of-sight draw of a
lens must not change its other ingredients). Presets or config overrides for R4a and R4b as defined in the
pre-registration §3. If pyHalo cannot do subhalo-free line-of-sight realisations, stop, record the fallback
(cdm class only) in a decision entry, and continue.

**Right when:** with normalisation 0 every image is bit-identical to today's; with it on, only the deflection
from the added haloes changes (paired-image test); multi-plane works in the Kaggle-like environment (D-047).

**Then:** one design run (Mac) with F6 at 0.5 and 1 and both R4 rungs, to confirm they render and to record their
information limits before sealing.

## WP3. Sealed-set generator and cost estimate

**Build.** `scripts/p4_generate_sealed.py` driven by one ladder config (rung name → overrides, paired with the
sealed R0 test split in the registry): renders 2,500 per class per rung with checkpoints, re-uses unchanged
classes by reference to the paired set instead of re-drawing them, writes arrays, per-image parameters needed
later (Einstein radius, PSF width, noise level, galaxy ID), content hashes and `SEAL.json`; runs
`lenser.hashing.assert_disjoint` against the new train and validation splits (by content hash and ID; real
galaxies by pool). New registered train, validation, DANN-target and augmentation seeds in the registry.

**Cost first.** A script times a small fixture of every rung and prints the projected CPU hours, disk size and
upload size for the whole ladder, and the same for the information-limit runs (full sets for R0, F3, F5; first
1,000 per class elsewhere). It goes into a results file and the P3b/P4 page. If the projection exceeds what the
Mac can do in a few nights, stop and report (rule 8) with the options; do not shrink the plan silently.

**Right when:** a fixture ladder seals and re-opens through `lenser.seal.open_sealed_set` (after fixture tags in
a temporary repository); tampering with one byte is refused; pairing is verified (an unchanged class is
bit-identical to R0's; a changed rung differs only where the factor acts).

## WP4. Evaluation metrics and controls

**Build.** The class-conditional gap G_c(r) with its paired bootstrap; the intersection-union test for P-1;
difference of AUCs with stratified bootstrap for P-3; the coverage-0.8 threshold frozen from R0 validation;
seeds of every resampling derived by hashing the model, rung and test names; the lensing-blind floor (feature
list in a committed config, logistic model, same splits); worst-group and paired-flip summaries.

**Right when:** each statistic is tested on synthetic predictions where the answer is known (a calibrated model
gives a gap of zero within error; a planted gap is recovered; the intersection-union p-value is the larger of its
two parts); bootstrap resolution is checked against the smallest Holm level printed by WP5.

## WP5. The family file, power check and dry run

**Build.** `configs/prereg_family_v1.yaml` listing every confirmatory test (hypothesis, rung(s), class, model
unit, statistic, direction). A script prints the count and Holm levels and writes them to a results file used by
the page; the pre-registration text must agree with that file (test). Extend `scripts/p4_power.py` to the gap
statistic at 2,500 per class (power for gap differences of several sizes under the smallest Holm level).

**Dry run (the proof that the test can be done).** On a fixture ladder, with tiny throw-away models trained on a
fixture R0 split, run the complete path: seal → fixture tags in a temporary repository → frozen manifest →
evaluation through `open_sealed_set` → every confirmatory and secondary statistic → page. Nothing from the dry
run is a result; it lives in tests.

## After WP1-WP5

Generate the real sealed sets (Mac) → commit `SEAL.json` → independent audit of D-046 to D-052 and of this plan's
code → Srijeet's yes → `prereg-v1` → training on Kaggle GPU (estimate printed first) → `models-frozen-v1` → P5.

## Order and independence

WP1 and WP4 are independent of everything. WP2 before WP3's real generation (WP3's code can be written in
parallel on fixtures). WP5 last. Literature for U8, U11 and the calibration-floor references enters through
`scripts/lit_search.py` with a new dated config at any time before the paper cites them.
