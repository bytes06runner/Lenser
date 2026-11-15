# P1 focused re-check: fixes after the P1 audit

- Date: 2026-11-15
- Reviewer: independent reviewer sub-agent, P1 focused re-check
- Audited commit: `b3de4d358e4536967869d6ea22e2670c16d5712e` (HEAD of `main`, working tree clean)
- Scope: `git diff 667116a HEAD` only (fixes for audit items D1, D2, D3, the low defects D4-D13,
  rows R9 and R11, the four missed papers, C006 scope). This is not a full re-audit.
  Scratch work is in `/tmp/p1recheck/` (not part of the repo). Nothing in the repo was changed
  except this file.

## Results

| # | Item | Result | Note |
|---|---|---|---|
| 1 | `make clean-clone-test` | PASS | 151 passed, 1 skipped (network test, skipped by design); exit 0. |
| 2 | `scripts/p1_report.py --check`, `scripts/make_bib.py --check` | PASS | Both up to date. |
| 3 | `make verify-bib-online` | PASS | 51 entries, 0 failing. The quotes for the four new papers and for `tsang2024` match the live arXiv abstracts. |
| 4 | D1 (multi-line and short quotes skipped) | PASS | Quotes of 2+ words across line breaks are now checked; blockquotes are checked against the brief. Adversarial edits caught: a misquote wrapped across two lines in a prose paragraph; a 2-word misquote; a real paper quote placed in a blockquote. A correct quote wrapped across lines passes, as it should. Remaining gaps are listed under New defects (curly quotes, quotes over 300 characters, 1-word quotes). |
| 5 | D2 (attribution not tested) | PASS | Each quote must now be in the stored text of a key cited in the same table row or paragraph. Adversarial edit caught: the `filipp2024` quote moved into the `agarwal2024` row. Not caught by design: a wrong quote in a row or paragraph that cites several keys, as long as one of them is the true source. D-017's wording was corrected accordingly. |
| 6 | D3 (full-text keys differ from bib keys) | PASS | `configs/p1_fulltext_scan_v2.yaml` uses the `refs.bib` keys; `test_fulltext_keys_match_bib_entries` enforces it for arXiv sources. Evidence page section 3 row `alexander2021` is now the DA paper (2112.12121). |
| 7 | D4 (line-break hyphens) | PASS | Both readings are scanned and the larger count is kept; unit test added. Minor: a pattern that needs both readings in one paper is undercounted, never zeroed (see New defects). |
| 8 | D5 (silent arXiv errors) | PASS | Error entries and feeds without `totalResults` now raise; test added. A transient empty feed with `totalResults` 0 is still recorded as a genuine zero (not mentioned in D-018). |
| 9 | D6 (cache path, unversioned PDF URL) | UNCLEAR | Not changed and not listed as accepted in D-018. PDF SHA-256 values are still recorded, so drift is detectable. |
| 10 | D7 (bib keys depend on the screened set) | PASS | Recorded as accepted in D-018. |
| 11 | D8 (colon rule in `verify_bib.py`) | UNCLEAR | Not changed and not listed as accepted in D-018. Only retries were added to `verify_bib.py`. |
| 12 | D9 / C006 scope (file types scanned) | PASS | C006 in `docs/claims.md:16` now says `.py`, `.md` and `.ipynb`; also stated in `docs/novelty_check.md:73` and the evidence page section 4. |
| 13 | D10 (counts in novelty check) | PASS | "five"/"nine" removed; sentence now says "no result counts"; web pages declared not stored. |
| 14 | D11 (refs.bib sentence, non-evidence double quotes) | FAIL (low) | Double quotes for emphasis are now italics. But `docs/related_work.md:6` still says every paper below is in `paper/refs.bib`, while the ML4PS/manuscript row (line 34) is explicitly not citable and not in `refs.bib`. |
| 15 | D12 (reading-depth wording) | PASS | `configs/p1_screening.yaml` and `docs/novelty_check.md` limit 4 now agree. `docs/learning/P1_explained.md:54` still says the closest papers "were also read"; that is now true via the audit, so acceptable. |
| 16 | D13 (HANDOFF still P0) | UNCLEAR | `docs/HANDOFF.md` still describes P0 at `18355d6`. `docs/decisions.md:111` says the not-re-audited status is in `docs/HANDOFF.md`, but it is not there yet. Expected to be fixed at session end. |
| 17 | R9 (upstream DA and SSL folders named) | FAIL (low) | All four folders are now named in `docs/related_work.md:33`, and the descriptions of the Deshmukh, Iyer and Nath folders match their READMEs at `0f17e80`. But the Susmit Neogi entry says a cross-model evaluation "is not clearly described" in the README; the README (line 95) explicitly notes a domain shift between Model-I pretraining and Model-III testing with a frozen encoder. This is the exact point the audit raised. Underclaim of prior work; verdict unaffected. |
| 18 | R11 (search limits) | PASS | (a) unstored web pages and GSoC pages now declared, with the page URLs; the official GSoC list is declared unchecked; (b) reading depth now consistent; (c) file-type scope stated. Limit 8 records the audit cross-check. |
| 19 | Four missed papers | PASS | 1708.08843, 2403.13881, 2308.09739, 2310.10714 added via `configs/p1_lit_search_v2.yaml` known IDs (no missing IDs), screened "related" in amendment 2, in `refs.bib` as `levasseur2017`, `fagin2024`, `zhang2023`, `oriordan2023`, verified online. Quotes match the live abstracts; characterizations are fair. Minor: the `oriordan2023` row does not say the study is not ML (classical lens modelling). |
| 20 | `tsang2024` row | PASS | Section 3.1 of the PDF (same SHA-256 as stored): noise test 10 to 1 HST orbits drops TPR, retraining partly recovers it; perturber background gives only a slight drop and was not retrained. The row's "partly recovers after retraining" applies only to the noise test; wording could be clearer. "Closest precedent" is a judgement, not a novelty claim. |
| 21 | Lens-LeJEPA statements | FAIL (low) | `docs/related_work.md:34` and `docs/novelty_check.md:34` present Lens-LeJEPA as accuracy under a Model I to Model II/III shift. In the manuscript (same SHA-256 as stored) only the self-supervised pretraining uses Model I; the downstream adapters are trained with labels on Model II/III and tested there (label budgets 100 to full). So it is an encoder-transfer result, not a classifier evaluated on a shifted test set. Overstates the precedent (the conservative direction for novelty); verdict unaffected. |
| 22 | v2 process: configs committed before results | PASS | Both v2 results carry `git_commit` 9d7b788 (which adds both v2 configs and the fixed scripts), `git_dirty: false`, entry-point SHA-256 equal to the scripts at 9d7b788 and HEAD, config SHA-256 equal to the canonical hash of the committed YAML, embedded config equal to the YAML. Results were created 09:09:00 and 09:12:52 UTC; 9d7b788 is 09:09:00 UTC. Results committed in b3de4d3. |
| 23 | v1 files unchanged since 667116a | PASS | `results/p1/lit_search.json`, `fulltext_scan.json`, `upstream_scan.json` and their configs have no diff. v2 search = v1 plus exactly the four new IDs (160 to 164 unique papers). |
| 24 | Hygiene | PASS | 9d7b788 and b3de4d3 authored and committed by bytes06runner <cybrobasics@gmail.com>; only the initial github.com commit differs. No trailers or "generated with" lines; no AI product names in tracked files apart from references to the file name CLAUDE.md. |

## New defects

| File:line | Scenario | Severity |
|---|---|---|
| `tests/test_p1_docs.py:81` | Quotes are found only between straight double quotes. A misquote written with curly double quotes (as many editors insert automatically) is not checked at all, neither for being verbatim nor for the 15-word limit. Tested: it passes. | low |
| `tests/test_p1_docs.py:81` | The `{3,300}` limit means a quote longer than 300 characters is not detected, so it escapes the 15-word check and the verbatim check. Tested: an 80-word quote passes. 1-word quotes are also unchecked. | low |
| `tests/test_p1_docs.py:93,104` | In a row or paragraph that cites several keys (for example the `hughes2024`, `vernardos2020`, `campbell2026` row), a quote passes if it is in any of them; attribution within such a row is not tested. | low |
| `scripts/fulltext_scan.py:87` | Each pattern keeps whichever hyphen reading gives more matches; if one paper has one hit that needs the joined reading and another that needs the hyphen kept, the count is low by one. Never a false zero. | low |
| `docs/claims.md:18-20` | The sentence "Claims C001-C006 are prior-work claims" now appears twice (an old line was left behind). | low |
| `docs/decisions.md:111` | Points to `docs/HANDOFF.md` for the re-audit status; HANDOFF still describes P0. | low |
| `docs/related_work.md:33` | Neogi README misdescribed (see row 17). | low |
| `docs/related_work.md:34`, `docs/novelty_check.md:34` | Lens-LeJEPA overstated as a shift test of a classifier (see row 21). | low |

No high- or medium-severity defect found.

## Verdict

FAIL rows remain: three, all low severity and all wording in documents (D11 refs.bib sentence,
R9 Neogi description, Lens-LeJEPA description). D1, D2, D3, C006 scope, R11 and the four
missed papers are fixed correctly, and the v2 process is clean. None of the remaining items
changes the novelty verdict or the P1 gate. They should be corrected before C001-C006 are
used in the paper.
