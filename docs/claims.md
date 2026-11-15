# Claims register

Every claim that may appear in the paper, README or proposal: what it says, which file
proves it, and what the phase audit concluded. Only **PASS** rows may be used in the paper.
`scripts/check_language.py` reads the last column of this table.

Claim IDs are `C` + three digits, never reused.

| ID | Claim | Evidence | Audit |
|---|---|---|---|
| C001 | As of 2026-11-15, no prior work was found that measures calibration and selective prediction of dark-matter substructure classifiers across a controlled realism ladder (search limits apply). | `docs/novelty_check.md`, `docs/generated/P1_evidence.md`, `results/p1/lit_search_v3.json`, `fulltext_scan_v2.json`, `upstream_scan.json` | PASS |
| C002 | Prasha et al. 2025 report a reliability diagram for a DeepLense 3-class classifier on in-distribution data and list domain shift as not addressed. | `docs/related_work.md` §A, `results/p1/fulltext_scan_v2.json` (prasha2025 snippets) | PASS |
| C003 | Domain adaptation for DeepLense substructure classification has been evaluated with accuracy/AUROC, without calibration metrics (Alexander et al. 2021 and the upstream DA folder at commit 0f17e80). | `docs/related_work.md` §A, `results/p1/upstream_scan.json`, `results/p1/fulltext_scan_v2.json` | PASS |
| C004 | For strong-lens parameter regression, unsupervised domain adaptation improved calibration/coverage of uncertainties under a noise shift (Agarwal et al. 2024; Swierc et al. 2024). | `docs/related_work.md` §C, `results/p1/lit_search_v3.json` abstracts | PASS |
| C005 | NRE/NPE estimators of subhalo populations show significant biases under small distributional shifts (Filipp et al. 2024). | `docs/related_work.md` §B, `results/p1/lit_search_v3.json` abstract | PASS |
| C006 | No calibration-metric, abstention or out-of-distribution terms appear in the `.py`, `.md` and `.ipynb` files of the DeepLense repository at commit 0f17e80 (keyword scan; temperature-scaling matches are the NT-Xent loss). | `results/p1/upstream_scan.json`, `docs/generated/P1_evidence.md` §4 | PASS |
| C007 | On 2026-11-15, every Google Drive download link for the DeepLense Model I-III datasets documented in the DeepLenseSim READMEs (and one Drive folder linked from an ML4SCI/DeepLense README) returned HTTP 404. | `results/p2/source_check.json`, `docs/generated/P2_evidence.md` E1 | PASS |
| C008 | At DeepLenseSim commit a0c0191, `simple_sim_2` (used by the Model II/III scripts) saves model + model, so the computed noise is never added; `set_instrument` has no HST branch although the Model III script requests one. | `results/p2/source_check.json`, `docs/generated/P2_evidence.md` E2, `docs/audits/P2_audit.md` | PASS |
| C009 | At DeepLenseSim commit a0c0191, no random seed is set in the simulation code, the CDM subhalo count is fixed, the mass-function slope in code (−0.9) differs from its docstring (−1.9), and Model IV splits train/val by loop index over one hand-picked list of source galaxies. | `results/p2/source_check.json`, E2, `docs/audits/P2_audit.md` | PASS |
| C010 | The ML4SCI/DeepLense repository had no detectable licence on 2026-11-15 (GitHub API). | `results/p2/source_check.json` E3 | PASS |

Claims C001-C006 are prior-work claims from P1. Audit: `docs/audits/P1_audit.md` (no FAIL
rows; C006's file-type scope and the D1-D3 test/key fixes were made after it, see D-018);
focused re-check: `docs/audits/P1_recheck.md`. C007-C010 are P2 source facts, audited in `docs/audits/P2_audit.md` (re-check: `docs/audits/P2_recheck.md`); hypotheses H1-H5 in `docs/research/P2_findings.md` are deliberately *not* claims. C001 must be re-checked (search re-run)
before any submission; its wording in the paper must follow `docs/novelty_check.md`.
