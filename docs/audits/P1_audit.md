# P1 audit: literature and novelty check

- Date: 2026-11-15
- Reviewer: independent reviewer sub-agent
- Audited commit: `667116ac70381c64d8c396accecf90bc696b0278` (HEAD of `main`, working tree clean)
- Scope: phase P1 goal and checklist as given to the reviewer. Scratch work is in `/tmp/p1audit/` (not part of the repo).
  Nothing in the repo was changed except this file.

## 1. Re-run checks

| Check | Result |
|---|---|
| `make test` | 147 passed, 1 skipped (network test, skipped by design) |
| `make clean-clone-test` | 147 passed, 1 skipped; exit 0 |
| `scripts/p1_report.py --check` | up to date |
| `scripts/make_bib.py --check` | up to date |
| `make verify-bib-online` | 47 entries, 0 failing (arXiv + Crossref, 3 s pauses) |
| Counts recomputed directly from `results/p1/*.json` (own code) | all match `docs/generated/P1_evidence.md`: 30 queries; 24 known IDs; 160 unique papers (equals the union of query IDs and known IDs); screening 6 closest / 27 related / 2 foundation / 12 method / 113 off-topic; upstream 26 folders, 779 files, totals (calibration_metric 0, temperature_scaling 59, abstention 0, ood 0, shift 1, ensemble 12, nll_brier 0, domain_adaptation 108, uncertainty 0); full-text counts for prasha2025, agarwal2024, swierc2024, alexander 2112.12121 and tsang2024 rows |
| Upstream scan re-done independently on my own sparse clone at `0f17e80b4e8e5a720aeeea563573881ccd70adb0` | 779 files, 26 folders, identical totals for every pattern |
| PDF hashes | my downloads of the six closest papers from arxiv.org have the same SHA-256 as recorded in `results/p1/fulltext_scan.json` |
| arXiv queries re-run live (7 of 30: N1, N3, N4, N6, D7, R1, D1) | identical totals and identical ID sets to `results/p1/lit_search.json`; no drift |

## 2. Claims and characterizations

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| C001 | As of 2026-11-15 no prior work found that measures calibration and selective prediction of substructure classifiers across a controlled realism ladder (limits apply) | `docs/novelty_check.md`, `docs/generated/P1_evidence.md`, `results/p1/*.json` | PASS | My own 27 differently worded arXiv queries and 6 web searches found no contradicting paper (section 3). Some related papers were missed, none changes the verdict. |
| C002 | Prasha et al. 2025 show a reliability diagram for a DeepLense 3-class classifier in-distribution and list domain shift as not addressed | `docs/related_work.md` §A, `results/p1/fulltext_scan.json` | PASS | Checked in the PDF: Fig. 4 reliability diagram for one model (baseline configuration) on their own split of DeepLense data; temperature scaling and isotonic regression named only as possible next steps; limitation (2) quoted verbatim. No ECE, no shifted test set, no abstention. |
| C003 | DA for DeepLense substructure classification was evaluated with accuracy/AUROC, without calibration metrics (Alexander et al. 2021; upstream DA folder) | `docs/related_work.md` §A, `results/p1/upstream_scan.json` | PASS | PDF Tables III-IV and the folder README report accuracy and AUROC only (Model A to Model B). AdaMatch and self-ensembling use confidence thresholds inside training, which is not a calibration metric. |
| C004 | For lens-parameter regression, UDA improved calibration/coverage under a noise shift (Agarwal 2024; Swierc 2024) | `docs/related_work.md` §C | PASS | Both PDFs: noiseless source vs DES-like noise target; Agarwal measures uncertainty coverage for Einstein radius (MVE), Swierc posterior coverage for five lens parameters (NPE). |
| C005 | NRE/NPE subhalo-population estimators show significant biases under small shifts (Filipp 2024) | `docs/related_work.md` §B | PASS | Abstract and PDF agree. Minor: the paper studies SNPE (sequential NPE); the claim says NPE. |
| C006 | No calibration-metric, abstention or OOD terms in DeepLense at 0f17e80 (keyword scan; temperature-scaling matches are NT-Xent) | `results/p1/upstream_scan.json` | PASS | Reproduced. All 59 temperature-scaling matches (13 files, all in the Yashwardhan Deshmukh SSL folder) are NT-Xent comments. Scope caveat: only .py, .md and .ipynb files were scanned; 83 tracked .txt/.yaml/.tex/.rst files were not. The claim text should say so. |
| R1 | `prasha2025` characterization | `docs/related_work.md` §A | PASS | Fair; neither overclaim nor underclaim. |
| R2 | `agarwal2024` characterization | §C | PASS | Fair. Paper calls itself the first such study for MVE+UDA; the doc does not repeat that. |
| R3 | `swierc2024` characterization | §C | PASS | Fair. |
| R4 | `filipp2024` characterization ("the robustness of NRE/SNPE paper the brief asked for") | §B | PASS | Title and arXiv ID match the brief's topic; DOI resolves (ApJ 989, 226). |
| R5 | `alexander2021` (2112.12121) characterization | §A | PASS | ADDA, AdaMatch, Self-Ensemble all present in the PDF; two simulated domains; accuracy/AUC only. |
| R6 | `tsang2024` characterization | §B | PASS | Fair, slightly understated: section 3.1 runs two train/test shift tests (10 to 1 HST orbits noise; background of 1000 low-mass perturbers), reported as TPR at FPR = 0.1. That is a two-rung shift test for detection. It strengthens the "realism ladder: partly done for other tasks" row and should be mentioned there. |
| R7 | 22 quotes in `docs/related_work.md` checked against the live arXiv API abstracts | live arXiv API, PDF | PASS | 21 of 21 abstract quotes match the live abstract of the paper they are attributed to; the prasha2025 full-text quote matches the PDF text. |
| R8 | Required coverage: 1909.07346, 2008.12731, 2203.00690, 2401.16624, NRE/SNPE robustness, calibration and selective-prediction references | `docs/related_work.md` | PASS | All present, IDs and DOIs resolve to the stated papers. |
| R9 | Required coverage: DA and self-supervised projects inside the DeepLense repo | `docs/related_work.md`, `docs/generated/P1_evidence.md` §4 | UNCLEAR | The Marcos Tidball DA folder is discussed and verified. The self-supervised folders (Yashwardhan Deshmukh, Sreehari Iyer, Susmit Neogi) and the second DA folder (`DeepLense_Gravitational_Lensing_Mriganka_Nath/Lensing_DomainAdaptation`, sim-to-real HSC lens finding) are not discussed by name anywhere in the prose; they appear only as keyword counts. The Susmit Neogi README and the Lens-LeJEPA manuscript both test a frozen encoder across a Model-I/Model-III simulation shift, which is a further precedent for the "accuracy under sim-to-sim shift" row. None of them measures calibration or abstention, so the verdict is unaffected. |
| R10 | Verdict follows from evidence | `docs/novelty_check.md` | PASS | "Gap open but narrow; contribution is the combination and the measurement" is consistent with everything I read. Gate rule: the gap is not taken, so no STOP is needed; three fallback angles are given anyway. |
| R11 | Search limits honest and complete | `docs/novelty_check.md` limits 1-7 | UNCLEAR | Honest overall, but: (a) the GSoC 2026 project pages, the DeepLense publication page and the five web searches leave no stored record, so limit 6 cannot be checked (I could not find the official 2026 project list); (b) limit 4 says the closest papers were read via stored snippets, while `configs/p1_screening.yaml:8` says "read in full" and `docs/learning/P1_explained.md:54` says the closest papers "were also read"; (c) C006's file-type scope is not stated. |
| R12 | Hand-typed numbers (rule 1) | all P1 docs | PASS (minor) | No result numbers are typed by hand. `docs/novelty_check.md:5` says it "contains no counts of its own", but lines 55-56 contain "five" web searches and "nine" GSoC pages. These are process counts, not results; fix the sentence or drop the counts. |
| R13 | Forbidden wording (rules 6, 12) | all P1 docs, email draft | PASS | No "first", "state of the art", "outperforms", "solves", "perfectly", "definitively", "democratizes" used as claims; "first" appears only in instructions not to use it. |
| R14 | `docs/upstream/email_drafts.md` claims | `docs/brief/kickoff.md` | PASS | Background matches the brief; DA folder description matches its README. Brief says the TESS paper is "being submitted"; the draft says "submitted": Srijeet should confirm the status before sending. Not sent. |
| R15 | Process: scripts and configs committed before results | git history, provenance | PASS | All three results carry `git_commit` cbe0154, `git_dirty: false`, entry-point hashes equal to the committed scripts, embedded configs equal to the committed YAML (config SHA-256 recomputed). cbe0154 was committed at 07:23:25 UTC; the first result was written at 07:23:31 UTC. Results committed in 667116a with no later edits. |
| R16 | Screening amendment disclosed | `configs/p1_screening.yaml:13-16`, `docs/decisions.md` D-015 | PASS | Disclosed in both places. Only additions to "related"; no paper was moved out. Note that the commit message of cbe0154 says screening was recorded before the final run; the amendment came after it (disclosed). |
| R17 | Hygiene: commit identities, trailers, AI product names | git log, tracked files | PASS | All commits are bytes06runner except the initial github.com commit (author Srijeet, committer GitHub). No trailers. The only matches for AI product names are references to the file name CLAUDE.md. |

## 3. Missed prior work

My own search: 27 arXiv API queries worded differently from the config (calibrated/calibration + classifier, conformal prediction, out-of-distribution, Bayesian neural network, evidential / MC dropout, sim-to-real / domain gap, subhalo + domain adaptation, trustworthy, covariate shift, uncertainty-aware, title-only searches for robust/reliable/calibrated/uncertainty, and others), plus 6 web searches. **No paper was found that measures calibration, ECE, abstention or OOD behaviour of a dark-matter substructure classifier under distribution shift.** The verdict stands.

Papers that the related-work page should probably add (none is a novelty threat):

- **arXiv:1708.08843**, Perreault Levasseur, Hezaveh and Wechsler 2017, *Uncertainties in Parameters Estimated with Neural Networks: Application to Strong Gravitational Lensing*. The standard early reference for calibrated (coverage-checked) uncertainties of lensing networks. Prasha et al. cite it. It belongs in §C next to `agarwal2024`, and it supports the "must not imply calibration of lensing networks is new" line.
- **arXiv:2403.13881**, CNN with epistemic and aleatoric uncertainty for the substructure power spectrum, applied to 23 real SLACS lenses after training on simulations. A sim-to-real application with per-image uncertainty for a substructure quantity (regression).
- **arXiv:2308.09739**, NRE for subhalo effective density slopes applied to real HST lenses, with careful model evaluation. Relevant to sim-to-real for substructure inference.
- **arXiv:2310.10714**, *Angular complexity in strong lens substructure detection*: lens multipoles cause false-positive substructure detections in HST-like data. Relevant motivation for a lens-complexity rung (not ML).
- Upstream, not on arXiv: the Susmit Neogi physics-informed SSL folder and the Lens-LeJEPA manuscript test across a Model-I to Model-III shift (see R9).

## 4. Defects found

| # | File:line | Scenario | Severity |
|---|---|---|---|
| D1 | `tests/test_p1_docs.py:36` | The quote regex `"([^"\n]{10,})"` skips any quote that spans a line break and any quote of fewer than 4 words, so such quotes are never checked. Example already in the repo: the blockquote in `docs/novelty_check.md:10-11` spans two lines and is not checked. A misquote wrapped across two lines would pass. | medium |
| D2 | `tests/test_p1_docs.py:23-30` | The corpus is the union of every stored abstract and snippet, so a quote attributed to paper X that actually comes from paper Y passes. Attribution is not tested. (I checked all 22 attributions by hand; all are correct today.) Together with D1 this makes D-017's "misquotation impossible to commit unnoticed" (`docs/decisions.md:104`) and the learning-note table row (`docs/learning/P1_explained.md:20`) overclaims. | medium |
| D3 | `configs/p1_fulltext_scan.yaml:24-27,40` vs `paper/refs.bib` | Full-text keys use different years from the bib keys: `alexander2021_2008.12731` is bib `alexander2020`, `alexander2023_2112.12121` is bib `alexander2021`, `alexander2020_1909.07346` is bib `alexander2019`, `wagnercarena2023` is `wagnercarena2022`, `diazrivero2020` is `rivero2019`. A reader who follows `alexander2021` from `docs/related_work.md` to evidence §3 finds the row for the unsupervised paper, not the DA paper. The config cannot be edited (it was used by a result), so the fix is a mapping column in the evidence page or a note in related_work. | medium |
| D4 | `scripts/fulltext_scan.py:71` | The de-hyphenation regex `(\w)- (\w)` also joins real compounds broken at their own hyphen across a line ("risk-/coverage" becomes "riskcoverage", "out-of-/distribution" becomes "out-ofdistribution", "line-of-/sight" becomes "line-ofsight"). The patterns `risk[- ]coverage`, `out[- ]of[- ]distribution`, `line[- ]of[- ]sight`, `temperature-scal` then miss them, producing false zeros for exactly the terms the novelty argument relies on. Observed in extracted text: "Self-/Ensemble" in 2112.12121 becomes "SelfEnsemble". No false zero found in the six closest papers. | low |
| D5 | `scripts/lit_search.py:64-65,96` | An arXiv error feed (malformed query) is skipped silently and recorded with its error `totalResults` and zero returned papers; a transient empty feed (a known arXiv API behaviour under load) is recorded as a genuine zero. Neither is flagged. Three queries (N3, N4, D7) are zero; my live re-run confirmed they are real zeros. | low |
| D6 | `scripts/fulltext_scan.py:39,44-45,103` | Cache path is relative to the working directory; cached PDFs are reused without a check; the URL has no arXiv version, so a re-run after a new version gives different text and a different SHA-256 with no warning. | low |
| D7 | `scripts/make_bib.py:51-67` | Keys depend on the set of screened papers: adding a second paper by the same first author and year renames `alexander2021` to `alexander2021a`/`b`, silently changing what an existing citation means in `paper/main.tex` (the doc test catches missing keys only, not changed meaning). | low |
| D8 | `scripts/verify_bib.py:146-149` | The new colon rule accepts any bib title equal to the part after a colon of the remote title (and the reverse). A short generic bib title ("A review") would match a different paper "X: A review". Titles come from arXiv metadata, so the risk is low today. | low |
| D9 | `scripts/upstream_scan.py:33,87-89` | Only .py/.md/.ipynb are scanned and only HEAD is checked, not the sparse-checkout patterns; an incomplete checkout gives smaller counts without warning (n_files is recorded, so it is visible). C006's text does not state the file-type scope. | low |
| D10 | `docs/novelty_check.md:5,55-56` | Says it "contains no counts of its own" and then gives "five" web searches and "nine" GSoC pages; the GSoC-page reading and the web searches have no stored record. | low |
| D11 | `docs/related_work.md:5` vs line 30 | "Every paper below is in `paper/refs.bib`", but the ML4PS row is explicitly not in refs.bib. Also double quotes are used for non-evidence text (`"temperature scaling"`, `"robustness of NRE/SNPE"`, `"I don't know"`), against the doc's own quote rule. | low |
| D12 | `configs/p1_screening.yaml:8`, `docs/learning/P1_explained.md:54` | Say the closest papers are/were read (in full); `docs/novelty_check.md` limit 4 says they were read via stored snippets. The prose characterizations turned out correct when I read the PDFs, but the wording is inconsistent. | low |
| D13 | `docs/HANDOFF.md` | Still describes P0 (last commit 18355d6); P1 work is not handed off yet. Expected to be fixed at the end-of-session handoff. | low |

No high-severity defect was found.

## 5. Verdict

- **P1 gate: PASS.** A written verdict exists ("No, not as a whole ... the gap is open but narrow"), it is supported by committed, reproducible evidence, and because the gap is not taken no STOP is required; three fallback angles are recorded anyway.
- **Is the novelty verdict itself supported: yes.** Every closest-paper characterization holds up against the PDFs, all checked quotes match the live sources, the counts reproduce exactly, and my independent search found no paper that measures calibration or abstention of substructure classifiers under shift. The caveats: unrecorded web and GSoC-page checks (R11), incomplete prose coverage of the upstream self-supervised and second DA folders (R9), and a few related papers that should be added (section 3).
- Before marking C001-C006 PASS in `docs/claims.md`, the author should fix D1-D3 (or record them as accepted limitations) and add the file-type scope to C006. R9 and R11 are UNCLEAR, not FAIL; neither may be used in the paper until resolved.
