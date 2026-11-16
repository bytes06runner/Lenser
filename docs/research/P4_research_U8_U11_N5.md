> Research note (agent-assisted, 2026-11-16). References are NOT yet citable: they must enter through `scripts/lit_search.py` and `make verify-bib-online` first (rule 5). Instrument pixel scales marked "(instr.)" are unverified.

# Research note: U8 shortcut controls, U11 real-lens look, N5 ECE noise floor

Date: 2026-11-16. Every arXiv ID / DOI below was resolved during this session (arXiv abs page or
Crossref). None has yet passed `make verify-bib-online` / `scripts/lit_search.py`; they must enter
the repo through that pipeline before being cited. Instrument pixel scales marked (instr.) are
standard instrument facts, not taken from a fetched source here; check them against the
instrument handbooks before they go into `docs/data_cards.md`.

---

## 1. U8: shortcut controls

### (a) State of the art
- Geirhos et al., "Shortcut learning in deep neural networks", arXiv:2004.07780 (Nat. Mach. Intell. 2020, DOI 10.1038/s42256-020-00257-z): defines shortcuts as decision rules that work on the i.i.d. test set but fail under shift; recommends out-of-distribution tests and checking against simpler baselines.
- Sagawa et al., Group DRO, arXiv:1911.08731: report worst-group accuracy over groups defined by (label, spurious attribute); average accuracy hides shortcut reliance.
- Lapuschkin et al., "Unmasking Clever Hans predictors", arXiv:1902.10178: shows high-accuracy models that use artefacts (e.g. watermarks); uses attribution plus intervention.
- Adebayo et al., "Sanity checks for saliency maps", arXiv:1810.03292: several saliency methods barely change when model weights or labels are randomised, so saliency alone is not evidence.
- Hermann & Lampinen, arXiv:2006.12433: when two features both predict the label, networks prefer the easier, more linearly decodable one and suppress the other. This is the mechanism to expect here (ring size is easy; subhalo perturbations are faint).
- Kaushik et al., arXiv:1909.12434, and Veitch et al., "Counterfactual invariance to spurious correlations", arXiv:2106.00545: counterfactual pairs (change only one factor) are the cleanest test; Veitch et al. formalise "predictions should not change when only the nuisance factor changes".
- Zech et al. 2018, PLOS Med., DOI 10.1371/journal.pmed.1002683, and DeGrave et al. 2021, Nat. Mach. Intell., DOI 10.1038/s42256-021-00338-7: medical-imaging cases where networks learned hospital/source artefacts; used site-prediction and matched/external test sets as evidence.
- Astronomy: Ciprijanovic et al., DeepAdversaries, arXiv:2112.14299 (galaxy-morphology CNNs break under small noise/PSF perturbations); Alexander et al., arXiv:2112.12121 (DeepLense domain adaptation; accuracy loss under sim-to-sim domain change). I found no lensing-substructure paper that runs a formal shortcut/counterfactual audit. That is a gap; it is not yet a novelty claim and needs the P1-style novelty check before anyone says "first".

### (b) Recommended protocol (pre-register in P4 §controls)
Use the simulator's ability to render twins with shared seeds. Every paired render shares source, lens light, PSF and noise realisation; only the named factor changes.

1. **Statistic-only floor ("lensing-blind" baseline).** Train a gradient-boosted tree / logistic model on ~10 scalar image statistics with no spatial lensing information: total flux, peak flux, second-moment ring radius (a theta_E proxy), ellipticity of the light, pixel-value quantiles, azimuthally averaged radial profile (8 bins), and low-k power. Same train/val/test splits. Report its accuracy with a 95% bootstrap interval. If it is far above chance (1/3), the classes differ in trivial statistics and the network accuracy must be read relative to this floor.
2. **Matched-statistics test set.** From the existing in-distribution test pool, select by rejection sampling (or importance weights) so that theta_E, total flux and per-image S/N have the same distribution in all three classes (equal-count bins in theta_E x flux). Report CNN/ViT accuracy, ECE and the statistic-only baseline on the matched set. The baseline should drop to about chance; the network should not drop much if it uses substructure.
3. **Worst-group evaluation.** Groups = class x theta_E tercile (9 groups). Report worst-group accuracy and confidence beside the average (Sagawa et al.). This directly tests the P3 ring-size finding.
4. **Counterfactual intervention A (signal on/off).** For each test lens render (i) macro lens only, (ii) + CDM subhaloes, (iii) + vortex, same everything else. Measure the change in logit/probability between twins. A network using substructure must move the prediction; read the size of the move against the oracle and marginalised S/N of that image (U2/U3). Twins with S/N below the detection threshold should not move much, and the model should not be confident on them.
5. **Counterfactual intervention B (nuisance sweep).** Hold the substructure realisation fixed and sweep the main-halo Einstein radius (e.g. 5 values over the training range, plus 1-2 just outside). Report d p(class)/d theta_E and the fraction of label flips. Define a shortcut index = mean |Δp| from the nuisance sweep / mean |Δp| from intervention A. Pre-register a threshold (for example, index > 0.5 means "nuisance dominates").
6. **Saliency: qualitative only**, with the Adebayo model-randomisation check run first. It never counts as evidence in `docs/claims.md`.

### (c) Risks and caveats
- Einstein radius is not a pure nuisance: a larger ring covers more area, so the substructure signal (and the information limit) genuinely depend on theta_E. Some theta_E dependence is correct behaviour. Always compare the network's theta_E dependence with the information limit's theta_E dependence; only the excess is a shortcut.
- "Fixed substructure" under a mass change must be defined before running: fixed subhalo masses and positions in arcsec, or scaled with theta_E? Changing the host mass also changes pyHalo populations if regenerated. Pre-register one convention.
- Matching by rejection shrinks sample size; compute power for the matched set in `scripts/p4_power.py`.
- The statistic-only baseline can be made too weak or too strong by feature choice; commit the feature list before seeing results.

---

## 2. U11: label-free look at real strong lenses

### (a) What exists
| Collection | Source / access | Imaging | Number | Terms | ML use on it |
|---|---|---|---|---|---|
| SLACS | Bolton et al. 2008, arXiv:0805.1931; HST ACS images via MAST / Hubble Legacy Archive | HST ACS F814W (also F555W some), drizzled to about 0.05"/pix (instr.) | 131 candidates; 70 clear + 19 probable lenses; SIE models for 63 | Public archive data; MAST requests the HST acknowledgement text and a data DOI (archive.stsci.edu/publishing/data-attributions). No formal open licence: record as "public, acknowledgement required" | LeMoN, arXiv:2210.10793 (BNN trained on HST-like sims, applied to a SLACS pilot set, "unbiased estimates of their SIE parameters"); Shajib et al. arXiv:2008.11724 gives conventional models of 23 SLACS lenses (useful reference) |
| BELLS | Brownstein et al. 2012, arXiv:1112.3683; HST ACS via MAST | HST ACS F814W | 25 definite + 11 probable | as SLACS | none found in this session |
| SL2S (HST follow-up) | HST via MAST | HST ACS/WFC3 | tens | as SLACS | Hezaveh et al. arXiv:1708.08842 demonstrated CNN lens-parameter estimation on HST SL2S images |
| Euclid Q1 lens catalogue | Walmsley et al. arXiv:2503.15324; images via ESA Euclid archive / IRSA | Euclid VIS, about 0.1"/pix (instr.), plus NISP | 497 candidates, 250 grade A | CC BY-NC 3.0 IGO; credit "ESA Euclid/Euclid Consortium/NASA/Q1-2025", data DOI 10.57780/esa-2853f3b (cosmos.esa.int/web/euclid/q1-data-credits) | none for substructure classifiers found |
| HSC SuGOHI | Sonnenfeld et al. arXiv:1704.01585 and later papers; HSC-SSP public releases | ground-based, about 0.17"/pix, seeing ~0.6" (instr.) | thousands of candidates (15 definite in paper I) | HSC-SSP acknowledgement text required (hsc-release.mtk.nao.ac.jp) | Gawade et al. arXiv:2404.18897 (CNN for theta_E on 182 HSC lenses; argues for subtracting lens light); Schuldt et al. HOLISMOKES IV arXiv:2010.00602; Alexander et al. arXiv:2112.12121 ApJ version adapts a sim-trained lens finder to HSC |
| Legacy Survey candidates | Huang et al. arXiv:1906.00970 | ground-based DECam, about 0.26"/pix (instr.) | hundreds | Legacy Surveys acknowledgement text required | lens finding only |

### (b) Recommendation
1. **Primary: SLACS (plus BELLS) HST ACS F814W cutouts.** Closest to the training domain (space-based, about 0.05"/pix, galaxy-scale lenses with Einstein radii ~1"), well-studied, public, and an independent sim-trained network (LeMoN) has already been run on it, so there is precedent. About 90-120 usable lenses. Use the HLA/MAST drizzled products; record the exact product IDs, DOIs and checksums in `docs/data_cards.md`.
2. **Secondary: Euclid Q1 grade-A lenses (250).** Larger and more modern, but 0.1"/pix and a broader PSF: the frozen model sees a resolution shift of about 2x. Treat it as an extra shifted rung with no labels, not as a "real-data validation". Non-commercial licence is fine for research but must be recorded.
3. Skip HSC and Legacy Survey for U11: 3-5x coarser pixels and ground-based seeing put them far outside anything the models were trained on; any result would mostly measure resolution, not realism.
4. Report only label-free quantities: confidence histograms, predicted-class fractions, abstention rate at the pre-registered threshold, and an OOD score (e.g. distance to the training feature distribution), compared with the same quantities on R0 and on the most realistic simulated rung. Pre-register this as exploratory.

### (c) Caveats
- Lens light: real cutouts contain a bright lens galaxy; if the training images have no or simple lens light, either subtract it (a Sersic fit, as in Gawade et al.) or state that the comparison includes this shift. The subtraction is itself a modelling choice and must be scripted.
- PSF and noise: HST PSF varies by position and filter; resampling to the model grid must use `lenser.sim.resample` and be logged.
- Cutout size / Einstein radius: rescale or crop so that ring sizes fall within the training range, otherwise U8's ring-size shortcut will dominate the answer.
- Selection: SLACS is spectroscopically selected (bright, compact rings), not representative of all lenses.
- Nothing about dark matter can be inferred; the paper may not say "real-data validated".

---

## 3. N5: noise floor of class-wise and top-label ECE

### (a) State of the art
- Guo et al. arXiv:1706.04599: popularised binned top-label ECE.
- Kull et al. arXiv:1910.12656: class-wise ECE (average over classes of the binned ECE of each class's probability).
- Nixon et al. arXiv:1904.01685: shows ECE values depend strongly on binning scheme, top-label vs class-wise, and adaptive (equal-mass) bins.
- Kumar, Liang, Ma, "Verified uncertainty calibration", arXiv:1909.10155: the plug-in binned estimator is biased; they give a debiased estimator for squared ECE that subtracts the per-bin variance of the label mean, needing fewer samples; also show binning can underestimate the true calibration error of a continuous model.
- Roelofs et al., arXiv:2012.08668: framework to compute estimator bias at a given sample size by simulating outputs with known calibration; equal-mass bins have lower bias than equal-width; recommend the debiased estimator or ECE_sweep.
- Vaicenavicius et al., arXiv:1902.06977: consistency resampling, i.e. draw labels from the model's own probabilities to get the null distribution of a calibration statistic under perfect calibration, giving p-values.
- Widmann et al., arXiv:1910.11385: kernel calibration error for multi-class with unbiased estimators and calibration tests.
- Posocco & Bonnefoy, arXiv:2109.03480: empirical comparison of ECE estimators.
- Gruber & Buettner, arXiv:2203.07835: common calibration-error estimators are biased and inconsistent; proper-score-based bounds.
- Blasiok & Nakkiran, SmoothECE, arXiv:2309.12236: kernel-smoothed ECE, consistent, with a Python package (`relplot`).

### (b) Concrete Monte Carlo procedure for our 3-class case
Goal: for each test set size n and each model, the value of top-label ECE (15 equal-mass bins) and class-wise ECE (15 equal-width bins per class, as in `lenser.uncertainty.classwise_ece`) that a perfectly calibrated model would show by chance.

1. Take the frozen model's actual probability vectors p_i (i = 1..n) on the set being evaluated (consistency resampling keeps the real confidence distribution, which drives the bias). For pre-tag power work, use the in-distribution validation outputs, or a Dirichlet fitted to them.
2. For b = 1..B (B = 2000): draw y_i^(b) ~ Categorical(p_i) independently. By construction the model is perfectly calibrated for these labels.
3. Compute ECE_top^(b) and ECE_cw^(b) with exactly the production functions and binning.
4. Noise floor = mean over b; null threshold = 95th percentile (one-sided). A miscalibration is claimed only if the observed ECE exceeds the 95th percentile of the null (equivalently, Monte Carlo p-value = (1 + #{null >= observed}) / (B + 1) < 0.05, with the pre-registered multiplicity correction across rungs).
5. Report observed minus floor ("excess ECE") alongside the raw value, plus a bootstrap interval of the observed value (resample images) so the two sources of noise are kept apart.
6. Repeat for n in the planned sample sizes to produce a floor-vs-n table in `results/p4/power_*.json`; floor shrinks roughly like 1/sqrt(n per bin).
7. As a robustness metric (not the primary one), also report the Kumar et al. debiased squared ECE and SmoothECE; if they disagree in sign of the excess with binned ECE, label the result UNCLEAR.

### (c) Caveats
- Class-wise equal-width bins: classes with low probability mass have many near-empty high bins, which inflate the floor; the floor is therefore larger for class-wise than for top-label ECE at the same n, so the two must never share one threshold.
- Consistency resampling assumes the probability vectors are fixed; it does not include training randomness (use seeds/ensembles for that).
- Binned ECE can also underestimate true miscalibration (Kumar et al.), so "below floor" means "not detected", never "calibrated".
- The null depends on the model's confidence distribution, so compute it per model and per rung, not once.
