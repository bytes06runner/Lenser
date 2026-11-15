# Decision log

One entry per design choice. Each entry says what was decided, why, what else was
considered, and leaves space for **Srijeet's own explanation** (the brief's rule: if you
cannot explain it, it is not done). Never delete an entry; supersede it with a new one.

Format: `D-NNN | date | phase | title`, then Decision / Why / Alternatives / Srijeet's explanation.

---

### D-001 | 2026-11-15 | P0 | Python 3.11, uv, hatchling
- **Decision:** pin `requires-python = ">=3.11,<3.13"`; local venv built with `uv`; package built with hatchling from `src/lenser/`.
- **Why:** 3.11 is the safest match for Kaggle's image and for lenstronomy/pyHalo; uv is already installed and makes a venv in seconds; the `src/` layout stops tests from accidentally importing uninstalled code.
- **Alternatives:** 3.12 (newer, more risk a lensing dependency lags); conda (heavier, not installed).
- **Srijeet's explanation:** _to fill_

### D-002 | 2026-11-15 | P0 | Minimal core dependencies
- **Decision:** P0 depends only on numpy and pyyaml (+ pytest for dev). torch, lenstronomy, pyHalo are added in P2/P3 with their own entries.
- **Why:** every dependency is something to explain and a thing that can break CI; add only when needed.
- **Srijeet's explanation:** _to fill_

### D-003 | 2026-11-15 | P0 | Provenance stamp and the results writer
- **Decision:** `lenser.provenance.collect()` records commit, dirty flag, seed, full config + its SHA-256, dataset version, Python and package versions, UTC time. `lenser.results_io.write_results()` is the only way to write results; it refuses a dirty git tree unless `allow_dirty=True`, writes atomically, and rejects NaN.
- **Why:** rules 1 and 7. A result from uncommitted code cannot be reproduced, so it must never reach the paper; `make_macros.py` refuses dirty results a second time.
- **Detail:** untracked files do not count as dirty (the new results file itself is untracked when written). On Kaggle there is no editable checkout, so the job exports `LENSER_GIT_COMMIT` = the pinned commit.
- **Srijeet's explanation:** _to fill_

### D-004 | 2026-11-15 | P0 | Leakage check by content hash (exact duplicates only)
- **Decision:** `lenser.hashing.array_sha256` fingerprints dtype + shape + values; `assert_disjoint` fails if any two splits share a fingerprint or an ID.
- **Why:** rule 4. **Limitation:** catches exact duplicates only. Near-duplicates are prevented by construction (disjoint seeds and source galaxy IDs, also checked with `assert_disjoint` on the ID lists). A near-duplicate check (e.g. perceptual hash) can be added in P2 if the data needs it.
- **Srijeet's explanation:** _to fill_

### D-005 | 2026-11-15 | P0 | Seal mechanism: tags + manifest read from the tag
- **Decision:** sealed sets carry `SEAL.json` (file hashes). `open_sealed_set()` requires tag `prereg-v1`, then tag `models-frozen-v1` that descends from it, then HEAD descends from the freeze tag; model hashes are read from `models/FROZEN_MANIFEST.json` **as stored at the tag** and compared with files on disk.
- **Why:** rules 2-3. Reading the manifest from the tag (not the working tree) means editing the manifest after the freeze cannot sneak a retrained model past the check (tested).
- **Limitation:** git tags can be deleted and re-created locally. Defence: tags are pushed to GitHub, and the audit checks tag dates against result commit dates.
- **Srijeet's explanation:** _to fill_

### D-006 | 2026-11-15 | P0 | Bibliography check: arXiv + Crossref, no ADS
- **Decision:** `scripts/verify_bib.py` requires an arXiv ID or DOI on every entry; `--online` resolves them and compares titles.
- **Why:** rule 5. NASA ADS needs a personal API token; arXiv and Crossref are open. If an ADS check is wanted later, add it with a token kept outside the repo.
- **Srijeet's explanation:** _to fill_

### D-007 | 2026-11-15 | P0 | Language check with claim markers
- **Decision:** `scripts/check_language.py` fails on rule-12 phrases, and allows rule-6 phrases ("outperforms", "state of the art", "the first", ...) only with a `% claim:Cxxx` marker whose row in `docs/claims.md` is PASS.
- **Why:** turns two wording rules into something CI can check. Scans `paper/` and `README.md` only (CLAUDE.md and the brief necessarily contain the words).
- **Srijeet's explanation:** _to fill_

### D-008 | 2026-11-15 | P0 | Kaggle job template
- **Decision:** `kaggle/jobs/_template/` = `kernel-metadata.json` + `run.py`. The job clones the private repo with a read-only `GITHUB_TOKEN` Kaggle Secret, checks out the full pinned commit, installs, restores checkpoints from an attached previous run, runs pending chunks, stops before 11 h, then writes one results JSON. `--local` mode runs the same code on the Mac for tests.
- **Why:** rule 9: pinned commit = reproducible; chunks = resumable when Kaggle kills a session.
- **Open:** a private repo needs that token (see HANDOFF open questions).
- **Srijeet's explanation:** _to fill_

### D-009 | 2026-11-15 | P0 | Commit identity and attribution guard
- **Decision:** all commits as `bytes06runner <cybrobasics@gmail.com>`; no co-author trailers or AI-tool names; `tests/test_repo_hygiene.py` scans tracked files and the commit log.
- **Why:** Srijeet's instruction: the repo's contributor list must show only Srijeet.
- **Srijeet's explanation:** _to fill_

### D-010 | 2026-11-15 | P0 | Paper build without LaTeX
- **Decision:** `make paper` always runs macros, language check and bib format check; it builds the PDF only if `latexmk` exists (it does not on the Mac today).
- **Why:** the checks matter from day one; the PDF matters from P7. Install a TeX distribution before P7.
- **Srijeet's explanation:** _to fill_
