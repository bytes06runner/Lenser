# P3 audit: baselines, information limit, simulator upgrades (P3, P3b, P3c groundwork)

- Date: 2026-11-16 (03:30 IST)
- Reviewer: independent reviewer (given only the repo path, the phase goal and the checklist)
- Audited commit: `80f1654` (fresh clone into a scratch directory outside the repo, `git checkout 80f1654`, tree clean)
- Interpreter: the main checkout's `.venv/bin/python` (Python 3.11, extras sim/ml/halo) with `PYTHONPATH=<clone>/src`;
  `import lenser` resolved to the clone.
- Gitignored artefacts READ (not modified) from the main checkout: `models/p3/**`,
  `data/raw/kaggle_lumijek_deeplense/...` (manifest only), `data/raw/cosmos_real_galaxy/**`.
- Nothing was downloaded and no network check was made. Nothing in the repo was changed except this file.

## 1. What I ran

| Check | Result |
|---|---|
| `make test` (clone) | 303 passed, 1 skipped (network test); exit 0 |
| `scripts/p3_report.py --check` | up to date |
| `scripts/p1_report.py --check`; `scripts/verify_bib.py paper/refs.bib` (offline) | up to date; 85 entries, 0 failing |
| SHA-256 of every weight and logits file listed in the three `results/kaggle/p3_baselines*/.../results.json` | 36/36 match `models/p3/**` |
| Independent recomputation of every chunk's val and test metrics from the stored logits (own softmax, sklearn ROC AUC and log loss, own 15-bin ECE, Brier) | 18/18 chunks, all of accuracy, macro AUC, NLL, Brier, ECE agree to < 1e-6; class counts 2500/2500/2500 (copy) and 5000/5000/5000 (simulator) |
| Aggregates (mean, sample SD with ddof=1) and the three comparison rows | all reproduce the results files and `docs/generated/P3_evidence.md` |
| Published median for the simulator comparison | from `results/p3/published_baselines.json`: 10 Model I runs, 8 at or above 50%, median 90.395 |
| Provenance of all 14 P3/P3b/P4 results files (+ lit_search_v4, P2 inventory) | `git_dirty: false`; entry-point SHA-256 equals the file at the recorded commit; recorded config equals the YAML at that commit; no config edited after its run (`git log <run commit>..HEAD -- <config>` empty) |
| Alignment and reproducibility of the simulator test set | regenerated 6 test images (no_sub 0; cdm 0, 1, 4321; axion 0, 4999) with the HEAD simulator (after the draw/render refactor), ran the stored ResNet-18 seed-0 weights on them: logits equal the stored test logits to <= 3e-5; a wrong-index control differs by 10 |
| `lenser.information` re-run (HEAD code, config seeds) | 7 images (as_coded: cdm 0, 1, 4321, axion 0, 4999; docstring_slope: cdm 0, 7): oracle, linear, refit S/N, absorbed fraction and condition number equal `results/p3/information_v1.json` to all printed digits |
| Oracle cross-check | max relative difference 3.82e-8 (axion), 5.35e-8 (cdm), equal to the stored values |
| Information quantiles and share-below on the evidence page | recomputed from per-image values; all match |
| `results/p3/snr_join_v1.json` | ensemble Spearman, lowest/highest-bin accuracy and confidence recomputed for all 12 model x class x measure rows plus the no_sub references: all match |
| `scripts/p4_power.py configs/p4_power_v1.yaml <scratch>` | bit-identical to `results/p4/power_v1.json` |
| COSMOS: catalogue SHA-256 vs committed manifest; archive SHA-256; pool counts and overlaps with HEAD code | both catalogue files match; archive `8e84899c...` matches; counts 13389/1643/1606 reproduce; 0 galaxy overlaps between pools; all selected galaxies have SERSICFIT status 1 (valid) |
| Kaggle copy overlap | committed manifest: 37,500 files, 37,500 distinct SHA-256, none shared between `train/` and `val/` |
| Tags and seals | no tags in the clone or in the main checkout; `data/sealed/` holds only `.gitkeep`; no FROZEN manifest |
| Model use on shifted data | only in-distribution test logits exist; `kaggle/jobs/p4_design_severities` and `p3b_information_pyhalo` load no model |
| Real-galaxy vs twin rendering (6 test-pool galaxies, rotations 0 and 0.8 rad) | position angles agree within about 3 degrees; the twin's second-moment radius is 1.2-1.7x the prepared stamp's |
| pyHalo 1.4.6 `PresetModels/cdm.py` signature | `log_m_host=13.3` default; the simulator does not pass it |

## 2. Claims and evidence

| # | Claim | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | Test suite passes at the audited commit | `make test` | PASS | 303 passed, 1 skipped. HANDOFF still says 300/2 (older commit; see L7). |
| 2 | Evidence page is generated, not hand-edited | `scripts/p3_report.py --check` | PASS | |
| 3 | Every weight/logits file matches its SHA-256 (D-040, D-043) | three `results.json` + `models/p3/**` | PASS | 36/36 |
| 4 | Per-run test metrics in the results files | stored logits | PASS | independent code, 18 chunks |
| 5 | Aggregates (mean ± sample SD over 3 seeds) on the evidence page | results files | PASS | |
| 6 | Kaggle copy v1 ResNet-18: -20.55 pp, AUC -0.0875, OUTSIDE tolerance (D-032) | `p3_baselines_kaggle_v1/results.json` | PASS | |
| 7 | v2 (post hoc) ResNet-18 upstream recipe: -1.20 pp, AUC -0.0019, WITHIN tolerance | `p3_baselines_kaggle_v2/results.json` | PASS | labelled post hoc in config, D-033, D-043 and the page |
| 8 | Simulator ViT-Tiny +3.36 pp vs median 90.395 of 8 non-failed runs, OUTSIDE (D-040) | `p3_baselines_sim_v1/results.json`, `results/p3/published_baselines.json` | PASS | ours is also above the best published Model I run (91.64) |
| 9 | Published numbers are the upstream README values at `0f17e80` | `results/p3/published_baselines.json` | UNCLEAR | source lines and README SHA-256 stored; not re-fetched (no downloads) |
| 10 | Tolerances fixed before training (D-030) | `git log` of configs | PASS | median rule committed at `0a4c4bd`, before run commit `18ba9ca`; no later edits |
| 11 | Clean provenance for every committed result | 14 results files | PASS | |
| 12 | Draw/render refactor is bit-identical (D-038); image i of class c lines up with the test logits (D-035, join) | regeneration + stored model | PASS | stronger than the repo's own test: images from HEAD reproduce the Kaggle-trained model's logits |
| 13 | `results/p3/information_v1.json` values | re-run of `lenser.information` | PASS | 7 images, both variants |
| 14 | Oracle cross-check (D-038) | `information_v1.json`, `oracle_snr_v1.json` | PASS | |
| 15 | Information quantiles / share-below on the page | per-image values | PASS | |
| 16 | Join table (Spearman, bin accuracy/confidence) | logits + `information_v1.json` | PASS | |
| 17 | Sample-size results | `results/p4/power_v1.json` | PASS | reproduces bit for bit; see M1 for what n means |
| 18 | Simulator splits disjoint (registry + content hash) | `configs/split_registry.yaml`, `results.json` `splits_disjoint_by_content_hash` | PASS | `assert_disjoint` is called in `prepare_sim` |
| 19 | Kaggle copy train/val vs test disjoint | P2 manifest and inventory | PASS | the P3 runner itself does not re-check (L3) |
| 20 | COSMOS galaxy pools disjoint (D-042) | `results/p3b/cosmos_inventory_v1.json` | PASS | recomputed: 0 overlaps |
| 21 | COSMOS inventory describes the stamps the simulator uses | `cosmos_inventory_v1.json` | FAIL | inventory run at `416a209`, before `c922536` changed stamp preparation; HEAD gives different stamp sides (e.g. test 51/75/87/125/73 vs recorded 71/109/139/191/117) (L1) |
| 22 | No sealed set, no `prereg-v1` / `models-frozen-v1` tag | clone, main checkout | PASS | remote tags not checked (no network) |
| 23 | No model evaluated on a shifted test set | code and results | PASS | |
| 24 | v4 bibliography: 19 new entries resolve to the v4 search with matching titles; 85 entries verified | `paper/refs.bib`, `results/p1/lit_search_v4.json` | PASS | online resolution not re-run here (UNCLEAR for that part only) |
| 25 | Three verbatim quotes in `P3_information_limit_prior_work.md` | v4 abstracts (2211.15679, 2509.02660, 2608.18224) | PASS | all under 15 words |
| 26 | Paraphrases of despali2021, nightingale2022, hezaveh2012, adam2026, vassilakis2026, oriordan2022 | v4 abstracts | PASS | "sensitivity maps" is attributed to gravitational imaging via `vegetti2009`, whose abstract does not mention them; despali2021 supports it |
| 27 | Novelty wording within rule 6 ("we are not aware ...", search date) | prior-work note, D-037 | PASS | abstract-level search only; scope stated |
| 28 | D-032: ResNet-18 at chance for about the first third, best epoch last or second-to-last | v1 histories | PASS | |
| 29 | D-040/D-043: "under-training signal" because best validation epoch is at the end | histories of all runs | UNCLEAR | with warm-up+cosine or one-cycle schedules the learning rate reaches zero at the end, so a final best epoch is expected; simulator val NLL changes by < 0.006 over the last 4 epochs. Real for Kaggle v1 ResNet-18 (val accuracy still rising), not shown for the simulator runs (L4) |
| 30 | D-043: the v1 gap is a training-recipe / under-training effect, not a data or code defect | v2 vs v1 | PASS | post hoc and labelled; v2 changed optimiser, schedule, weight decay and epochs at once, so which change matters is not identified |
| 31 | D-043: simulator comparison not cleanly met, not explained by a test | page | PASS | accurate self-assessment |
| 32 | D-038: instrument presets contain no hand-typed numbers | `instrument_settings`, `tests/test_sim.py` | PASS | |
| 33 | D-038/D-037: `lenser.information` maths (whitening, SVD projection, absorbed share, central differences) | code review + toy tests | PASS | noise variance formula matches the simulator's noise model, including the second Poisson draw |
| 34 | Refit S/N is "the part of the signal no smooth model in this family can imitate" | `information.refit_snr` | UNCLEAR | local, unbounded fit started at the truth; max parameter shift and nfev are not stored; the value is an upper bound on the family's best fit (M3) |
| 35 | D-039 / `P3b_physical_populations.md` / learning note: the pyHalo option gives a physically normalised CDM population for this lens | `deeplense_like._cdm_pyhalo`, pyHalo 1.4.6 | FAIL | host halo mass is never passed: pyHalo uses `log_m_host=13.3` while the simulator's lens is 1e12 Msun; subhalo abundance scales with host mass (H1) |
| 36 | P3b note settings table | `SimSettings` | FAIL | table says `pyhalo_log_mlow` default 6.0; code (and D-039) use 7.0 (L2) |
| 37 | D-039 seeding: same seed same realization, global state restored | `tests/test_pyhalo_population.py` | PASS | |
| 38 | D-042: `cosmos` and `cosmos_twin` images show the same galaxy with the same orientation | rendering check | PASS | angles within ~3 degrees |
| 39 | D-042 / learning note: the twin has "the same size, shape and brightness"; real vs twin is a clean single factor | rendering check, `sources.prepare_stamp` | FAIL | flux is matched, size is not: the stamp is truncated at 2 sigma and contains the HST PSF (the sample's PSF images are not used); the twin is a full analytic Sersic without that PSF; twin second-moment radius 1.2-1.7x the stamp's (M2) |
| 40 | D-042 and data card: COSMOS "downloading" / "Not downloaded yet"; data card has checksums for every dataset used | `docs/decisions.md`, `docs/data_cards.md` | FAIL | stale at the audited commit; the archive SHA-256 and manifest exist only in the results file (M4) |
| 41 | Data cards for pyHalo, Colossus and `lenser.sim` are current | `docs/data_cards.md` | FAIL | pyHalo "not installed yet", Colossus "we do not use it yet", `lenser.sim` "Runs so far: timing_v1" (the 90k-image P3 split is not listed) (M4) |
| 42 | Predictions §1: most vortex images keep refit S/N below 3 | `information_v1.json` | PASS | 65.2% |
| 43 | Predictions §2: models near-perfect and confident on the lowest-refit-S/N vortex images; negative rank correlation | `snr_join_v1.json` | PASS | |
| 44 | Predictions §3: for CDM "confidence follows accuracy closely across S/N bins" | `snr_join_v1.json` | UNCLEAR | true from bin 3 upward; lowest bin overconfident by 0.11 (ResNet-18) and 0.09 (ViT-Tiny) (L6) |
| 45 | Predictions §4: docstring slope leaves CDM below detection even for the oracle | `information_v1.json` | PASS | oracle S/N < 3 for 96.7%, < 1 for 90.8% |
| 46 | Pre-registration is a draft, not frozen, no tag | `docs/preregistration.md`, tags | PASS | |
| 47 | Pre-registration C1 "(supported in P3, descriptive); the task is hard because of lens/source ignorance, not noise" | P3 results | UNCLEAR | P3 supports the first half only; in R0 the lens is fixed, models need no marginalisation and reach about 95% (L5) |
| 48 | Pre-registration §10.2: severities computed "on the R0 test lenses" | `configs/p4_design_severities_v1.yaml` | FAIL | the committed job uses a separate design split (correct); the draft text points at the test lenses (L5) |
| 49 | Pre-registration §3 test size justified by `power_v1.json` | `scripts/p4_power.py` | UNCLEAR | power and interval widths use n = 3 x n_per_class, but P-1/P-2 and class-wise ECE are per-class (M1) |
| 50 | `p3_snr_join.py` binning and class alignment | code + regeneration | PASS | |
| 51 | `p4_power.py` McNemar and calibrated-model simulations | code review | PASS | apart from M1 |
| 52 | Status documents current | `README.md`, `docs/master_plan.md`, `docs/HANDOFF.md` | FAIL | README: "P1 ... done ... No models or data yet"; master plan U3 "Not started"; HANDOFF: last commit `28fb1ee`, v2 "RUNNING" although committed, 300/2 tests (L7) |
| 53 | Hand-typed numbers in D-032..D-043 and P3 docs | docs | PASS | only planning estimates (epoch seconds, GPU hours, 4.4 GB, s/image) and counts that match files (85 entries, 19 papers); result numbers are referenced to the generated page |
| 54 | No "first"/"state of the art"/"outperforms" language | P3 docs | PASS | |
| 55 | Local compute rule (runs under ~5 min) | `information_v1.json` `seconds` | PASS | 3837 s run, self-reported as a deviation in D-038 |

Counts: 41 PASS, 8 FAIL, 6 UNCLEAR.

## 3. Defects

### High

- **H1. pyHalo host mass not set (rows 35, P4 F5, C2, P-4).** `_cdm_pyhalo` calls `CDM(...)` without `log_m_host`,
  so pyHalo 1.4.6 assumes a 10^13.3 Msun host (and its default `c_host`, `r_tidal`), while the simulator's lens is a
  10^12 Msun SIE. pyHalo rescales the subhalo abundance with host mass, so the "physically normalised" population is
  normalised for a host about 20 times heavier than the lens it is placed in. The running Kaggle job
  `p3b_information_pyhalo_v1` (D-041) and the F5 variants of `p4_design_severities_v1` inherit this.
  **Fix:** add a `pyhalo_log_m_host` setting (default `log10(main_halo_mass)`, per-image when
  `main_halo_log10_mass_sigma > 0`), record it in params, add a test that the passed host mass equals the lens mass,
  and run the pyHalo information and design jobs under new configs (v2). Keep the v1 outputs, labelled as using the
  pyHalo default host. Not a P3-gate blocker; a P4 blocker.

### Medium

- **M1. Power analysis uses the total over classes (row 49).** `p4_power.py` passes `n_tot = n_per_class x 3` to the
  accuracy, ECE-floor and McNemar simulations. The key hypotheses (P-1, P-2: vortex and cdm gaps; class-wise ECE) are
  per class, with a third of the images; their intervals are about sqrt(3) wider and the McNemar power lower than
  stated. **Fix:** a v2 config/results with per-class n (and the pooled n where pooled metrics are used); base §3 on it.
- **M2. Real galaxy vs twin is not a single factor (row 39).** The prepared stamp is 2-sigma truncated and includes the
  HST PSF; the twin is an untruncated analytic Sersic without it; measured sizes differ by 1.2-1.7x. F4 would mix
  "lumpiness" with size, concentration and PSF. **Fix:** convolve the twin with the galaxy's catalogued PSF image (or
  use a PSF-deconvolved real galaxy as GalSim does), or fit the twin to the prepared stamp; add a test that real and
  twin second moments agree within a stated tolerance; reword D-042 and the learning note until then.
- **M3. Refit S/N robustness (row 34).** `refit_snr` is unbounded (n_sersic, R_sersic, ellipticities can leave their
  physical ranges), single-start from the truth, and `batch_one` drops `nfev` and `parameter_shift_in_steps`. Spot
  checks show modest shifts (about 30-65 steps, i.e. a few per cent) and status 2, so the committed numbers look
  sane, but this cannot be audited from the results file. **Fix:** store nfev, shift and fitted parameters; add
  bounds; a multi-start check on a subsample; state in the docs that the refit S/N is an upper bound on the best
  smooth fit within the family.
- **M4. Data cards and D-042 stale (rows 40-41; rule 11).** COSMOS card says not downloaded and has no checksum; pyHalo
  and Colossus cards contradict the U4 entry; the `lenser.sim` card does not list the P3 split. **Fix:** update the
  cards to point at `results/p3b/cosmos_inventory_v1.json` (archive SHA-256 `8e84899c...`, manifest
  `data/manifests/cosmos_23.5.sha256`), remove the stale pyHalo/Colossus lines, list `p3_baselines_sim_v1`
  (dataset version and image-hash digest from its results file). Add an addendum to D-042 (decisions are not edited).

### Low

- **L1.** COSMOS inventory stamp sides predate the neighbour removal (row 21). Re-run as `cosmos_inventory_v2` or note
  in a decision that the recorded stamp sides are pre-`c922536`.
- **L2.** `P3b_physical_populations.md` table: `pyhalo_log_mlow` default 6.0 vs code 7.0; the mass-sheet sentence is
  attached to line-of-sight haloes only, but pyHalo also adds a sheet for subhaloes.
- **L3.** `lenser.baselines.prepare_kaggle` does not call `assert_disjoint` (rule 4 says the check runs); it relies on
  the P2 inventory. Add a content-hash check of train+val vs test in the runner.
- **L4.** "Under-training" inferred from best-at-last-epoch (row 29) is weak under decaying schedules; for U1 use a
  longer-schedule comparison or a val-NLL slope, and reword D-040/D-043.
- **L5.** Pre-registration draft: C1 says "supported in P3" for a statement P3 only half supports; §10.2 says
  severities are computed on the R0 test lenses, contradicting the design-split job (use the design split); F7
  "resampled to the R0 grid" has no implementation yet.
- **L6.** Predictions §3 "closely" (row 44): add the lowest-bin exception.
- **L7.** README status line, `docs/master_plan.md` U3 status and `docs/HANDOFF.md` (last commit, job status, test
  count) are stale at `80f1654`.
- **L8.** `docs/claims.md` has no P3 rows; the descriptive P3 statements that may reach the paper (comparisons, join
  pattern, predictions' factual parts) need claim IDs pointing at this audit.
- **L9.** `P3_information_limit_prior_work.md` declares double quotes verbatim but also quotes non-verbatim phrases
  ("novel metric", "new sensitivity measure"); use another mark for forbidden wording.
- **L10.** Rule 4 "disjoint source galaxies" cannot hold for the R0 recipe: every image uses the same Sersic profile
  (only its position varies). Record this as a documented exception in the `lenser.sim` data card so it is not read
  as leakage later.
- **L11.** `COSMOS_PIXEL = 0.03` is typed in code although the catalogue has a `PIXEL_SCALE` column; read it (or
  assert equality) and use `FIT_STATUS`/`viable_sersic` explicitly in the selection (currently all selected fits
  happen to have status 1).

## 4. Verdict

**P3 gate.** Every reported number reproduces from the committed results files and the stored logits; provenance is
clean; tolerances were fixed before training; the in-distribution test set is reproducible from seeds and aligned with
the logits. Comparison 1 (Kaggle copy, ResNet-18) is outside its pre-stated tolerance and is explained post hoc by the
v2 diagnostic, which lands within the same tolerance on identical data, split and seeds; the explanation is labelled
post hoc and is adequate for the gate's "or the discrepancy explained" branch. Comparison 2 (simulator ViT-Tiny) is
outside tolerance on the high side by 0.36 pp beyond the 3 pp band, above every published Model I run, and is
explained only by untested candidates (re-simulated data, pretraining, selection rule). D-043 states this correctly:
the gate as written is **not cleanly met**; accepting the stated explanation for an over-performance on re-simulated
data is a defensible decision for Srijeet, but it must be recorded as a judgement, not as a passed test. No FAIL row
concerns a P3 number.

**Readiness for P4.** Not yet. Before `prereg-v1`: fix H1 and re-run the pyHalo information/design jobs (F5, C2 and
P-4 depend on it); fix M1 so the test size is justified for the per-class hypotheses; fix or reword M2 before F4 is
pre-registered; add M3's diagnostics before the refit S/N becomes a confirmatory measure; bring the data cards and
status documents up to date (M4, L7); close the draft's open items, including L5. None of these requires touching
any committed result.
