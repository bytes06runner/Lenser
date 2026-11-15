# Novelty check (P1 gate)

Date of search: 2026-11-15. Evidence: [`docs/generated/P1_evidence.md`](generated/P1_evidence.md)
(all counts), [`docs/related_work.md`](related_work.md) (what each paper does, with quotes).
This document contains no result counts of its own; every count lives in the generated page.
Evidence files: `results/p1/lit_search_v3.json`, `results/p1/fulltext_scan_v2.json`,
`results/p1/upstream_scan.json` (v1 files kept as history).

## The question (from the project brief)

> Is "calibration and abstention of DeepLense-style substructure classifiers across a
> controlled realism ladder" already done?

## Verdict

**No, not as a whole, as far as this search can see. The gap is open but narrow.**
Every ingredient has been done separately by someone, so the contribution must be stated
as the *combination* and the *measurement*, never as a new idea or a new method.

Plain version: others have (1) built the classifiers, (2) drawn a calibration plot for
one of them on clean data, (3) shown that accuracy drops when the simulation changes and
that domain adaptation wins accuracy back, and (4) shown that, for *regression* of lens
parameters, domain adaptation also repairs uncertainty under one kind of noise shift. Nobody
we found has measured, for the dark-matter *classification* task, how confidence and
I-don't-know behaviour change step by step as images get more realistic, or whether
the accuracy fixes also repair confidence there.

## Element by element

| Element of our angle | Done before? | Closest evidence | What is still open |
|---|---|---|---|
| 3-class substructure classifier on DeepLense-style simulations | **Yes**, many times | `alexander2019`, `prasha2025`, upstream classification folders | Nothing; we reproduce a baseline (P3) and cite. |
| Calibration of such a classifier | **Partly**: in-distribution only | `prasha2025` shows a reliability diagram on clean test data and lists domain shift as not addressed | Calibration (ECE, NLL, Brier) **under shift** for this task. |
| Accuracy under simulation-to-simulation shift for this task | **Yes** | `alexander2021` and the upstream `Domain_Adaptation_for_DeepLense_Marcos_Tidball` folder (accuracy/AUROC on a harder target set); related representation-transfer settings (Lens-LeJEPA and the upstream physics-informed SSL folder pre-train on Model I and train/evaluate downstream on other models) | Pairs of domains, not a factor-by-factor ladder; no confidence metrics. |
| Controlled realism ladder (PSF/noise → real sources → line-of-sight halos → combined) | **Partly**: for other tasks | `filipp2024` (NRE/NPE population inference, shifted nuisance parameters), `tsang2024` (detection; two single-factor robustness tests: noise and low-mass perturbers), `oriordan2023` (lens multipoles fool detection), `wagnercarena2022`, `hendrycks2019b` (graded severities, generic images), `ciprijanovic2021` (perturbed galaxy images) | A rung-by-rung ladder **for substructure classification**, isolating each realism factor. |
| Abstention / selective prediction / risk-coverage | **Not found in lensing** | Search group N6 returned only an off-topic paper; zero abstention matches in the full-text scan and the upstream scan (evidence §1, §3, §4); methods exist in general ML (`geifman2017`, `pugnana2024`, `heng2025`) | Everything, for this task. |
| Do accuracy fixes also restore honest confidence? | **Partly**: for regression/posteriors | `agarwal2024`, `swierc2024` (DA repairs calibration/coverage of lens-parameter estimates under a noise shift); `ovadia2019` (generic: calibration degrades under shift, ensembles more robust) | Same question for substructure **classification**, several shift types, with temperature scaling, ensembles, augmentation and one DA method compared. |
| Pre-registered tests with paired statistics | **Not found** in the papers read | Keyword scan was not designed for this; claim is weak (see limits) | Can be described as our protocol, not as a novelty claim. |

## What the paper may and may not say (input to P7)

- **Must cite**, as the closest work: `prasha2025`, `alexander2021`, `agarwal2024`,
  `swierc2024`, `filipp2024`, `tsang2024`; for methods `guo2017`, `ovadia2019`,
  `hendrycks2019b`, `geifman2017`, `minderer2021`, `nixon2019`.
- **May say**, after re-running the search before submission: *we are not aware of prior
  work that measures calibration and selective prediction of dark-matter substructure
  classifiers across a controlled realism ladder*, with the search date.
- **Must not say**: *first*, *novel benchmark*, *state of the art*, or imply calibration of
  lensing networks is new (it is standard for lens finding: `holloway2023`, `collaboration2025`;
  and for SBI: `jarugula2026`, `brehmer2019`). CLAUDE.md rule 6 applies.
- The contribution is a **measurement study**: a pre-registered stress test, its numbers,
  and the answer to *do fixes restore honest confidence?* If the answer is boring
  (everything stays calibrated), that is still a result and gets reported (rule 8 spirit).

## Limits of this search (read before trusting the verdict)

1. **Sources:** arXiv API (dated queries), the targeted web searches logged below, the
   DeepLense publication page (deeplense.org/research), the GSoC 2026 DeepLense project pages
   (ml4sci.org/gsoc/2026/proposal_DEEPLENSE1.html to ..._DEEPLENSE9.html; _DEEPLENSE10 did not
   exist), and the DeepLense repo at commit `0f17e80`. The web pages and web-search results
   were **not stored**; they can only be re-checked by visiting them again, and may change.
   The official GSoC 2026 project list was not checked against these pages. **NASA ADS was not queried** (needs a personal API token), so
   journal-only papers without arXiv versions may be missed.
2. **arXiv search is keyword-based.** Papers that use other words (e.g. *reliability*,
   *trustworthy*, *confidence*) without our terms in the abstract could be missed.
3. **Title screening** of the off-topic list was done by the assistant alone. Srijeet should
   skim the off-topic list in the evidence page (it is short) and flag anything wrong.
4. **Full-text scans count words, not ideas.** Zero matches means the words were not found in
   extracted text; tables and figures may not extract. The author read the closest papers
   beyond their abstracts only through their calibration, shift and limitations passages
   (stored snippets) plus Tsang et al. section 3.1; the independent P1 audit then read all six
   closest PDFs in full and judged the characterizations fair (`docs/audits/P1_audit.md`).
   The upstream scan covers only `.py`, `.md` and `.ipynb` files (not PDFs, images or data).
5. **The DeepLense ML4PS workshop papers** were only keyword-scanned, not read in full.
   All matches for *temperature scaling* in them and in the upstream repository are the
   contrastive NT-Xent loss, not calibration (checked by reading every match in context).
6. **Unpublished work:** GSoC 2026 DeepLense projects do not target calibration or abstention
   (project descriptions read on 2026-11-15), but NeurIPS 2026 ML4PS papers and other groups'
   preprints could appear at any time.
7. Web search results are not reproducible by script; the queries are logged below.
8. **Independent cross-check:** the P1 audit ran its own differently worded arXiv queries and
   web searches. It found no paper on calibration or abstention of substructure classifiers
   under shift, and four further related papers (now included via
   `configs/p1_lit_search_v3.yaml`); none changes the verdict.

### Manual web-search log (2026-11-15)

- `calibration expected calibration error dark matter substructure classification strong lensing neural network distribution shift`
- `DeepLense classifier uncertainty out-of-distribution robustness Model II Model III transfer evaluation`
- `selective classification abstention gravitational lensing deep learning risk-coverage`
- `strong lens finding neural network calibrated probabilities reliability diagram Euclid out-of-distribution`
- `"dark matter" substructure classifier "temperature scaling" OR "deep ensembles" lensing images shifted test set PSF noise`

Papers they surfaced that the arXiv queries had missed were added by ID to
`configs/p1_lit_search.yaml` (`known_ids`) before the final run.

## Fallback angles (if a scoop appears before submission)

1. **Fixes vs confidence under domain adaptation only:** narrow the paper to *does DA that
   restores accuracy also restore calibration and selective risk for substructure
   classification?*, using the DeepLense DA setting as the reference point.
2. **Selective prediction for follow-up triage:** frame abstention as choosing which survey
   lenses deserve expensive gravitational-imaging follow-up, and report risk-coverage under shift.
3. **Calibrated substructure regression:** move from the 3-class task to calibrated
   estimates of a substructure parameter (e.g. subhalo abundance), comparing classifier
   confidence with regression coverage, building on `filipp2024` and `agarwal2024`.

## Re-check plan

Before the workshop submission and again before the journal submission: copy
`configs/p1_lit_search.yaml` to a new dated config, add any new terms, run
`scripts/lit_search.py` into a new results file, screen the new hits, and update this verdict.
Ask a mentor whether they know unpublished overlapping work (draft the email in
`docs/upstream/email_drafts.md`; Srijeet sends it).
