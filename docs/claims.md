# Claims register

Every claim that may appear in the paper, README or proposal: what it says, which file
proves it, and what the phase audit concluded. Only **PASS** rows may be used in the paper.
`scripts/check_language.py` reads the last column of this table.

Claim IDs are `C` + three digits, never reused.

| ID | Claim | Evidence | Audit |
|---|---|---|---|
| C001 | As of 2026-11-15, no prior work was found that measures calibration and selective prediction of dark-matter substructure classifiers across a controlled realism ladder (search limits apply). | `docs/novelty_check.md`, `docs/generated/P1_evidence.md`, `results/p1/lit_search_v2.json`, `fulltext_scan_v2.json`, `upstream_scan.json` | PASS |
| C002 | Prasha et al. 2025 report a reliability diagram for a DeepLense 3-class classifier on in-distribution data and list domain shift as not addressed. | `docs/related_work.md` §A, `results/p1/fulltext_scan_v2.json` (prasha2025 snippets) | PASS |
| C003 | Domain adaptation for DeepLense substructure classification has been evaluated with accuracy/AUROC, without calibration metrics (Alexander et al. 2021 and the upstream DA folder at commit 0f17e80). | `docs/related_work.md` §A, `results/p1/upstream_scan.json`, `results/p1/fulltext_scan_v2.json` | PASS |
| C004 | For strong-lens parameter regression, unsupervised domain adaptation improved calibration/coverage of uncertainties under a noise shift (Agarwal et al. 2024; Swierc et al. 2024). | `docs/related_work.md` §C, `results/p1/lit_search_v2.json` abstracts | PASS |
| C005 | NRE/NPE estimators of subhalo populations show significant biases under small distributional shifts (Filipp et al. 2024). | `docs/related_work.md` §B, `results/p1/lit_search_v2.json` abstract | PASS |
| C006 | No calibration-metric, abstention or out-of-distribution terms appear in the `.py`, `.md` and `.ipynb` files of the DeepLense repository at commit 0f17e80 (keyword scan; temperature-scaling matches are the NT-Xent loss). | `results/p1/upstream_scan.json`, `docs/generated/P1_evidence.md` §4 | PASS |

Claims C001-C006 are prior-work claims from P1. Audit: `docs/audits/P1_audit.md` (no FAIL
rows; C006's file-type scope and the D1-D3 test/key fixes were made after it, see D-018);
focused re-check: `docs/audits/P1_recheck.md`. C001 must be re-checked (search re-run)
before any submission; its wording in the paper must follow `docs/novelty_check.md`.
