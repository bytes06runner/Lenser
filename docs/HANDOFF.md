# HANDOFF
Updated: 2026-11-15 14:59 IST | Account: A | Phase: P1 (done, awaiting Srijeet's approval to start P2) | Last commit: d0d54c3

## Done this session
- P0 approved by Srijeet; P1 (literature and novelty check) completed.
- Scripted, dated literature evidence: `scripts/lit_search.py` (arXiv API), `scripts/fulltext_scan.py` (PDF keyword counts + SHA-256), `scripts/upstream_scan.py` (DeepLense repo at `0f17e80`, read-only), `scripts/p1_report.py` → `docs/generated/P1_evidence.md`, `scripts/make_bib.py` → `paper/refs.bib` (51 entries at last run; all pass `make verify-bib-online`).
- Documents: `docs/related_work.md` (closest work, verbatim quotes checked against the cited paper by `tests/test_p1_docs.py`), `docs/novelty_check.md` (verdict, limits, fallback angles, re-check plan), claims C001-C006 (PASS), decisions D-014..D-018, glossary P1 terms, `docs/learning/P1_explained.md`, draft EMAIL-001 to ml4-sci@cern.ch (not sent).
- **Verdict:** not done as a whole; gap open but narrow. Must cite prasha2025, alexander2021, agarwal2024, swierc2024, filipp2024, tsang2024; no "first" claims.
- Verification: P1 audit (`docs/audits/P1_audit.md`, PASS, verdict supported, no FAIL rows) → fixes via v2 configs → focused re-check (`docs/audits/P1_recheck.md`, 3 low wording FAILs) → those fixed in `d0d54c3`.

## In progress (exact files/functions, what is half-finished)
- Nothing half-finished in code.
- `docs/decisions.md`: all "Srijeet's explanation" fields (D-001..D-018) still `_to fill_`.

## Next 3 steps (concrete commands)
1. Srijeet: read `docs/novelty_check.md`, skim the off-topic list in `docs/generated/P1_evidence.md` §2, read `docs/learning/P1_explained.md`; approve P2 (or not).
2. On approval, P2: a notebook generating ~10 lensing images with lenstronomy, one setting at a time (`notebooks/P2_lenstronomy_tour.ipynb`); add lenstronomy/pyHalo as a pinned optional extra with a decision entry (check their supported Python versions against 3.11 first).
3. P2: locate DeepLense Model I-IV datasets and DeepLenseSim; verify sizes, classes, image shapes, licenses yourself; write `docs/data_cards.md` with SHA-256 checksums (`lenser.hashing.file_sha256`).

## Open questions for Srijeet
1. Approve P1 and start P2?
2. Send EMAIL-001 (`docs/upstream/email_drafts.md`) now, or after the P3 baseline (draft suggests after P3)?
3. Kaggle access to the private repo: create a read-only fine-grained GitHub token as Kaggle Secret `GITHUB_TOKEN`? (carried from P0)
4. NASA ADS: do you want to create an ADS API token so the novelty re-check and the ML4PS workshop papers can be checked there? (token stays outside the repo)
5. Install LaTeX before P7? (carried from P0)

## Kaggle jobs (name, status, where outputs go)
- None run. Template only (`kaggle/jobs/_template/`).

## Verification status (last audit file, PASS/FAIL items outstanding)
- P0: `docs/audits/P0_audit.md` (round 3) PASS.
- P1: `docs/audits/P1_audit.md` PASS; `docs/audits/P1_recheck.md` → its 3 low FAILs fixed in `d0d54c3` (not re-audited; covered by tests where testable). Accepted low items listed in D-018.
- Last `make clean-clone-test`: 151 passed, 1 skipped (network test).

## Risks / things the next session must not forget
- Commit identity: `bytes06runner <cybrobasics@gmail.com>`; no co-author trailers; no AI product names in commits or files (hygiene test).
- Never edit committed run configs: new search → new dated config (`configs/p1_lit_search_v3.yaml` etc.) and new results file. Re-run the novelty search before any submission (`docs/novelty_check.md`, re-check plan).
- Never edit `docs/generated/` or `paper/refs.bib` by hand; regenerate (`make p1-report`, `scripts/make_bib.py`). Tests fail if stale.
- In `docs/related_work.md` / `docs/novelty_check.md`, double quotes = verbatim evidence only; use italics for emphasis.
- Upstream DeepLense checkout for `upstream_scan.py` lives outside the repo (re-create with the commands in the script's docstring at commit `0f17e80`).
- PDFs for the full-text scan are cached in `data/cache/p1_pdfs/` (gitignored); a fresh clone re-downloads them.
- Overview links in `docs/brief/overview.md` other than those listed as verified in `docs/related_work.md` are still unverified.
- Planned for P4: tag-check script (local vs GitHub tags, tag dates vs result dates).
- Consider candidate extra rung from `oriordan2023` (lens multipoles) when writing the pre-registration in P4.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit]"
make test
make clean-clone-test
```
