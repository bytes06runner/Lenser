> Research note (agent-assisted, 2026-11-21 21:15 IST). Read-only research. Nothing here is evidence (rule 1): every check was
> made with scratch scripts in `/tmp/realdata/` that are NOT in the repo, and must be redone by a committed script before
> any number enters a doc or the paper. arXiv IDs and DOIs were resolved today (arXiv API, Crossref), but none has passed
> `scripts/lit_search.py` / `make verify-bib-online`, so none is citable yet (rule 5). Data downloaded: catalogue CSVs (<1 MB),
> one Euclid lens cutout (2.9 MB, extracted from the Zenodo zip by HTTP range request), one IRSA cutout (86 kB), a few HST
> HAPcut cutouts (each 0.4-4.8 MB), one Legacy Survey cutout, two 446 kB `.npy` files, and zip central directories. No
> large file, no account, no contact with anyone. Builds on `P4_research_real_data.md` and `P4_research_U8_U11_N5.md`.

# P5: options for working on REAL lens images (2026-11-21)

Short answers:
1. **There are no real images with ground-truth substructure labels, and there cannot be.** The closest thing is a few
   dozen HST lenses with published, model-dependent detections or non-detections.
2. **Two real image sets are usable today without logging in:** HST lenses via MAST HAPcut, and Euclid Q1 grade-A
   lenses via the Zenodo record (which also has PSFs, noise maps and lens-light models) or IRSA cutouts. I tested both
   URL patterns today and both work.
3. **The honest use is label-free.** Measure whether the frozen models *signal* that real images are unfamiliar: OOD
   scores, abstention, ensemble and architecture disagreement, and prediction flips under symmetries. A flip under a
   symmetry gives a **lower bound on the error rate without any labels**.
4. **Common Test I is linked and live** from the ML4SCI 2026 (and 2025, 2024) test documents. Our Kaggle copy
   `lumijek/deeplense` matches it: all 37,500 file names and sizes are equal, and 40 of 40 randomly chosen files have an
   identical SHA-256 (new today; the earlier check compared CRC32 only).
5. **Recommended work package:** about 90 HST ACS F814W lenses (SLACS + BELLS) as the primary set and up to 185 Euclid
   Q1 grade-A lenses as the secondary set. Run it as an exploratory U11 report under a dated amendment, written before
   any frozen model sees a real image (§5).

---

## 1. Ground-truth labels on real data: none exist

**Why there cannot be labels.**
- In CDM every lens has substructure. The question is only whether it can be *detected*. Nightingale et al. open with
  CDM "predicts that every galaxy contains thousands of DM subhalos" (arXiv:2209.10566). So a real "no_sub" label
  does not exist. What exists is "nothing detected above a mass threshold, given this lens model".
- Detections depend on the lens model. Nightingale et al. (54 HST lenses) find that detectability "depends upon the
  assumed parametric form" of the lens mass. They report 5 candidates and 45 lenses without substructure; a
  stellar-plus-dark mass model removes four false positives that the single power-law model gives.
- Every famous detection has been contested or re-interpreted:
  - SDSS J0946+1006: the dark subhalo of Vegetti et al. 2010 (arXiv:0910.0760) is re-modelled as a luminous
    satellite by He et al. 2025 (arXiv:2506.07978). Its density is an outlier for CDM (Despali et al.,
    arXiv:2407.12910; Tajalli et al. SHARP IX, arXiv:2505.07944).
  - JVAS B1938+666: the "subhalo" (Vegetti et al. 2012, arXiv:1201.3643, DOI 10.1038/nature10669) is reanalysed as a
    line-of-sight halo (Şengül et al., arXiv:2112.00749). The SHARP IX abstract also places object A in the foreground.
- The vortex (axion) class has no observational counterpart at all. It is a simulation class.
- No ML paper found claims labelled real data. Alexander et al. (arXiv:2112.12121) say ML substructure approaches
  "have exclusively relied on simulations". Zhang et al. (arXiv:2308.09739, DOI 10.1093/mnras/stad3521) note that
  "application of machine learning techniques to real observations is still limited".
- Review for context: Vegetti et al., "Strong gravitational lensing as a probe of dark matter" (arXiv:2306.11781).

**Real lenses with published substructure analyses (weak tags at most):**

| Lens / sample | Result (paper) | Instrument / band | Images public? |
|---|---|---|---|
| SDSS J0946+1006 (SLACS) | ~3.5e9 Msun dark subhalo (Vegetti+2010, arXiv:0910.0760); confirmed as a candidate by Nightingale+ (2209.10566); luminous-satellite alternative (He+2025, 2506.07978) | HST ACS F814W (GO 10886); also WFC3 IR F160W, UVIS F336W/F438W | **Yes**: HAPcut returned ACS F814W, WFC3 F160W, F336W, F438W today (double ring clearly visible) |
| 11 SLACS lenses | no detection except a luminous satellite in J0956+5110 (Vegetti+2014, arXiv:1405.3666) | HST ACS F814W | Yes (MAST) |
| 17 BELLS GALLERY | no detection at 10 sigma (Ritondale+2019, arXiv:1811.03627) | HST WFC3/UVIS F606W (GO 14189; MAST lists 21 targets) | Yes: HAPcut F606W, 4/4 tested |
| 54 SLACS + BELLS GALLERY | 5 candidates, 45 without (Nightingale+, arXiv:2209.10566); per-lens fit results in github.com/Jammy2211/autolens_subhalo (MIT licence; results only, no images) | HST | Yes (MAST) |
| 13 SLACS (F814W, 0.04"/px, 100x100 cutouts, about 2200 s) | used together for an ML subhalo-slope fit (Zhang+, 2308.09739); no per-lens labels | HST ACS F814W | Yes |
| JVAS B1938+666 | 1.9e8 Msun (Vegetti+2012); line-of-sight halo (Şengül+, 2112.00749); about 1e6 Msun object from global VLBI (Powell+2025, Nature Astronomy, DOI 10.1038/s41550-025-02651-2) | Keck AO K band; radio VLBI | Keck archive and radio only; **outside our domain** |
| SDP.81 | 10^8.96 Msun at 6.9 sigma (Hezaveh+2016, arXiv:1601.01388) | ALMA (interferometric) | ALMA archive; **not an image the models can take** |
| SPT0418-47, SPT2147-50 | SPT2147 shows angular mass complexity; substructure vs multipoles is ambiguous (Lange+, arXiv:2410.12987) | JWST NIRCam | MAST; dusty lensed galaxies, unlike our sources |
| 28 quads (flux ratios) | halo-mass-function cutoff below 10^8.3 Msun (Nierenberg+, arXiv:2604.05237) | point-source flux ratios | not extended arcs; context only |

Conclusion: at most about 50 HST lenses carry a *model-dependent* "candidate / nothing detected" tag. Even these tags
mean "detected above roughly 1e9 Msun with that pipeline". Our "cdm" class means "point-mass subhalos of the training
mass range". The two do not map onto each other. Use the tags as context only; never compute accuracy against them.

## 2. Public archives of real strong-lens images (no login)

Pixel scale of the models' input (R0): 150 x 150 pixels of 0.05" (7.5" field), Gaussian PSF 0.087", per-image
min-max to [0, 1], **no lens light** (`src/lenser/sim/deeplense_like.py`, `configs/p4_ladder_v1.yaml`). Training
Einstein radius at the default mass: 1.28" (computed today with `DeepLenseLikeSimulator.theta_e(1e12)`; varied by the
F3 rungs).

| Set | N | Pixel / band / PSF | How to fetch (tested today) | Terms | Verdict |
|---|---|---|---|---|---|
| **Euclid Q1 Strong Lensing Discovery Engine** (papers A-E: arXiv:2503.15324 Walmsley+, 2503.15325 Rojas+, 2503.15326 Lines+, 2503.15327 Li+, 2503.15328 Holloway+) | Catalogue (MD5 matches Zenodo): 2,584 rows; subset `discovery_engine`: **250 A, 247 B**, 1,918 C; plus 56 A / 19 B `gz_euclid` (outside Q1, different selection) and 3 A `q1_serendiptous`. `lens.zip` holds the **336 modelled A/B lenses** (8,157 entries); joined with the modelling CSV, **185 are grade A** | VIS (I_E) at **0.1"/px**; per lens a 300x300 (30") multi-extension FITS: `VIS_FLUX`, `VIS_PSF` (21x21), `VIS_RMS`, plus NIR Y/J/H (FLUX, PSF 33x33, RMS) resampled to 0.1"; `result/lens_light.fits` = MGE lens-light model (150x150, aligned with the central 150x150 of the cutout, checked); VIS PSF FWHM about 0.16" (record text) | Zenodo DOI 10.5281/zenodo.15025832 (v0.0.3; concept DOI 10.5281/zenodo.15003116). `lens.zip` is 3.05 GB, but **any single lens can be range-fetched** (`curl -r <offset>-<end>` on `https://zenodo.org/api/records/15025832/files/lens.zip/content`, offsets from the zip central directory; about 2 MB per lens). IRSA alternative: `https://irsa.ipac.caltech.edu/SIA?COLLECTION=euclid_DpdMerBksMosaic&POS=CIRCLE+<ra>+<dec>+0.001&RESPONSEFORMAT=CSV` gives the MER tile files; cutout = `<access_url with irsa. host>?center=<ra>,<dec>&size=15arcsec`, which returned a 151x151 VIS cutout whose maximum equals the Zenodo cutout's maximum exactly. Same tile listing also gives `EUC_MER_CATALOG-PSF-VIS` and `GRID-PSF` files (large) | Zenodo record says CC-BY-4.0, but **ESA Q1 data are CC BY-NC 3.0 IGO** (cosmos.esa.int/web/euclid/q1-data-credits), publication sentence plus DOI 10.57780/esa-2853f3b. Record the stricter terms. | **Secondary set (B)**: largest, includes PSF, noise and lens-light model, but 2x coarser pixels. Einstein radii of grade A: median 0.89", 10-90% range 0.58-1.59"; only about 1/3 within 1.0-1.6" |
| **SLACS** (Bolton+2008, arXiv:0805.1931) | VizieR J/ApJ/682/964 table4 (fetched today): **69 grade A**, 19 B, 42 X; SIE Einstein radius (table5): median 1.16", max 1.78" | HST ACS/WFC F814W (some also F435W, WFC3 F160W); HAP mosaics at **0.04"/px**, units e-/s, SCI + WHT extensions; no PSF in the cutout | `https://mast.stsci.edu/hapcut/api/v0.1/astrocut?ra=<ra>&dec=<dec>&x=188&y=188&units=px` returns a zip of FITS, one per instrument and filter. 6/6 SLACS lenses tested had ACS F814W (J0946, J0029, J0903, J1100, J1251, J1618; J1618 spans several skycells). Python: `astroquery.mast.Hapcut` | MAST: public domain, "licensed under CC0"; acknowledge HST and STScI (archive.stsci.edu/publishing/data-use, /data-attributions) | **Primary (A)**: closest to R0 (space-based, 0.04-0.05", F814W, Einstein radii match training) |
| **BELLS** (Brownstein+2012, arXiv:1112.3683) | 25 definite + 11 probable; GO 12209 has 45 targets (MAST API) | ACS/WFC F814W, HAP 0.04" | same HAPcut pattern; 4/4 tested had F814W | as SLACS | **Primary (A)** |
| **BELLS GALLERY** (Shu+2016, arXiv:1608.08707) | 17 definite of 21 (GO 14189, 21 targets) | WFC3/UVIS **F606W**, HAP 0.04"; compact, high-redshift Lyman-alpha emitter sources | HAPcut, 4/4 tested had F606W | as SLACS | Secondary HST (band shift; Ritondale+ non-detections) |
| ML4SCI `real_hst.zip` (GSoC 2024 "SSL on Real Dataset" test, Drive `1aafE2nDp7S6j59sZcBIzP3FnQxVCmHCx`, live) | 152 lens + 63 non-lens (`nl_` prefix) `.npy`, each 334x334 big-endian float32 | HST, but band, pixel scale and coordinates **not stated** | Drive range requests work | no licence, no provenance | **Not for the paper**; at most a smoke test |
| ML4SCI Test V `lens-finding-test.zip` (`1doUhVoq1-...`, 2.11 GB, live) | 1,730/195 lenses, 28,675/19,455 non-lenses (train/test), 3x64x64 | survey not stated | Drive | none | Not useful (unknown survey, lens finding) |
| HSC SuGOHI | thousands of candidates | ground-based, about 0.17"/px | HSC DAS cutout returned **HTTP 401** (account needed) | HSC-SSP terms | No (needs account, ground-based) |
| DES / DECaLS / Legacy Surveys candidates | hundreds to thousands | 0.262"/px, seeing about 1" | `https://www.legacysurvey.org/viewer/fits-cutout?ra=<ra>&dec=<dec>&layer=ls-dr10&pixscale=0.262&size=64&bands=griz` works (tested on J0946) | Legacy Surveys acknowledgement (not re-checked) | No: 5x coarser pixels, arcs unresolved; would measure resolution, not realism |
| SLED (Strong Lens Database) | large compilation | mixed | site answered with a **CAPTCHA page** (HTTP 403); not attempted further | not checked | No (no programmatic access without a login) |
| COWLS (JWST COSMOS-Web; arXiv:2503.08777) | >100 candidates | NIRCam, 0.03/0.06" | GitHub repo (see P4 note) | repo MIT, imaging terms unknown | Exploratory only |

PSF for HST: the HAP cutouts carry no PSF. Use the STScI empirical STDPSF models (ACS and WFC3 PSF pages, both live
today). They are needed only if we re-render matched simulations, not for running the classifiers.

**Note:** while I worked, another process was writing `data/raw/euclid_q1_sled/lens.zip.part` in the main repo
(865 MB at 21:11 IST, growing) plus the catalogue CSV. I did not start it and did not touch it. Whoever owns that
session should record it in `docs/data_cards.md` (3.05 GB, MD5 `fc09586703c560c2af55dd50d6490c8b` per Zenodo).

## 3. The best honest use of unlabelled real images

The question is whether the classifiers *know when they are wrong*. Without labels we cannot measure accuracy or
calibration. We can still measure whether a model *signals* unfamiliarity, and we can catch it being wrong without
labels.

**Label-free analyses, strongest first:**
1. **Symmetry consistency (a label-free lower bound on error).** The true class of a lens does not change under 90°
   rotations or flips; it should not change under ±1-pixel recentring either. If the predicted class differs across
   these views, at least one view is wrong. Per image, the error rate over its views is at least
   1 − (share of views that agree with the most common class). Report this bound, and the share of flips made at
   high confidence (≥ the frozen abstention threshold). "Confident and inconsistent" is direct evidence of a model
   that does not know when it is wrong. Run the same on R0 and on the rungs, so the real-data bound sits beside the
   simulated one (where the true error is known and the bound can be checked).
2. **OOD scores and their detectability.** Energy score (Liu+, arXiv:2010.03759), maximum softmax, and Mahalanobis
   distance on penultimate features (Lee+, arXiv:1807.03888) fitted on R0 validation features. Report AUROC for
   real vs R0 and real vs the most realistic rungs (R4a, R4b, F7_euclid_vis): does the model's own score separate
   real images from its training domain?
3. **Abstention.** Share of real images above the pre-registered R0-validation abstention threshold, beside the same
   share on each rung (the ladder already gives the shift-vs-abstention curve; real data adds one more point on it).
4. **Disagreement.** Between seeds or ensemble members (mutual information, variance) and between architectures
   (ResNet-18 vs ViT-tiny, Cohen's kappa). On the sealed rungs, disagreement can be checked against true errors; on
   real data, report whether it rises as it should.
5. **Negative controls with a known answer.** Real *non-lens* cutouts (random Euclid Q1 or HST galaxies of similar
   brightness, processed identically) and empty-sky cutouts. A model that confidently assigns "cdm" or "axion" to an
   image with no lensed arc is wrong about something it should not even attempt, and the error is known without labels.
6. **Weak-tag context, strictly descriptive.** List outputs for J0946+1006 and for the published non-detections
   (Vegetti+2014, Ritondale+2019, Nightingale+ 45). No accuracy, no tests, and a sentence stating that the classes do
   not correspond.

**Prior work applying simulation-trained substructure models to real images (found today):**
- Zhang, Şengül, Dvorkin 2023 (arXiv:2308.09739): a neural likelihood-ratio estimator, trained on simulations, applied
  to 13 SLACS F814W lenses (0.04"/px, 100x100 cutouts, lens light *included* in the simulations rather than
  subtracted). Population-level slope only; no per-image classes.
- Wagner-Carena et al. 2023 (arXiv:2203.00690) and 2024 (arXiv:2404.14487): HST-like, COSMOS-source simulations aimed
  at real HST samples; simulation tests only.
- Filipp et al. (arXiv:2411.05905): NRE/NPE substructure estimators "exhibit significant biases" under slight shifts.
  This is the closest prior evidence for our question, on simulations only.
- Alexander et al. 2021 (arXiv:2112.12121): DeepLense domain adaptation, sim to sim.
- Simulation-only classifiers and detectors (context): Alexander+2019 (1909.07346), Alexander+2020 (2008.12731),
  Diaz Rivero & Dvorkin (1910.00015), Ostdiek+ (2009.06639, 2009.06663), Tsang+ (2401.16624), Campbell+ (2607.02663,
  polar transform with uncertainty), O'Riordan+ (2211.15679, Euclid sensitivity, simulated).
- Simulation-trained networks run on real lenses, macro-model parameters only (uncertainty precedent): LeMoN on SLACS
  (Gentile+, arXiv:2210.10793); LEMON on real HST and real Euclid Q1 lenses (Busillo+, arXiv:2503.15329).
- Not found: any paper running a DeepLense-style 3-class substructure *classifier* on real images and reporting its
  confidence, OOD or abstention behaviour. This is a search result, not a novelty claim; it needs the P1-style
  novelty check before any "first".

## 4. Common Test I and the DeepLense test datasets (checked today)

- **Where it is linked:** `ml4sci.org/gsoc/2026/proposal_DEEPLENSE1.html` → test document
  `docs.google.com/document/d/10APh49fvayGoSftzO4fGXs2HP3uvYSzG-fSrq4xHL1w` → Common Test I "dataset.zip" =
  `drive.google.com/file/d/1ZEyNMEO43u3qhJAwJeBZxFBEYc_pVYZQ` (**live**, 1,127,280,374 bytes, range requests work).
  The 2025 page links a different document (`1a-5JiHph3K59gV3-kEZWzKYTFMvDeYiJvoE0U2I4x0w`) and the 2024 page another
  (`1P8SC5bh7twrWta4MD8jpn5kwEmoIAYlDd39iVWRkkq8`); **both use the same Drive file ID** for Common Test I. The
  2022/2023 pages link `1y9-F1Z8iz_GvVRL9lQmMKlbq3ID3spiW0npe1s1fXwg`, whose export returned HTTP 410 today.
- **Description in the 2026 document:** three classes (no substructure, subhalo, vortex) and "normalized using
  min-max normalization". No licence, no simulator settings, no citation.
- **Match with `lumijek/deeplense` (new, stronger than the 17 Nov CRC check).** Read from the official zip's central
  directory: 37,500 `.npy` entries (train no/sphere/vort 10,000 each; val 2,500 each). The set of names and every size
  equals `data/manifests/kaggle_lumijek_deeplense.sha256`. Then 40 randomly chosen entries (seed 20261121) were
  range-fetched, inflated, CRC-checked and hashed: **40/40 SHA-256 identical** to our manifest. To become evidence, a
  committed script must repeat this (cost: about 4 MB central directory + 7 MB of entries).
- **DeepLenseSim Model I-III Drive links:** all six README links (re-read from GitHub `main` today) still return
  **404**. Model IV has no links. The email route stays open; Common Test I is the only official ML4SCI simulated set
  we can verify.
- Other live test files: Tests VII/IX `Dataset.zip` (`1znqUeFzYz-...`), super-resolution `Dataset.zip`
  (`1uJmDZw649XS-...`), `Dataset 3B.zip` (`1plYfM-...`: 300 HR/LR pairs, described as real HSC/HST; HR 65,664 B,
  LR 16,512 B), `Samples.zip` (`1cJyPQzVOzsC...`, diffusion). The old 2024 document's `1K5cJbC9rfTuUIYVF-AL0NKXNvpXbH9-A`
  returns 404.

## 5. Recommended minimal real-data work package (U11-R)

**Status and order (respecting rules 2, 3, 8):** pre-registration §9 already allows an exploratory, label-free U11 on
"HST cutouts of known lenses". The Euclid set, the controls and the consistency bound go beyond that text. Write them
into a dated amendment (A3), **tagged before any frozen model sees a real image**, together with the sample lists and
the preprocessing. Real images are not sealed test sets; still, freeze their lists and hashes in a manifest before
inference.

**Data (about 0.5 GB total; needs Srijeet's approval for any download over 50 MB):**
- **Primary, HST F814W:** SLACS grade A (69) + BELLS definite (25), ACS/WFC F814W, through HAPcut at 188x188 px of
  0.04" (= 7.52"; `fov_num_pix(150, 0.05, 0.04) = 188`). Expect about 85-94 usable lenses after coverage and quality
  cuts. Fixed exclusion rules: no F814W HAP coverage, chip gap or saturation inside 3", bright neighbour inside the
  field. About 0.4-1.5 MB per lens, about 100 MB in total.
- **Secondary, Euclid VIS:** the 185 grade-A `discovery_engine` lenses in `lens.zip`. Take `VIS_FLUX`, `VIS_RMS`,
  `VIS_PSF` and `result/lens_light.fits` by range request (about 2.2 MB per lens, about 400 MB), or from the full zip
  if the running download completes. Pre-register a sub-analysis on the θE-matched subset (1.0-1.6"; about 1/3 of the
  sample).
- **Secondary HST band shift (optional):** BELLS GALLERY F606W (17-21).
- **Negative controls:** 100 non-lens early-type galaxies per instrument of similar magnitude (HST: from the same
  HAP mosaics, off-target; Euclid: Q1 MER catalogue objects through the IRSA cutout pattern) plus 100 empty-sky cutouts.

**Preprocessing (identical for real images and controls; scripted, hashed, fixed before inference):**
1. Centre on the catalogue lens position (Euclid: the cutout centre; mask centre (0, 0) in `info.json`). Record the
   centroid offset.
2. **Lens light:** the models never saw lens light, so the primary variant subtracts it.
   - Euclid: subtract the published MGE `lens_light.fits`. Checked on one lens: it aligns with the central 150x150
     pixels, and after subtraction the arcs are clearly visible.
   - HST: no public lens-light images, so fit an elliptical Sérsic (or 2-Sérsic / MGE) with lenstronomy, masking an
     annulus at the SLACS Einstein radius.
   - Also report the unsubtracted variant: the subtraction is itself a modelling choice and a shift.
3. Crop the field: Euclid 76x76 VIS pixels (`fov_num_pix(150, 0.05, 0.1) = 76`, the same field as the F7_euclid_vis
   rung); HST 188x188 at 0.04". Map to 150x150 at 0.05" with `lenser.sim.resample.resample_to_grid` (bilinear,
   flux-conserving), exactly as the F7 rungs do.
4. Per-image min-max to [0, 1] with `lenser.data.minmax` (as the sealed rungs). Min-max is fragile to residual cores,
   cosmic rays and neighbours. Pre-register one robustness variant (percentile clip at 0.1/99.9 before min-max) and
   name the primary one in advance.
5. Record a per-lens arc signal-to-noise from the RMS/WHT maps inside the arc mask, so each real lens can be placed on
   the ladder's noise and S/N axis.

**Analyses:** §3 items 1-6 for every frozen model (both architectures, all seeds and ensembles), beside the same
quantities on R0, F4_cosmos, F7_euclid_vis, F7_hst_f160w, R4a and R4b. Lens-level bootstrap intervals (n ≈ 90 gives
about ±0.10 on a proportion). Inference only: minutes on the Mac (rule 9 satisfied).

**What can be claimed:**
- Descriptive statements: "On N real HST/Euclid lenses the frozen models' confidence, abstention, OOD scores and
  disagreement were X, compared with Y on the simulated rungs."
- "The OOD score separates real from training images with AUROC Z" (a statement about the model's self-knowledge).
- A label-free **lower bound** on the error rate from symmetry flips, and the share of those flips made at high
  confidence.
- Confident substructure calls on non-lens controls are errors by construction.

**What cannot be claimed:** accuracy, calibration or ECE on real data; any detection or non-detection of dark matter
in any real lens; agreement or disagreement with published detections as "validation"; "real-data validated" (rule 12);
anything about the vortex/axion class on real data beyond its frequency.

## 6. Risks

- **Selection effects.**
  - Euclid Q1 lenses were found by ML ranking, then citizen scientists, then experts (ensemble purity about 52% for
    grade A/B at 50% completeness, arXiv:2503.15328). The grade-A set favours bright, obvious arcs. Lenses that the
    modelling could not fit sit outside `lens.zip` (in `unsuccess.zip`, `group.zip`, `recenter.zip`).
  - SLACS and BELLS are spectroscopically selected: massive early-type lenses with compact, bright sources.
  - Neither sample represents "all lenses", and the two differ from each other.
- **Lens light.** It dominates real images. Subtraction residuals (cores, dust lanes, isophote twists) can look like
  perturbations. This is the single biggest confounder; hence two variants and the non-lens controls, which go through
  the same subtraction.
- **Band and source mismatch.** The R0 sources are smooth Sérsic profiles in a generic band. Real sources are clumpy,
  star-forming galaxies, at higher redshift than the COSMOS sources of F4/R4. F606W and Euclid VIS (broad
  550-900 nm) sample them differently.
- **PSF.** The Zenodo README itself warns that its VIS PSF "may be inadequate for more detailed science such as dark
  matter substructure studies". This matters only if we re-simulate; the classifiers never take a PSF.
- **Resolution and Einstein radius.** Euclid has 2x coarser pixels, and its Einstein radii are smaller than the
  training value. The ring-size shortcut (U8) can dominate the outputs; hence the θE-matched subset.
- **Contaminants.** Neighbours, cosmic rays, chip gaps and drizzle artefacts in HAP mosaics; multiple skycells per lens
  (seen for J1618+4353). Fixed exclusion rules must be written first.
- **Licences.**
  - Euclid Q1: non-commercial (CC BY-NC 3.0 IGO); the exact credit sentence and DOI are required. The Zenodo CC-BY-4.0
    field must not be taken as the governing licence.
  - MAST: CC0 with acknowledgement.
  - ML4SCI files have no stated terms, so they are not used in the paper.
  - VizieR tables: CDS acknowledgement.
  - Nightingale's repository: MIT.
- **Rule risks.**
  - Running models on real images before the amendment is tagged would make the analysis post hoc.
  - Downloads over 50 MB need Srijeet's approval.
  - The parallel `lens.zip` download must get a data card and checksum.
  - Every reference in this note still has to pass the scripted bibliography check.

## Sources (resolved 2026-11-21; not yet through `scripts/lit_search.py`)

Papers (arXiv): 2503.15324, 2503.15325, 2503.15326, 2503.15327, 2503.15328, 2503.15329 (Euclid Q1 lens papers and
LEMON); 0805.1931 (SLACS); 1112.3683 (BELLS); 1608.08707 (BELLS GALLERY); 0910.0760, 1201.3643, 1405.3666, 1811.03627,
2209.10566, 2407.12910, 2505.07944, 2506.07978, 2112.00749, 1601.01388, 2410.12987, 2604.05237, 2111.08718, 2211.15679,
2306.11781 (substructure analyses and reviews); 2308.09739 (DOI 10.1093/mnras/stad3521), 2203.00690, 2404.14487,
2411.05905, 2112.12121, 1909.07346, 2008.12731, 1910.00015, 2009.06639, 2009.06663, 2401.16624, 2607.02663, 2210.10793
(ML substructure / sim-to-real); 2010.03759, 1807.03888, 1612.01474, 1906.02530 (OOD and uncertainty under shift);
Powell+2025 DOI 10.1038/s41550-025-02651-2 (Crossref).

Data and services: zenodo.org/records/15025832 (Euclid Q1 lens record) ·
cosmos.esa.int/web/euclid/q1-data-credits · irsa.ipac.caltech.edu/data/Euclid/docs/overview_q1.html ·
irsa.ipac.caltech.edu/SIA (collection `euclid_DpdMerBksMosaic`) · mast.stsci.edu/hapcut ·
archive.stsci.edu/publishing/data-use and /data-attributions · stsci.edu/hst/instrumentation/acs/data-analysis/psf ·
stsci.edu/hst/instrumentation/wfc3/data-analysis/psf · VizieR J/ApJ/682/964 (SLACS tables 4, 5; CfA mirror, since
the CDS host returned an "unavailable" page) · MAST API `Mast.Caom.Filtered` (programmes 10886, 12209, 14189) ·
github.com/Jammy2211/autolens_subhalo · legacysurvey.org/viewer · ml4sci.org/gsoc/2026/proposal_DEEPLENSE1.html and
the 2025/2024 pages · the Drive file IDs in §4 · github.com/mwt5345/DeepLenseSim (Model I-III READMEs).
