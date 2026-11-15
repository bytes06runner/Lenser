# HANDOFF
Updated: 2026-11-15 12:28 IST | Account: A | Phase: P0 (done, awaiting Srijeet's approval to start P1) | Last commit: 18355d6

## Done this session
- P0 scaffold: `src/lenser/` (provenance, results_io, hashing, seal, checkpoint), `scripts/` (verify_bib, make_macros, check_language), Makefile, GitHub Actions CI, CLAUDE.md (14 hard rules incl. upstream read-only and commit identity), docs (decisions D-001..D-013, claims, glossary, later, data_cards template, upstream draft templates, brief copies), Kaggle job template (`launch.py` + `job.py` + `kernel-metadata.json`), MIT license.
- Gate: `make clean-clone-test` passes at `18355d6` (129 passed, 1 network test skipped by design; it passes when enabled). CI on GitHub is green for earlier P0 commits.
- Verification: three independent review rounds. Round 1 (12 FAIL) and round 2 (3 new defects) are fixed; round 3 PASS with no FAIL rows; its 5 low-severity items fixed afterwards with tests (D-013).

## In progress (exact files/functions, what is half-finished)
- Nothing half-finished in code.
- `docs/decisions.md`: every "Srijeet's explanation" field (D-001..D-013) is still `_to fill_` — Srijeet writes these after reading the code.

## Next 3 steps (concrete commands)
1. Srijeet: read `docs/learning/P0_explained.md` and the code, fill the explanation fields in `docs/decisions.md`, then approve P1 (or not).
2. On approval, start P1: create `docs/related_work.md` and `docs/novelty_check.md`; add references only via arXiv/Crossref and check with `make verify-bib-online`.
3. P1 must cover: arXiv:1909.07346, arXiv:2008.12731, arXiv:2203.00690, arXiv:2401.16624, NRE/SNPE robustness to distribution shift in lensing, DeepLense repo's domain-adaptation and self-supervised folders (read-only, record upstream commit), and calibration/selective-prediction references; end with a plain verdict on the gap.

## Open questions for Srijeet
1. Approve P0 and start P1?
2. Kaggle access to the private repo: OK to create a fine-grained GitHub token (read-only Contents on bytes06runner/Lenser only) stored as a Kaggle Secret `GITHUB_TOKEN`? Alternative: make the repo public later, or upload the package as a Kaggle dataset.
3. Install a LaTeX distribution (MacTeX or tectonic) before P7? `make paper` currently skips the PDF.
4. Should every brief copy in `docs/brief/` stay in the repo? They are lightly edited (AI product names replaced).

## Kaggle jobs (name, status, where outputs go)
- None run. Template only (`kaggle/jobs/_template/`). Kaggle CLI not installed on the Mac yet.

## Verification status (last audit file, PASS/FAIL items outstanding)
- Last audit: `docs/audits/P0_audit.md` (round 3, commit `aa927e8`): PASS, no FAIL. Earlier rounds: `P0_audit_round1.md`, `P0_audit_round2.md`.
- UNCLEAR, carried: Kaggle output/input paths, session time limit and git version (≥2.31 needed for `GIT_CONFIG_*`) are unverified until the first smoke job.
- Not audited yet: the five small round-3 fixes in `18355d6` (tests cover them); the P1 audit should glance at them.

## Risks / things the next session must not forget
- Commit identity: `git config user.name bytes06runner` and `user.email cybrobasics@gmail.com` in this repo; no co-author trailers, no AI product names in commits or files (`tests/test_repo_hygiene.py` fails otherwise; only the file name `CLAUDE.md` is allowed).
- Upstream DeepLense is read-only; drafts only in `docs/upstream/`; Srijeet sends everything.
- The links in `docs/brief/overview.md` are unverified (several point to library catalogues and aggregator pages); never cite them without P1 verification.
- Planned for P4: a script comparing local tags with GitHub's and tag dates with result dates (D-005); tags are pushed at once and never moved.
- Accepted limitations: D-003 (`.git/info/exclude`-hidden code), D-005 (tag deletion), D-013 (language check vs arbitrary LaTeX macros), results README (fully faked + committed results files are caught only by review).
- `DATASET_VERSION` in each Kaggle job must include the data's SHA-256.
- No dependency lock file yet; consider `uv lock` when heavy deps arrive in P2/P3.
- Kaggle username: `srijeetbanerjee`. Python 3.11 (check Kaggle's image and lenstronomy/pyHalo support in P2).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && make test
make clean-clone-test
```
