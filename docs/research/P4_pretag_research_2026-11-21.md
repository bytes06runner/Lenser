# Pre-tag research check (P4), 2026-11-21

> Research note written by a read-only analyst on 2026-11-21. Nothing here is a project result (rule 1) and nothing
> here may be cited until it has passed the scripted literature search (`scripts/lit_search.py` with a new dated
> config) and `make verify-bib-online` (rule 5). Double quotes mark verbatim fragments under 15 words from the
> source named next to them. Scratch files used for this note are outside the repository and are not evidence.

## Bottom line

1. **No overlap with the novelty claim was found in the new window (2026-11-10 to 2026-11-21).** The new arXiv
   papers on strong lensing in that window are about lens finding, lens modelling and catalogues (mostly Euclid
   DR1), not about calibration, abstention or information limits of substructure classifiers.
2. **One unpublished public project comes close and should be watched.** The GitHub repository
   `rishabhramteke/lensing_substructure_stress_test` (created 2026-09-12, last push 2026-10-27) is the code release
   of a manuscript its README says was submitted to A&A ("Assumptions under stress: a common-suite test of published
   dark-matter substructure detectors for strong lensing"). It switches confounders on one at a time and reports
   detector completeness against an oracle perturbation S/N. It is about detection and false positives of single
   subhaloes, not about calibration or abstention of three-class classifiers, and it has no marginalised or
   prior-aware yardstick. It was not found on arXiv today. If it appears, the paper must cite it, and the phrase
   "controlled, one-factor-at-a-time stress test" can no longer carry the novelty on its own; the calibration,
   abstention and information-limit parts still do.
3. **The yardstick is defined the way recent Fisher forecasts define it.** The flat-prior linear S/N² of the
   pre-registration is, term for term, the Fisher/Asimov likelihood-ratio statistic q_F of Vassilakis et al. 2026
   (their equation 10). C2's threshold (refit S/N < 3) sits at the lenient end of the thresholds used in the
   literature (3σ to about 10σ), which makes C2 harder, not easier, to support. No change is needed; the mapping
   should be written down.
4. **The confirmatory family has no test of "knowing when wrong" in the failure-detection sense, and no test
   linking confidence to the information limit.** Both are the most novel parts of the study (the novelty check
   lists abstention as "not found in lensing"; the primer calls the confidence-information link "the core of the
   paper"). Under §5, secondary results cannot support abstract claims alone. One added hypothesis (P-6, below)
   would cover both at modest cost. This is the only change ranked as worth making before the tag.
5. **DeepLense upstream is unchanged:** `main` is still at `0f17e80b4e8e5a720aeeea563573881ccd70adb0`
   (2026-11-06). Open pull requests since then are bug fixes; none touch calibration, uncertainty or information
   limits.

Ranked recommendations (details in section B):

| Rank | What | Before the tag? |
|---|---|---|
| 1 | Add P-6: on F3-large, the prior-aware S/N predicts the ensemble's errors on true cdm and vortex images better than the ensemble's own confidence (AUC difference, lens-cluster bootstrap; 3 tests, family 16 -> 19) | Yes, if adopted (cannot be added later as confirmatory) |
| 2 | Write the yardstick-to-literature mapping into §4 and pre-state C2's share at the other literature thresholds as secondary; describe the S/N as a median (Asimov), signal-known-exactly quantity | Preferably (text only); otherwise the extra thresholds look like threshold shopping |
| 3 | Pre-state failure-detection AUROC (and smooth ECE) as secondary metrics; cite top-label calibration for the gap | Preferably (text only) |
| 4 | Pre-state the "does information explain the degradation" pooled analysis as secondary | Preferably (text only); otherwise post hoc, clearly labelled |
| 5 | Generalisation beyond the simulator: keep U11 exploratory; any external simulated set (DeepLense Model II/III mirrors) as a labelled exploratory analysis; state the vortex-class realism limit | No; post hoc / exploratory is fine |

## A. New literature check

### A.1 How the search was done (and its limits)

- **arXiv API:** `export.arxiv.org/api/query` returned HTTP 429 (rate limit) and 503 for every attempt over about
  25 minutes, including with long back-off. No API result is used here.
- **arXiv web search** (`arxiv.org/search`, sorted by announcement date), queries on abstracts:
  `subhalo lensing`, `substructure strong lensing`, `strong lensing neural network`,
  `dark matter substructure lensing learning`, `subhalo detection lens`, `gravitational imaging sensitivity`,
  `lensing domain adaptation`, `strong lensing uncertainty calibration`, `lensing misspecification`,
  `axion lensing substructure`, `DeepLense`. Results were read through a page-to-text tool, so long listings
  were partly truncated; each listing reached back to at least 2026-10-01.
- **DataCite metadata of arXiv DOIs** (`api.datacite.org`, client `arxiv.content`, records registered from
  2026-11-08), full-text queries on abstracts: substructure/subhalo with lens*; "strong lensing"; "strong lens";
  "strong gravitational"; lensing with neural/machine/deep learning; calibration with galaxy/astronomical/
  cosmological and neural/classifier; distribution/domain/covariate shift, sim-to-real or misspecification with
  astrophysical terms; axion/fuzzy/wave/ultralight dark matter with lens*; Fisher with lens*; selective
  classification / abstention / reject option / risk-coverage. Records registered up to 2026-11-20 were seen.
- **Web search:** four queries (recent ML substructure calibration and shift; the title of the unpublished
  manuscript above; ML4PS 2026 accepted papers; subhalo detectability 2026). The ML4PS 2026 page (workshop on
  2026-12-11) has no accepted-paper list yet.
- **Not done:** NASA ADS (no token), full-text reading of new papers beyond abstracts. Search terms are keyword
  based; papers using other words may be missed. None of these queries is in a committed config yet.

### A.2 Papers posted 2026-11-10 to 2026-11-21 (all resolved through their arXiv DOI on DataCite)

| arXiv ID | Title (short) | First author | Date (v1) | Relation to this study |
|---|---|---|---|---|
| 2611.17420 | Euclid DR1: enhancing deep-learning models, image processing and training data selection for strong-lens detection | Euclid Collaboration | 2026-11-12 | Lens FINDING ablation on simulated and real Euclid data (training-set composition, ensembling); a sim-to-real data point for lensing CNNs, no substructure, no calibration. No overlap. |
| 2611.15883, 2611.15886, 2611.15888, 2611.15877 | Euclid DR1 ECLIPSE A-D (catalogue, discovery pipeline, lens modelling, photometric redshifts) | Euclid Collaboration | 2026-11-11 to 13 | New real lens sample; relevant only as a future source for the exploratory U11 look (terms to be checked). No overlap. |
| 2611.17894 | Euclid DR1 AstroVink-TREX lens segmentation | Euclid Collaboration | 2026-11-13 | Already in `paper/refs.bib`. No overlap. |
| 2611.20166 | Euclid DR1 double-source-plane lens candidates | Euclid Collaboration | 2026-11-17 | ML lens finding plus visual inspection; not related to substructure. No overlap. |
| 2611.14678 | CosmoSim: lens-parameter estimation of NGC 6505 with machine learning | Normann, B. D. | 2026-11-10 | A CNN trained only on simulations applied to 21 real Euclid/AGEL images: sim-to-real for lens parameters, not substructure. No overlap. |
| 2611.18487 | Deep-learning reconstruction of galaxy-cluster mass maps and substructures | Srivastava, A. | 2026-11-13 | Cluster-scale substructure from optical images with simulation-trained networks; different scale and task. No overlap. |
| 2611.14800 | SIDM signatures from stars extremely magnified by galaxy clusters | Li, S. K. | 2026-11-10 | Dark-matter physics from caustic-crossing stars; not ML, not galaxy-scale imaging. No overlap. |
| 2611.10228 | FAIR Universe weak-lensing ML uncertainty challenge | Dai, B. | 2026-11-06 (just before the window) | Already in `paper/refs.bib`; uncertainty under shift in weak-lensing ML. No overlap. |

Also seen and judged off-topic: 2611.23580 (fuzzy dark matter and lensed gravitational waves), 2611.25359
(a candidate subhalo near the Sun), 2611.20141, 2611.14229, 2611.08630, 2611.09856 (lens statistics and
cluster lens models), and about 45 general-ML abstention papers (mostly language-model abstention; none on
astronomy). **Verdict for the window: no paper overlaps the novelty claim.**

### A.3 Older papers the repository's searches did not contain (checked against all `results/p1/lit_search*.json`)

| arXiv ID | Title (short) | First author | Year | Why it matters here |
|---|---|---|---|---|
| 2404.14487 | A strong gravitational lens is worth a thousand dark matter halos: sequential methods | Wagner-Carena, S. | 2024 | States the exact question behind the information limit for SBI: whether constraints are "limited by the methodology or the information content of the data". Should be cited next to `adam2026`. |
| 2202.10191 | Testing strong lensing subhalo detection with a cosmological simulation | He, Q. | 2022 | Tests standard subhalo-detection techniques on a lens taken from a hydrodynamical simulation (false positives from lens complexity); supports F3's motivation. |
| 2306.11781 | Strong gravitational lensing as a probe of dark matter (review) | Vegetti, S. | 2023 | The standard review for sensitivity, systematics and detection thresholds; a referee will expect it. |
| 2610.19598 | Cosmology with strong gravitational lenses (review) | Treu, T. | 2026 | Recent review including subhalo science; optional citation. |
| 2304.09895 | Einstein rings modulated by wavelike dark matter | Amruth, A. | 2023 | Wave dark matter changes lensed images through granule-like fluctuations; relevant to how realistic the benchmark's vortex class is (limitation, section B.4). |
| 2206.11269 | Quantum fluctuations masquerade as halos: bounds on ultra-light dark matter | Laroche, A. | 2022 | Same point as Amruth et al., from flux ratios. |
| 2604.05237 | Measurement of the minimum cold dark matter halo mass with strong lensing | Nierenberg, A. M. | 2026 | Population-level CDM constraint from 28 lenses (flux ratios); background for C2's physical framing. |
| 2607.17540 | Program synthesis for simulation-based inference | Mishra-Sharma, S. | 2026 | Has a lensing-substructure benchmark; abstract ties accuracy to the information content of the data. Peripheral. |
| 1007.1727 | Asymptotic formulae for likelihood-based tests of new physics | Cowan, G. | 2010 | Defines the Asimov data set, which gives the "median experimental sensitivity"; this is what a noise-free S/N is. |
| 2107.08353 | Top-label calibration and multiclass-to-binary reductions | Gupta, C. | 2021 | Defines calibration "conditioned on the top-label", the notion behind the class-conditional gap of D-053. |
| 1711.08513 | Calibration for the (computationally-identifiable) masses | Hébert-Johnson, Ú. | 2017 | Multicalibration (calibration within subgroups); background for any subgroup analysis by S/N. |
| DOI 10.1073/pnas.90.21.9758 | Model observers for assessment of image quality | Barrett, H. H. | 1993 | Medical-imaging origin of ideal-observer detectability indices; the natural reference for the Φ(d/2) ceiling. DOI resolved (Crossref); its wording on "signal known exactly" was not re-read today. |

## B. Last gains before the freeze

### B.1 Is the information-limit yardstick defined the way physicists would accept?

**How the gravitational-imaging literature defines detectability (verified today in the full texts):**

- **Bayesian evidence, conservative threshold.** Despali et al. 2022 (arXiv:2111.08718, `despali2021`) define the
  lowest detectable mass at each position as the mass whose addition gives Δlog E ≥ 50 between smooth and
  perturbed models, chosen because it "roughly corresponds to a 10-σ detection threshold" and limits false
  positives (citing Ritondale et al.). Their Appendix C repeats the maps at 12.5 and 35. They marginalise over the
  main lens and source, and warn that fixing the lens gives "overly optimistic predictions for the sensitivity".
- **Fisher / Asimov likelihood ratio.** Vassilakis et al. 2026 (arXiv:2610.02315, `vassilakis2026`) use
  q = 2(log L_sub − log L_smooth) on noise-free (Asimov) data, linearise the smooth model in ten nuisance
  parameters with no priors, and obtain q_F = Δmᵀ C⁻¹ Δm − δη̂ᵀ F δη̂ (their equation 10). That is exactly the
  pre-registration's flat-prior linear S/N² = sᵀs − sᵀJ(JᵀJ)⁻¹Jᵀs. They say letting nuisances adjust is
  "necessary to avoid overstating the subhalo detection significance", and adopt "qF ≥ 10, a log-likelihood
  gain of 5" (following an HWO science-case chapter by He et al. 2026, an ASP monograph without an arXiv ID:
  UNVERIFIED). Their source template's internal structure is held fixed, as in the project's MINIMAL real-galaxy
  nuisance set, and they check the Fisher forecast with non-linear fits, as the project's refit does.
- **ML sensitivity.** O'Riordan et al. 2023 (arXiv:2211.15679, `oriordan2022`) report sensitivity "with a 3σ
  detection threshold" and also at other thresholds.

**What this means for the project.**

1. The oracle, flat-prior and refit measures are standard objects: oracle = q with everything known; flat-prior
   linear = q_F; refit = the non-linear check. The prior-aware form sᵀ(I + JΣJᵀ)⁻¹s is the Gaussian-prior
   version of the same quantity (the Fisher matrix plus the prior precision). A physicist will accept the
   definition if the paper states it in these terms and cites Vassilakis et al. 2026 and Cowan et al. 2011.
2. **Thresholds.** With Δχ² ≈ S/N² and Δlog L ≈ S/N²/2 (ignoring the Occam factor, which only makes evidence
   thresholds stricter): 3σ ↔ S/N 3; q_F ≥ 10 ↔ S/N ≈ 3.16; Δlog E ≥ 50 ↔ S/N ≈ 10. C2 (refit S/N below 3 for
   more than half of the images) therefore uses the most lenient published threshold, which makes the claim
   "below detectability" conservative. **Do not change C2.** Report, as pre-stated secondary numbers, the shares
   below S/N √10 and below S/N 10, so a reader using the Despali convention sees the stronger statement without
   suspecting a chosen threshold.
3. **Two properties to state in §4 (wording, not design):**
   (a) the S/N is computed from noise-free images, so it is the median (Asimov) significance; a single noisy
   image fluctuates around it;
   (b) it uses the image's own substructure realisation, position and mass as a known template ("signal known
   exactly" in ideal-observer language). It ignores the look-elsewhere effect of scanning positions and masses
   and the Occam penalty, so it is an upper bound on what a detection pipeline would claim, and the Φ(d/2)
   ceiling is an upper bound on accuracy. This is the main reason the evidence literature uses a higher
   threshold, and it again works in C2's favour.
4. One gap a physicist may raise: the per-image S/N is for the whole substructure population of the image against
   "no substructure". It says nothing about telling cdm from vortex images, which is a likely error mode. State
   this as a limitation; no change.

### B.2 Does the confirmatory family miss the single most important test?

The title question is "do classifiers know when they are wrong?". In ML this has two standard meanings:
calibration, and failure detection (does a low confidence pick out the wrong answers; Hendrycks & Gimpel 2016,
`hendrycks2016`; Jaeger et al. 2022, `jaeger2022`). The family tests calibration gaps (P-1, P-2, P-4, P-5),
detectability (C2) and whether S/N predicts correctness (P-3). It has **no failure-detection test** and **no test
that relates the model's confidence to the information limit**. Yet the novelty check lists abstention as the
element "not found in lensing", and the confidence-information link is described as the centre of the paper. As
pre-registered, both can only be secondary and cannot carry the abstract.

**Why a simple "gap within low-S/N images" test is not the answer.** The per-image S/N belongs to the TRUE
substructure; conditioning on it is conditioning on the label. A perfectly calibrated model can show a non-zero
gap inside such subgroups, which is the same flaw D-053 removed from the gap definition. Any confidence-versus-S/N
test therefore has to be comparative, like P-3.

**Proposed P-6 (3 tests; one per architecture, 5-seed ensemble as the unit):** on F3-large, over true-cdm and
true-vortex images, the prior-aware S/N predicts the ensemble's correctness better than the ensemble's own
confidence (maximum predicted probability) does: AUC(S/N → correct) − AUC(confidence → correct) > 0, one-sided,
bootstrap that resamples whole lenses stratified by class (the P-3 machinery). *Against:* the difference is not
positive, meaning the model's confidence already carries at least the information the physics yardstick has.
Either outcome is a clear, reportable answer to the title: if supported, the physics yardstick picks out the
model's errors better than the model's own confidence does. That is a new kind of evidence that the model does
not know when it is wrong.

- *Why F3-large and prior-aware:* §4 calls the prior-aware S/N the yardstick for F3, information is computed on
  every F3 image (no subset), and F3-large is where P-1 predicts confident errors. Pre-state that images flagged
  by `prior_nonlinearity_max` are included, with a secondary analysis excluding them.
- *Cost:* one test kind (the existing `auc_difference` with a model-derived predictor), its unit tests, a family
  entry, a §5 paragraph, a dated note in the predictions file, and a re-run of the family checks and audit items.
  Roughly half a day. Holm over 19 instead of 16 tests (smallest level 0.05/19 ≈ 0.0026, still resolved by 10,000
  resamples). No new data, no GPU.
- *Risk:* a late addition is a new forking choice; keep it to exactly this one test and write down why it was
  added (this note). If Srijeet prefers not to change the family, the fallback is to pre-state the same
  statistic as secondary and to keep "confidence follows information" out of the abstract's confirmatory
  sentences.

### B.3 Metric choices that may be criticised

- **Class-conditional confidence gap G_c.** Sound after D-053: it is the signed calibration error of the top
  label conditional on the predicted class, which is top-label calibration in the sense of Gupta & Ramdas 2021
  (arXiv:2107.08353). Cite it; that pre-empts the "ad hoc metric" objection.
- **Top-label ECE (15 equal-mass bins) plus a noise floor.** Defensible: binning bias is known (`nixon2019`,
  `kumar2019`, `roelofs2020`), and the plan already makes proper scores primary and reports a resampling floor.
  Cheap extra: smooth ECE (`basiok2023`, already in the bib) as a secondary robustness check.
- **AUGRC as the primary abstention metric.** Traub et al. 2024 (`traub2024`) interpret it as the "average risk
  of undetected failures", so it rises when accuracy falls even if the ranking of errors is perfect. A reviewer
  can say "AUGRC got worse because accuracy got worse". Add the failure-detection AUROC of the maximum
  probability as a pre-stated secondary metric (it measures ranking only), and report both. Jaeger et al. 2022
  found the plain softmax confidence to be a strong baseline, which supports keeping max-probability as the
  confidence score.
- **P-1 and P-5 are likely to be supported** (an accuracy drop under strong lens diversity, and a gap that stays
  positive after one global temperature). Referees may call them easy. P-2, P-3, P-4 and the proposed P-6 are
  the informative tests; the paper should say so and not present the count of supported hypotheses as the
  result.
- **P-3 on fixed-lens rungs (R0, F2).** The flat-prior refit throws away the lens knowledge that the benchmark
  gives the model, so on those rungs the refit S/N may predict correctness worse than the oracle for a reason
  that is about the yardstick, not the model. Do not change it (it was predicted before P4), but keep the
  prior-aware repetition in the secondary list and report both.

### B.4 Can the results generalise beyond this simulator?

- **Express results on the physical axis.** The most simulator-independent statement the study can make is
  "accuracy and confidence as a function of the information limit, whatever removed the information". Pre-state
  as secondary: pooled over rungs, a logistic model of correctness (and of confidence) on log S/N with and
  without rung terms; a likelihood-ratio test of the rung terms says whether information explains the
  degradation or whether rung-specific failure (shortcut) remains. Text only before the tag; computed after.
- **External data.** U11 (real HST/Euclid lenses, label-free) is already exploratory and should stay so. The
  DeepLense Model II/III Kaggle mirrors (`docs/research/P4_research_public_datasets.md`) could give a labelled
  external check from another configuration of the same simulator lineage, but licence and provenance are
  unresolved; treat as post-hoc exploratory, no pre-tag change.
- **Limit to state.** F5 makes the cdm class physical (pyHalo); the vortex class has no physical counterpart
  on the ladder. Wave-dark-matter lensing is thought to act through granule-like density fluctuations
  (arXiv:2304.09895, arXiv:2206.11269; vortices and waves together are discussed in arXiv:2004.01188). Results on
  the vortex class are about the benchmark's vortex recipe; say so. No change.

### B.5 Changes considered and NOT recommended before the tag

Moving C2's threshold to √10 or 10 (report them instead); switching P-3 to the prior-aware S/N; making the Φ(d/2)
ceiling or a "physics-bound violation" test confirmatory (it relies on linear-Gaussian approximations and
calibration conditions that are hard to guarantee); adding rungs, severities or models; computing information on
more F6/R4b images.

## C. What exists on GitHub (read only)

### C.1 ML4SCI/DeepLense

- Default branch `main`; HEAD `0f17e80b4e` ("Merge pull request #247 from susmit108/susmit-ssl",
  2026-11-06T03:55Z). **No commits since `0f17e80`.** Branches: `main`, `docs/readme-refresh`,
  `yurii_gsoc_2022`.
- Open pull requests updated since 2026-11-06 (none merged): #253 validation scheduling in
  `DeepLense_Classification_Transformers_Archil_Srivastava`; #254 version-agnostic pyHalo import in
  `DeepLense_Physics_Informed_Super_Resolution_Anirudh_Shankar/Simulations` (issue #100, a pyHalo API mismatch:
  relevant to the project's own upstream notes on pyHalo versions); #256 Sérsic-gradient and min-max fixes in the
  same project (issue #255); #258 missing `conv1x1` in `Equivariant_Neural_Networks_for_DeepLense_Apoorva_Singh`
  (issue #257); #260 autograd fix in the physics-informed morphology project (issue #259); #251, #252 SSL and
  transformer scheduler fixes. **None concerns calibration, uncertainty, abstention or information limits.**
- Other ML4SCI repositories pushed recently include `DeepLense-AI-Scientist` (agent framework, 2026-11-13);
  not related.

### C.2 Other public repositories

| Repository | Created / last push | What it does | Relation |
|---|---|---|---|
| `rishabhramteke/lensing_substructure_stress_test` | 2026-09-12 / 2026-10-27 | Common-suite stress test of substructure DETECTORS (parametric scan, potential corrections, a U-Net, an NPE stand-in) with confounders switched on one at a time (line of sight, decoys, wider PSF, lens light, real sources, concentration); completeness against an oracle perturbation S/N; planned coverage tests under realism shift. README: manuscript submitted to A&A; no arXiv record found (DataCite title and author search). Its metrics file maps Δχ² > 20 and > 100 to the evidence thresholds 10 and 50. | Closest work found. Detection, not classifier calibration or abstention; oracle S/N only. Watch for its preprint; cite if posted. |
| `Abhirup70/lensbench` | 2026-07-07 / 2026-07-16 | Compact models on DeepLense Model I with ECE before and after temperature scaling, MC dropout and ensembles; plans an ML4PS 2026 paper. | In-distribution calibration only (already "partly done" in the novelty check). No shift ladder. |
| `RamjeU/darklens` | 2026-11-10 / 2026-11-14 | From-scratch NPE for subhalo fraction and WDM half-mode mass, with coverage, SBC and TARP checks. | Posterior calibration in-distribution; not classification, no shift ladder. |
| `aditrivaishnavi/stronglens-realism-gap` | 2026-02-22 / 2026-10-21 | Realism gap of injected lenses for CNN lens finders in DESI DR10 (linear-probe diagnostics). | Sim-to-real for lens finding; no substructure. |
| `nasa-jpl/hwo-slaps` | 2025-09-11 / 2026-11-18 | The HWO strong-lensing subhalo pipeline behind Vassilakis et al. 2026 (Fisher sensitivity maps). | Reference implementation of q_F; useful for a cross-check, Apache-2.0. |
| `alplix/skia` | 2026-11-05 / 2026-11-11 | Euclid lens subhalo search; README stresses that its Δχ² is not a calibrated significance. | Supports stating thresholds carefully; no overlap. |
| `DeepShah111/deeplense-gsoc-2026-evaluation`, GSoC preparation repositories (`FasterThanAi/ml4sci-deeplense-gsoc2027`, `Dhruv-Sharma29/deeplense-gsoc-prep`) | 2026 | Test-task solutions; one applies temperature scaling in-distribution. | No overlap. |

GitHub repository search was keyword based (names, descriptions, READMEs); private work and repositories with
other wording are not covered.

## References (ID, title, first author, verified)

"Verified" = resolved today through the arXiv DOI on DataCite or the DOI on Crossref, and, where a fragment is
quoted, read in the source. Keys in backticks are already in `paper/refs.bib`.

| ID | Title | First author | Verified |
|---|---|---|---|
| arXiv:2111.08718 (`despali2021`) | Detecting low-mass haloes with strong gravitational lensing I | Despali, G. | yes (full text read) |
| arXiv:2610.02315 (`vassilakis2026`) | Point spread function requirements for dark matter subhalo detection with HWO | Vassilakis, G. N. | yes (full text read) |
| arXiv:2211.15679 (`oriordan2022`) | Sensitivity of strong lensing observations to dark matter substructure: Euclid | O'Riordan, C. M. | yes (full text searched) |
| arXiv:1007.1727 | Asymptotic formulae for likelihood-based tests of new physics | Cowan, G. | yes (abstract) |
| arXiv:2404.14487 | A strong gravitational lens is worth a thousand dark matter halos | Wagner-Carena, S. | yes (abstract) |
| arXiv:2202.10191 | Testing strong lensing subhalo detection with a cosmological simulation | He, Q. | yes (abstract) |
| arXiv:2306.11781 | Strong gravitational lensing as a probe of dark matter | Vegetti, S. | yes (abstract) |
| arXiv:2610.19598 | Cosmology with strong gravitational lenses | Treu, T. | yes (abstract) |
| arXiv:2304.09895 | Einstein rings modulated by wavelike dark matter | Amruth, A. | yes (abstract) |
| arXiv:2206.11269 | Quantum fluctuations masquerade as halos | Laroche, A. | yes (metadata) |
| arXiv:2004.01188 | Vortices and waves in light dark matter | Hui, L. | yes (metadata) |
| arXiv:2604.05237 | Measurement of the minimum cold dark matter halo mass with strong lensing | Nierenberg, A. M. | yes (abstract) |
| arXiv:2607.17540 | Program synthesis for simulation-based inference | Mishra-Sharma, S. | yes (abstract) |
| arXiv:2107.08353 | Top-label calibration and multiclass-to-binary reductions | Gupta, C. | yes (abstract) |
| arXiv:1711.08513 | Calibration for the (computationally-identifiable) masses | Hébert-Johnson, Ú. | yes (metadata) |
| arXiv:2407.01032 (`traub2024`) | Overcoming common flaws in the evaluation of selective classification systems | Traub, J. | yes (abstract) |
| arXiv:2211.15259 (`jaeger2022`) | A call to reflect on evaluation practices for failure detection | Jaeger, P. F. | yes (abstract) |
| DOI 10.1073/pnas.90.21.9758 | Model observers for assessment of image quality | Barrett, H. H. | yes (DOI and title); content not re-read |
| arXiv:2611.17420 | Euclid DR1: enhancing deep-learning models for strong-lens detection | Euclid Collaboration | yes (abstract) |
| arXiv:2611.15883, 2611.15886, 2611.15888, 2611.15877 | Euclid DR1 ECLIPSE A-D | Euclid Collaboration | yes (metadata) |
| arXiv:2611.20166 | Euclid DR1 double-source-plane lens candidates | Euclid Collaboration | yes (abstract) |
| arXiv:2611.14678 | CosmoSim: lens-parameter estimation of NGC 6505 | Normann, B. D. | yes (abstract) |
| arXiv:2611.18487 | Deep-learning reconstruction of galaxy-cluster mass maps and substructures | Srivastava, A. | yes (abstract) |
| arXiv:2611.14800 | SIDM signatures from stars extremely magnified by galaxy clusters | Li, S. K. | yes (metadata) |
| arXiv:2611.17894 (`collaboration2026`) | Euclid DR1 AstroVink-TREX | Euclid Collaboration | yes (metadata) |
| arXiv:2611.10228 (`dai2026`) | FAIR Universe weak-lensing ML uncertainty challenge | Dai, B. | yes (in repo search) |
| none | Assumptions under stress: a common-suite test of published dark-matter substructure detectors (README of a GitHub repository) | Ramteke, R. | NO: UNVERIFIED, not on arXiv; not citable |
| none | Habitable Worlds Observatory: strong lensing constraints on the halo mass function (ASP monograph chapter, cited by Vassilakis et al.) | He, Q. | NO: UNVERIFIED |
