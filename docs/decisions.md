# Decision log

One entry per design choice. Each entry says what was decided, why, what else was
considered, and leaves space for **Srijeet's own explanation** (the brief's rule: if you
cannot explain it, it is not done). Never delete an entry; supersede it with a new one.

Format: `D-NNN | date | phase | title`, then Decision / Why / Alternatives / Srijeet's explanation.

---

### D-001 | 2026-11-15 | P0 | Python 3.11, uv, hatchling
- **Decision:** pin `requires-python = ">=3.11,<3.13"`; local venv built with `uv`; package built with hatchling from `src/lenser/`.
- **Why:** 3.11 is a conservative choice that older scientific packages usually support (not yet checked: the Python version of Kaggle's current image and the versions lenstronomy/pyHalo declare; check both in P2 before installing them); uv is already installed and makes a venv in seconds; the `src/` layout stops tests from accidentally importing uninstalled code.
- **Alternatives:** 3.12 (newer, more risk a lensing dependency lags); conda (heavier, not installed).
- **Srijeet's explanation:** _to fill_

### D-002 | 2026-11-15 | P0 | Minimal core dependencies
- **Decision:** P0 depends only on numpy and pyyaml (+ pytest for dev). torch, lenstronomy, pyHalo are added in P2/P3 with their own entries.
- **Why:** every dependency is something to explain and a thing that can break CI; add only when needed.
- **Srijeet's explanation:** _to fill_

### D-003 | 2026-11-15 | P0 | Provenance stamp and the results writer
- **Decision:** `lenser.provenance.collect()` records commit, dirty flag, seed, full config + its SHA-256, dataset version, Python and package versions, UTC time. `lenser.results_io.write_results()` is the only way to write results; it refuses a dirty git tree unless `allow_dirty=True`, writes atomically, and rejects NaN.
- **Why:** rules 1 and 7. A result from uncommitted code cannot be reproduced, so it must never reach the paper; `make_macros.py` refuses dirty results a second time.
- **Detail (revised after the P0 audit, see D-011):** "dirty" = edited tracked files, OR untracked files in code folders (`src/ scripts/ kaggle/ configs/ notebooks/`), OR an untracked/edited entry-point script (recorded with its SHA-256). Untracked files elsewhere, such as the new results file, do not count. There is no environment-variable override: Kaggle jobs run from a real git checkout, so the commit is always read from git.
- **Known limitations (accepted):** untracked code hidden by `.git/info/exclude` or by a `.gitignore` pattern (e.g. `build/`) is not counted as dirty; an untracked script could name a committed script as its `entry_point`. Both need deliberate misuse; the audit re-runs scripts from a clean clone, which would expose them.
- **Srijeet's explanation:** _to fill_

### D-004 | 2026-11-15 | P0 | Leakage check by content hash (exact duplicates only)
- **Decision:** `lenser.hashing.array_sha256` fingerprints dtype + shape + values; `assert_disjoint` fails if any two splits share a fingerprint or an ID.
- **Why:** rule 4. **Limitation:** catches exact duplicates only. Near-duplicates are prevented by construction (disjoint seeds and source galaxy IDs, also checked with `assert_disjoint` on the ID lists). A near-duplicate check (e.g. perceptual hash) can be added in P2 if the data needs it.
- **Srijeet's explanation:** _to fill_

### D-005 | 2026-11-15 | P0 | Seal mechanism: tags + manifest read from the tag
- **Decision (revised after the P0 audit):** sealed sets carry a committed `SEAL.json` (file hashes; data files stay out of git). `open_sealed_set()` requires tag `prereg-v1`, then tag `models-frozen-v1` on a **strictly later** commit that descends from it, then HEAD descending from the freeze tag; model hashes come from `models/FROZEN_MANIFEST.json` **as stored at the freeze tag** (paths must stay inside `models/`); set files must match `SEAL.json`, and `SEAL.json` must match **its copy at `prereg-v1`**. Models are loaded only through `frozen_model_path()`, which re-hashes the file. `.DS_Store` files are ignored inside sealed folders.
- **Why:** rules 2-3. Reading manifest and seal from tags (not the working tree) means editing them afterwards cannot sneak a retrained model or a re-sealed, tampered test set past the check (both tested).
- **Limitation:** someone can still delete and re-create a tag (`git tag -f`), or tamper with data, re-seal and commit before the tag. Defence: tags are pushed to GitHub at once and never moved (CLAUDE.md rule 3); a check comparing local tags with GitHub's and tag dates with result dates is planned for P4 (`docs/HANDOFF.md`).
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
- **Decision (revised after the P0 audit):** `kaggle/jobs/_template/` = `kernel-metadata.json` + `launch.py` + `job.py`. `launch.py` (pushed to Kaggle) clones into `/tmp/Lenser` with a read-only `GITHUB_TOKEN` Kaggle Secret sent as an HTTP header, checks out the full pinned commit, installs, and runs `job.py` **from that checkout**. `job.py` restores matching checkpoints from an attached previous run, runs pending chunks, stops before `MAX_SECONDS`, then writes `results.json`. The same `job.py` runs locally for tests.
- **Why:** rule 9: pinned commit = reproducible (and the job code is guaranteed to be the pinned code); chunks = resumable when Kaggle kills a session; chunks carry a stamp (config hash, seed, commit, uncommitted-edits fingerprint, dataset version) so stale or dirty-code chunks are never mixed into a clean result; the token is passed through git's `GIT_CONFIG_*` environment variables, so it is not in any saved file, URL, command line or error message, and `results/kaggle/**/*.log` is gitignored as a second guard.
- **Open:** a private repo needs that token (HANDOFF open question 2). Kaggle paths and time limit are unverified until the first smoke job (`kaggle/jobs/README.md`).
- **Srijeet's explanation:** _to fill_

### D-009 | 2026-11-15 | P0 | Commit identity and attribution guard
- **Decision:** all commits as `bytes06runner <cybrobasics@gmail.com>`; no co-author trailers or AI-tool names; `tests/test_repo_hygiene.py` scans tracked files and the commit log.
- **Why:** Srijeet's instruction: the repo's contributor list must show only Srijeet.
- **Srijeet's explanation:** _to fill_

### D-010 | 2026-11-15 | P0 | Paper build without LaTeX
- **Decision:** `make paper` always runs macros, language check and bib format check; it builds the PDF only if `latexmk` exists (it does not on the Mac today).
- **Why:** the checks matter from day one; the PDF matters from P7. Install a TeX distribution before P7.
- **Srijeet's explanation:** _to fill_

### D-011 | 2026-11-15 | P0 | Fixes from the first P0 audit
- **Decision:** the independent audit (`docs/audits/P0_audit_round1.md`, run on commit `7e564bc`) found 12 FAIL rows. All were fixed rather than accepted:
  seal anchored in git (committed `SEAL.json`, compared with the copy at `prereg-v1`); untracked code and uncommitted entry scripts count as dirty; the `LENSER_GIT_COMMIT` override was removed; `make_macros` requires committed, unedited results files whose commit is an ancestor of HEAD, and provenance values are type-checked; Kaggle chunks are stamped and stale ones refused; job code runs from the pinned checkout; the token is no longer saved anywhere; the brief copy's leftover product name was replaced and the hygiene test now checks commit identity and catches it; stale docs were corrected.
  Also fixed: strict prereg-before-freeze order, manifest paths restricted to `models/`, `.DS_Store` ignored in seals, stricter bibliography title match plus first-author check, line-break-proof language check, LaTeX escaping of `{ } ^ ~`, and the test that changed the working directory.
- **Why:** rule 8 / verification protocol: FAIL items are fixed and the audit re-run before asking for approval.
- **Srijeet's explanation:** _to fill_

### D-012 | 2026-11-15 | P0 | Fixes from the second P0 audit
- **Decision:** round 2 (`docs/audits/P0_audit_round2.md`, commit `bf23c0b`) confirmed the round-1 FAILs fixed and found three new defects, all fixed: (1) checkpoint stamps now include a fingerprint of uncommitted edits and the dataset version, so chunks from dirty code are not reused after reverting; (2) the Kaggle launcher passes the token via `GIT_CONFIG_*` environment variables and never prints the clone command, so a failed clone cannot leak it into the run log; (3) the seal addresses tags by their full name `refs/tags/<name>` (after round 3: looked up exactly with `git show-ref --verify`), so a same-named branch or ref cannot shadow them. Also: the language check sees through LaTeX `~` and `\-`; doc slips corrected.
- **Accepted (documented, not fixed):** see the limitations in D-003 and D-005; the Kaggle paths and time limit stay unverified until the first smoke job.
- **Srijeet's explanation:** _to fill_

### D-013 | 2026-11-15 | P0 | Low-severity fixes after the round-3 audit
- **Decision:** round 3 (`docs/audits/P0_audit.md`, commit `aa927e8`) passed with no FAIL rows and listed five low defects. Fixed after that audit, each with a test: exact tag lookup via `git show-ref --verify`; `worktree_fingerprint` handles odd file names and dangling symlinks; language check also catches `out-performs`, `state\ of\ the\ art`, `out{}performs`; stale stamp wording; `DATASET_VERSION` must carry the data checksum (documented in `job.py` and `kaggle/jobs/README.md`).
- **Not audited yet:** these five small changes were made after round 3. The next phase's audit covers them.
- **Still accepted:** the language check cannot see through arbitrary LaTeX macros (e.g. `\emph{out}performs`) or comment-split lines; human review of the paper remains necessary.
- **Srijeet's explanation:** _to fill_

### D-014 | 2026-11-15 | P1 | Literature search as scripts with dated results
- **Decision:** the search is `scripts/lit_search.py` (arXiv API, queries in `configs/p1_lit_search.yaml`, 3 s pause per request), `scripts/fulltext_scan.py` (PDF keyword counts with per-file SHA-256; PDFs cached in gitignored `data/cache/p1_pdfs/`) and `scripts/upstream_scan.py` (DeepLense repo at a pinned commit, checkout kept outside this repo). `scripts/p1_report.py` writes every count to `docs/generated/P1_evidence.md`; a test fails if that page is stale.
- **Why:** rule 1 (counts in docs come from scripts) and reproducibility of a novelty claim. Web searches cannot be scripted reproducibly, so their queries are logged in `docs/novelty_check.md` and any papers they surfaced were added by ID to the scripted search.
- **Not done:** NASA ADS (needs a token); see the limits section of `docs/novelty_check.md`.
- **New dependency:** `pypdf` as optional extra `[lit]`, only for `fulltext_scan.py`; CI does not need it.
- **Srijeet's explanation:** _to fill_

### D-015 | 2026-11-15 | P1 | Screening and its one amendment
- **Decision:** screening categories are recorded in `configs/p1_screening.yaml`; unlisted hits are "off-topic on title screen" and listed by title in the evidence page. After the final run, the off-topic list was re-read in full and four papers were moved to "related" after reading their abstracts; the amendment is written in the config header.
- **Why:** screening is judgement; recording it (and its change) lets a reviewer disagree with specific decisions.
- **Srijeet's explanation:** _to fill_

### D-016 | 2026-11-15 | P1 | Bibliography generated from arXiv metadata
- **Decision:** `scripts/make_bib.py` builds `paper/refs.bib` from the committed arXiv metadata of screened papers (keys `surnameYEAR[a|b]`); a test fails if it is stale. `verify_bib.py --online` now also accepts compound surnames (whole-word suffix, e.g. "Diaz Rivero" vs "Rivero") and journal titles that drop a lead-in before a colon; bare substrings still fail. The online check pauses 3 s between entries.
- **Why:** rule 5 with no hand-typed entries. The two relaxations were driven by three real mismatches between arXiv and Crossref records (all genuinely the same papers), and are covered by tests that also keep the round-2 "Dark Matter"-substring attack failing.
- **Limit:** workshop papers without arXiv ID or DOI (DeepLense ML4PS papers) cannot be cited until found on ADS.
- **Srijeet's explanation:** _to fill_

### D-017 | 2026-11-15 | P1 | Quotes are checked by a test
- **Decision:** in `docs/related_work.md` and `docs/novelty_check.md`, double quotes are reserved for evidence. `tests/test_p1_docs.py` checks each quote (4+ words) appears verbatim in a stored abstract or full-text snippet, is under 15 words, and that every cited key exists in `refs.bib`. Emphasis uses italics instead.
- **Why:** rule 5 requires quoted evidence; the test catches quotes that are not verbatim in a stored source. The 15-word limit keeps quotes as short evidence, not reproduction.
- **Revised after the P1 audit (D-018):** the first version missed quotes split across lines, quotes under 4 words, and did not check that a quote comes from the paper it is credited to.
- **Srijeet's explanation:** _to fill_

### D-018 | 2026-11-15 | P1 | Fixes from the P1 audit
- **Decision:** the P1 audit (`docs/audits/P1_audit.md`, commit `667116a`) passed the gate and supported the verdict, with no FAIL rows. Its medium findings were fixed rather than accepted: (D1, D2) `tests/test_p1_docs.py` now checks quotes of 2+ words, also across line breaks, against the stored text of the paper cited in the same table row or paragraph, and blockquotes against the project brief; (D3) full-text keys now equal the `refs.bib` keys, enforced by a test. Also: `fulltext_scan.py` counts both readings of line-break hyphens; `lit_search.py` fails on arXiv error responses; `verify_bib.py` retries network calls and reports a final network failure instead of crashing; four papers the audit found were added through a v2 search config; the reading depth, unstored web sources and the upstream file-type scope are now stated.
- **Versioning:** committed configs are never edited, so the fixes created `configs/p1_lit_search_v2.yaml` (same queries + four IDs) and `configs/p1_fulltext_scan_v2.yaml` (renamed keys + four papers); results in `results/p1/*_v2.json`. v1 files stay as history.
- **Re-check:** `docs/audits/P1_recheck.md` (commit `b3de4d3`) confirmed D1-D3, R11, C006 and the v2 process; its three low wording FAILs (Susmit Neogi README, Lens-LeJEPA setting, refs.bib sentence) and the test gaps below were fixed afterwards.
- **Also fixed after the re-check:** the quote test now also reads curly double quotes, has no length cap and checks 1-word quotes.
- **Accepted (low):** in a row citing several keys, a quote passes if it is in any of them (rows are kept to one quoted paper where possible); `fulltext_scan.py` can undercount by one when a single paper needs both hyphen readings (never a false zero); audit D6 (PDF cache is reused without re-checking, and arXiv PDFs are fetched without a version, so a re-run after a new arXiv version can give a different SHA-256 with no warning: the stored SHA-256 is what identifies the text we scanned); audit D8 (the colon rule in `verify_bib.py` could let a short generic bib title such as *A review* match a different paper; titles come from arXiv metadata, so the risk is low).
- **Accepted (low):** bib keys can change if a new paper with the same first author and year is screened in (keys are regenerated and checked by tests, but old references to a key would need updating).
- **Srijeet's explanation:** _to fill_

### D-019 | 2026-11-15 | P2 | P2 started (Account B); research first
- **Decision:** P2 started on Srijeet's instruction in the Account B session of 2026-11-15, after a wide research pass. The instruction was given in chat, not as a separate "P1 approved" message; quoted: *"try to improve our work, improve the scientific knowledge, the mathematical intuition, and everything. And yeah, work."* If that was not meant as P1 approval, nothing done here is irreversible: it is research notes, a learning notebook and a source-check script.
- **What the research changed:** the official Model I-III links are dead, and the simulator's code differs from its READMEs in ways that matter for our study (`docs/research/P2_findings.md`).
- **Srijeet's explanation:** _to fill_

### D-020 | 2026-11-15 | P2 | `sim` extra: lenstronomy pinned exactly
- **Decision:** new optional extra `sim` = `lenstronomy==1.14.3`, astropy, scipy, matplotlib, and nbformat/nbclient/ipykernel (to execute the notebook headless). CI still installs only `[dev]`; tests that need astropy use `pytest.importorskip`.
- **Why:** image pixels depend on lenstronomy's numerics, so its version is part of the data's identity (rule 7); an exact pin means a version bump is a deliberate decision. 1.14.3 is the current release and lists Python 3.11-3.13 (PyPI metadata, checked 2026-11-15). DeepLenseSim pins 1.9.2, which predates renamed arguments its code uses, so its pin cannot simply be copied.
- **Alternatives:** lenstronomy 1.9.2 (matches DeepLenseSim, but old and needs old dependencies); deeplenstronomy (another simulation wrapper; extra layer to explain).
- **Not yet:** pyHalo (needed for line-of-sight halos, rung R3) is added when that rung is built, with its own entry.
- **Srijeet's explanation:** _to fill_

### D-021 | 2026-11-15 | P2 | Data strategy (PROPOSED; needs Srijeet's choice)
- **Situation:** every documented Model I-III download link returns 404 (`docs/generated/P2_evidence.md` E1). Copies exist only as third-party Kaggle uploads with no licence or provenance. The code that made Models II and III, as committed, adds no noise (H1), and the Model III data was made with code that is not in the repository.
- **Proposal:** (1) primary data from our own seeded simulator that reproduces DeepLenseSim Model I by default and exposes each realism factor and each documented quirk as a switch; (2) optionally, one Kaggle mirror of the GSoC Common Test I data, downloaded once with Srijeet's OK, checksummed, used only for the P3 comparison with published numbers; (3) EMAIL-002 to ML4SCI asking for current links and the generating code version.
- **Proposed P2 gate amendment:** for Model I-III, *availability documented (links dead) + the chosen substitute checksummed* replaces *official files checksummed*. Srijeet decides; until then the original gate stands.
- **Why:** rules 4 and 7 need seeds and disjoint splits, which the official data cannot provide (no seed is set anywhere in DeepLenseSim). A factor-by-factor ladder needs a simulator we control anyway.
- **Cost:** CPU simulation (no GPU). A committed timing run will precede any Kaggle estimate (rule 9).
- **Srijeet's explanation:** _to fill_

### D-022 | 2026-11-15 | P2 | Source check as a script, plus a generated evidence page
- **Decision:** `scripts/p2_source_check.py` (config `configs/p2_source_check.yaml`) records link status, DeepLenseSim file hashes and code patterns at a pinned commit, repository licences, the Einstein-radius comparison and a seeded mass-function draw. `scripts/p2_report.py` renders `docs/generated/P2_evidence.md`; a test fails if that page is stale.
- **Why:** rule 1. The findings in `docs/research/P2_findings.md` point to evidence sections instead of typing numbers, and anyone can re-run the check (links may change).
- **Bug caught while writing it:** PyYAML (YAML 1.1) reads `1.0e12` as a *string*. The config uses `1.0e+12`; the script casts to float anyway, and a test guards both.
- **Limits:** the pattern checks are static code reading (the simulator was not run); a pattern's line number can move if upstream changes, which is why the commit is pinned.
- **Srijeet's explanation:** _to fill_

### D-023 | 2026-11-15 | P2 | Learning notebook is not evidence
- **Decision:** `notebooks/P2_lenstronomy_tour.ipynb` is committed *with outputs* so it can be read without running it. Its printed numbers are illustrations, not results: none may be copied into docs or the paper (rule 1). It is seeded and re-executable (`nbclient`).
- **Why:** the brief asks for a notebook of about 10 images changing one setting at a time. Saved outputs make the GitHub view useful.
- **Srijeet's explanation:** _to fill_

### D-024 | 2026-11-15 | P2 | Data strategy chosen: own seeded simulator + one Kaggle copy (resolves D-021)
- **Decision (Srijeet, 2026-11-15, chat: "Simulator + Kaggle copy"):** primary data come from `lenser.sim.deeplense_like` (a seeded re-implementation of DeepLenseSim Model I with every setting and quirk as a switch); one third-party Kaggle mirror of the GSoC Common Test I data (`lumijek/deeplense`) is downloaded once, inventoried and used only to compare P3 with published numbers. EMAIL-002 stays a draft until Srijeet decides.
- **Simulator design:** per-image `SeedSequence(base_seed, (split_id, class_id, index))` (disjoint splits by construction, rule 4); one child stream per ingredient so switching a factor gives *paired* images; DeepLenseSim defaults checked by tests; presets `deeplensesim_model_I` (quirks kept) and `model_I_corrected` (textbook Einstein radius, single noise draw, Poisson subhalo count). Explained in `docs/learning/P2_simulator_walkthrough.md`.
- **Why the mirror `lumijek/deeplense`:** the oldest of the same-size uploads found (Feb 2024), with the folder layout of the Common Test I data; no mirror states a licence or provenance, so the choice is otherwise arbitrary and is recorded.
- **Cost:** timing run (`docs/generated/P2_evidence.md` E6) puts a Model-I-sized set at a fraction of a CPU-hour, but its float32 size is several GB; full sets will be generated inside the Kaggle job that uses them (P3), from a committed config, rather than stored or uploaded.
- **Proposed P2 gate reading:** simulator data = committed config + generator results (file hashes, image-hash digest, disjointness check); Kaggle copy = per-file SHA-256 manifest. Official Model I-III = documented unavailable. Still for Srijeet to confirm.
- **Srijeet's explanation:** _to fill_

### D-025 | 2026-11-15 | P2 | Handling third-party data safely
- **Decision:** downloaded archives live in `data/raw/<name>/` (gitignored) and are extracted into their own `extracted/` folder; `scripts/p2_inventory.py` runs with `python -I` and loads arrays with `allow_pickle=False` (a pickled `.npy` can execute code when loaded; such files are refused and listed). The per-file SHA-256 list is committed under `data/manifests/` so any later copy can be compared file by file.
- **Why:** rule 11 (record what we use) and basic safety for files whose origin we cannot verify.
- **Srijeet's explanation:** _to fill_

### D-026 | 2026-11-15 | P2 | Fixes from the P2 audit
- **Audit:** `docs/audits/P2_audit.md` (commit `4243140`): 45 PASS, 3 FAIL, 10 UNCLEAR rows; no high-severity defect; gate as written not met (official Model I-IV cards INCOMPLETE; gate reading pending Srijeet).
- **Fixed:**
  - FAIL 1 / F3: the notebook's noise now uses its own seeded generator (lenstronomy's noise helpers use numpy's global state); two consecutive runs give identical printed output.
  - FAIL 2 / F4: H5 rewritten as *not supported so far*.
  - FAIL 3 / F5: the stale timing sentence now points to E6.
  - F2: `configs/split_registry.yaml` (append-only) plus `check_registry` and `check_config_against_registry` in `scripts/p2_generate.py`. A config must be registered, and a `(base_seed, split_id)` may be reused only by a declared pairing with a **test** split, never train or val. Tested.
  - F10: `p2_source_check.py`, `p2_generate.py` and `p2_inventory.py` refuse to overwrite an existing results file.
  - F11: a golden-value tripwire test for the simulator (noiseless tiny images, relative 1e-5).
  - F13: the defaults test now covers every DeepLenseSim constant the simulator copies.
  - F6, F7, F14: wording. Double-Poisson size is *not measured*; the Kaggle card lists how the copy differs from Model I and that the class mapping is inferred; H1 is softened; ring size is *expected, not measured*; the primer's vortex paragraph separates the physical picture from DeepLenseSim's point-mass stand-in.
  - F12: P2 rows C007-C010 in `docs/claims.md`; HANDOFF updated.
- **Accepted (low), with reasons:**
  - F8: the Kaggle search and metadata are a manual log, like P1's web searches. The archive SHA-256 and per-file manifest identify what we used.
  - F9: the source-check patterns are presence-only. The audit confirmed each claim by reading the code; a `_v2` config with negative patterns can be added if the check is ever re-run.
  - The "Srijeet's explanation" fields are Srijeet's to fill.
- **Open for Srijeet (F1, F15):** confirm the gate reading of D-024 (or require the P3 training-set config and checksums before closing P2), and confirm D-019 (P1 approval).
- **Srijeet's explanation:** _to fill_

### D-027 | 2026-11-15 | P2 | Fixes from the focused P2 re-check
- **Re-check:** `docs/audits/P2_recheck.md` (commit `03b6354`): 18 of 19 rows PASS. The one FAIL was the stale HANDOFF, fixed by this session's handoff. The three FAIL rows of the first audit are confirmed fixed.
- **Fixed:**
  - D1: a registry role must equal its split name (train, val or test), or be `sanity`, which can never anchor a pairing.
  - D2: append-only is now tested against the file's git history.
  - D3: every `pairs_with` must point to an existing, unpaired test entry with the same seed pair, and duplicate (dataset, split) entries are refused.
  - D4: seeds and split ids must be real ints, the check runs inside `generate()` itself, and the registry path no longer depends on the working directory.
  - D5: no-overwrite tests for all three P2 scripts.
  - D6: the golden-test docstring says it does not cover noise.
  - D7: the class mapping on the Kaggle data card is *from folder names only*.
  - D8: the guards and the `n_sub_poisson` pairing caveat are explained in `docs/learning/P2_simulator_walkthrough.md`.
- **Not re-audited:** these fixes came after the re-check. Tests cover them, and the P4 audit must cover the registry again before any test set is sealed.
- **Srijeet's explanation:** _to fill_

### D-028 | 2026-11-15 | P2 | P2 closed under the amended gate reading
- **Decision (Srijeet, chat, 2026-11-15: "Yes, close P2"):** the P2 gate is met by (a) the simulator data inventory: committed configs plus generator results with file SHA-256s, an image-hash digest and the split-disjointness check (`results/p2/generate_timing_v1.json`; every later generation run adds its own); (b) the Kaggle-copy manifest (`data/manifests/kaggle_lumijek_deeplense.sha256`, `results/p2/inventory_kaggle_lumijek_deeplense.json`); (c) official Model I-IV documented as unavailable (`docs/generated/P2_evidence.md` E1, data cards). This supersedes the original wording *dataset inventory complete and checksummed* for P2 only. It resolves audit F1 and the gate questions of D-021 and D-024.
- **Still open:** D-019 (whether the earlier instruction was P1 approval); the "Srijeet's explanation" fields.
- **Consequence:** P3 must commit and register its training/validation generation config (`configs/split_registry.yaml`) before training, and its results carry the generator checksums.
- **Srijeet's explanation:** _to fill_

### D-029 | 2026-11-15 | P3 | Kaggle jobs get the code from a git bundle (no GitHub token)
- **Decision:** P3 job launchers (`kaggle/jobs/p3_*/launch.py`) clone the repository from `lenser.bundle`, a git bundle (the history of `main` in one file) stored in the **private** Kaggle dataset `srijeetbanerjee/lenser-src`. Each launcher checks out its `PINNED_COMMIT`, verifies it, installs from that checkout and runs `job.py` from it, as in D-008. Before pushing a job, refresh the bundle so it contains the pinned commit: `git bundle create <dir>/lenser.bundle main`, then `kaggle datasets version -p <dir> -m "<commit>"`.
- **Why:** a Kaggle Secret (needed for the token route of D-008) can only be created in the Kaggle web editor. The bundle keeps everything else: a real git checkout, exact commit, provenance read from git, and no credentials anywhere.
- **Credentials:** the Kaggle API credentials stay in `~/.kaggle` on the Mac and are never written into the repo. A token pasted in chat on 2026-11-15 was not stored or used; rotating it is recommended.
- **Compute rule (Srijeet, 2026-11-15):** big tasks run on a Kaggle **GPU** (T4: `kaggle kernels push --accelerator NvidiaTeslaT4`), never on a Kaggle CPU session; small tasks and downloads may run on the Mac. Srijeet gave standing approval to run Kaggle jobs; GPU-hour estimates are still written down before each full run (rule 9) and recorded here and in HANDOFF.
- **Srijeet's explanation:** _to fill_

### D-030 | 2026-11-15 | P3 | Baseline design (fixed before any training)
- **Data:** two sources.
  - (a) The Kaggle copy (`configs/p3_baselines_kaggle_v1.yaml`): its train folder is split 90/10 into train/val (stratified, seed 0), and its val folder serves as our test set. The manifest is re-verified on Kaggle before use.
  - (b) Our simulator, DeepLenseSim Model I recipe as coded (`configs/p3_baselines_sim_v1.yaml`): train, val and test sizes per class as in the config, seeds registered in `configs/split_registry.yaml`.
  - Both are scaled per image to [0, 1] (as the copy already is), which also removes absolute brightness as a cue (H5).
- **Models (`lenser.models`):**
  - ResNet-18 trained from scratch with one input channel.
  - ViT-Tiny (timm `vit_tiny_patch16_224`, ImageNet-pretrained, one input channel, images resized to 224 inside the model). Pretrained because transformers trained from scratch on tens of thousands of images do poorly, and upstream DeepLense transformer projects start from timm pretrained models.
- **Training (`lenser.train`):** AdamW, warm-up then cosine schedule, cross-entropy, the 8 rotation/reflection symmetries as augmentation, AMP on GPU. The epoch with the lowest **validation** NLL is kept. Three seeds per model. Validation and test logits plus weights are saved for P4 (freezing) and P5/P6 (temperature scaling uses validation logits only).
- **Comparison with published numbers (gate):**
  - Kaggle copy, ResNet-18 vs the upstream domain-adaptation ResNet-18 trained and tested on its source set (same class sizes as our copy): within 2 percentage points of accuracy and 0.01 AUC. Our AUC is the macro one-vs-rest AUC; the upstream definition is not stated, a caveat.
  - Simulator, ViT-Tiny vs the **median** of the published Model I accuracies of the upstream transformer project, excluding runs below 50% as failed training: within 3 percentage points. This rule was changed from a min-max range before any training, because a near-chance published run made the range uninformative.
  - Kaggle-copy ViT and simulator ResNet-18 have no published counterpart; they are reported only.
  - Published numbers come from `results/p3/published_baselines.json` (script `scripts/p3_published_baselines.py`).
- **In P3 the calibration numbers (ECE with 15 equal-width bins, NLL, Brier) are descriptive.** The study's calibration estimator is fixed in the P4 pre-registration.
- **Srijeet's explanation:** _to fill_

### D-031 | 2026-11-15 | P3 | Python range widened to 3.11-3.13 (Kaggle runs 3.13)
- **Finding:** the first Kaggle smoke job failed at `pip install` because the Kaggle image runs Python 3.13 and `pyproject.toml` said `<3.13` (D-001 had flagged this as unchecked).
- **Decision:** `requires-python = ">=3.11,<3.14"`. The local `.venv` stays on 3.11. CI now tests both 3.11 and 3.13. The full suite (with the `sim` and `ml` extras, including the simulator golden-value test) passed under Python 3.13 on this Mac before the change was pushed.
- **Why it is safe:** lenstronomy 1.14.3 and astropy 8 declare 3.13 support (PyPI metadata), and the tests confirm it.
- **Srijeet's explanation:** _to fill_

### D-032 | 2026-11-15 | P3 | Kaggle-copy ResNet-18 outside its tolerance (PROPOSED; needs Srijeet's choice)
- **Finding (committed results, `results/kaggle/p3_baselines_kaggle/20261115-2133_18ba9ca/`):** the pre-stated comparison `kaggle_resnet18_vs_upstream_da_resnet18` is OUTSIDE TOLERANCE: our mean test accuracy over 3 seeds is about 20 percentage points below the published single-run value (exact numbers in the results file and, once generated, `docs/generated/P3_evidence.md`). Provenance is clean (commit `18ba9ca`, not dirty, all files of the copy re-verified on Kaggle). ViT-Tiny on the same data has no published counterpart.
- **Diagnosis from the recorded training histories (no new runs):** ResNet-18 stayed at chance level for roughly its first third of training, validation NLL jumped between epochs, and the best validation epoch was the last or second-to-last for every seed: training stopped while the model was still improving. ViT-Tiny also peaked in its final epochs.
- **Differences from the upstream recipe** (`Domain_Adaptation_for_DeepLense_Marcos_Tidball`, read-only at `0f17e80`): same architecture and input size (ResNet-18 from scratch, 1 channel, 150 px); upstream uses Adam with L2 weight decay 5e-5, a one-cycle learning-rate schedule and up to 50 epochs with early stopping (patience 15); ours uses AdamW with weight decay 0.05, warm-up + cosine, 30 epochs. Upstream keeps the epoch with the best accuracy **on its test loader** and reports one run (optimistic); we select on a separate validation set and average 3 seeds. That the Kaggle copy equals upstream's "Model A" is inferred from class sizes only.
- **Rule 8:** the gate allows "within tolerance, or the gap explained". The differences above are a plausible explanation but untested. No retraining or config change was made after seeing the result.
- **Options for Srijeet:**
  1. *(recommended)* A labelled **post-hoc** diagnostic job `p3_baselines_kaggle_v2` (new config; v1 stays as is): ResNet-18 only, upstream optimiser recipe (Adam, wd 5e-5, one-cycle, up to 50 epochs, early stopping on our **validation** set, never the test set), 3 seeds. Estimate about 1 GPU-hour on a T4 (v1 epochs took about 25 s). If it lands near the published value, the gap is explained as a training-recipe effect and v2 becomes the ResNet-18 baseline frozen in P4; if not, data identity becomes the leading explanation.
  2. Accept the gap as explained by the listed differences without a new run (weaker: the explanation stays untested, and an under-trained ResNet-18 would be frozen as a study baseline).
  3. Drop the Kaggle-copy comparison as uninformative (copy provenance unverified) and rely on the simulator comparison only.
- **Srijeet's explanation:** _to fill_

### D-033 | 2026-11-16 | P3 | D-032 resolved: methods review, then the v2 diagnostic (Srijeet chose option 1)
- **Srijeet's instruction (2026-11-15):** before v2, review what exists and fix the training and evaluation logic for this and later phases, trying things on the Mac first; then run the v2 diagnostic as recommended.
- **Review:** `docs/research/P3_methods_review.md` (findings, sources, proposals). Method papers entered through `configs/p1_lit_search_v3.yaml` (screening amendment 3); the bib key `hendrycks2019` became `hendrycks2019b` because a second Hendrycks 2019 paper was added (docs updated).
- **Code changes (all with tests; v1 behaviour unchanged by default):**
  - `lenser.train`: `optimizer` (adamw | adam), `schedule` (warmup_cosine | onecycle), `decay_norm_and_bias`, `patience`; a non-finite training loss now stops the run.
  - `lenser.models`: `resnet18_pt` (ImageNet weights; RGB filters summed into one channel).
  - `lenser.uncertainty` (new): equal-mass and debiased calibration error, class-wise ECE, risk-coverage curve, AURC, excess AURC, AUGRC, selective accuracy, temperature scaling, ensemble mean. Formulas were checked in the source PDFs. A first version of equal-mass binning split tied confidences across bins depending on data order; a test caught it and ties now share a bin.
  - `lenser.stats` (new): bootstrap interval (optionally stratified), exact McNemar, Holm.
  - `lenser.baselines`: every run also records these candidate estimators, a validation-fitted temperature and after-scaling metrics. They are descriptive until P4 fixes the confirmatory set.
- **Mac trials (exploratory, not results):** a three-recipe trial on a small subset of the Kaggle copy; the v2 job code end to end on a tiny subset; the new estimators on the saved v1 logits.
- **v2 diagnostic (`configs/p3_baselines_kaggle_v2.yaml`, job `p3_baselines_kaggle_v2`, pinned to `e98efc9`), POST HOC:** ResNet-18 from scratch with the upstream recipe, and `resnet18_pt` with the AdamW recipe; same data, split and seeds as v1; 3 seeds each. Scope is one arm larger than the option described in D-032 (the pretrained arm was added after the Mac trial). **Estimate: about 2 GPU-hours on a T4** (v1 epoch times: about 25 s per ResNet epoch, plus data checks). Covered by the standing approval in D-029.
- **Launch:** Kaggle allows 2 GPU batch sessions per account; the push is retried until a slot frees (see HANDOFF).
- **Still to decide after v2 and the simulator job:** the final recipe and a 5-seed training run of the study models on the simulator (proposal in the review, needs a GPU estimate and approval).
- **Srijeet's explanation:** _to fill_

### D-034 | 2026-11-16 | P3 | Proposed centrepiece: score classifiers against a physical information limit (PROPOSED; needs Srijeet's choice)
- **Context:** Srijeet asked for the highest-impact direction available. Three were examined (`docs/research/P3_breakthrough_candidates.md`): a shortcut audit (not supported on the Kaggle copy in a Mac trial), calibration conditioned on observing conditions (close ML precedents), and an oracle signal-to-noise per image as a physical ground truth for confidence and abstention (no direct precedent found; feasible with our simulator).
- **Proposal:** make the oracle signal the organising axis of the study: claims C1-C4 in that document, each to be verified with committed scripts and fixed in the P4 pre-registration before any model is scored. Keep the shortcut audit as a control and the condition-aware calibration as an extra P6 arm.
- **Not done:** nothing here is a result. The trials are exploratory (`docs/research/exploratory/`), used unregistered seeds, and the subhalo-population claim (C2) needs a properly normalised population before it can be stated.
- **Cost:** the oracle computation is cheap (seconds per hundred images on the Mac); the extra cost is design care, a pyHalo-based population for C2, and one more axis in the P5 analysis.
- **Srijeet's explanation:** _to fill_

### D-035 | 2026-11-16 | P3 | D-034 accepted by Srijeet; oracle signal-to-noise implemented for the P3 test split
- **Srijeet's decision (2026-11-16, in chat):** adopt D-034: the physical information limit becomes the study's centrepiece.
- **Implemented:** `lenser.oracle` (definition, noise-variance model, paired noise-free renderings), `scripts/p3_oracle_snr.py`, `configs/p3_oracle_snr_v1.yaml`, tests (`tests/test_oracle.py`, including a Monte-Carlo check that the variance formula equals the simulator's noise, and that the signal is zero without subhalos and grows with subhalo mass).
- **Seeds:** the config re-renders the P3 simulator TEST images (same base seed and split id) without noise; it is registered in `configs/split_registry.yaml` as a pairing with `p3_baselines_sim_v1/test`, which the registry allows for test splits only. Nothing new is drawn, so image i of class c lines up with the test logits.
- **Status of claims:** this run supports C1 only (signal size in the recipe as coded). C2 (physical subhalo population) still needs a properly normalised population; C3/C4 need the trained models' logits and belong in the P4 pre-registration for the confirmatory version.
- **Srijeet's explanation:** _to fill_

### D-036 | 2026-11-16 | P3 | Scope: upgrades U3, U4, U7 and U11 are in (Srijeet's decision)
- **Decision (Srijeet, in chat, 2026-11-16):** all four optional upgrades of `docs/master_plan.md` are in scope: U3 marginalised information limit, U4 physically normalised subhalo populations, U7 dose-response ladders, U11 label-free look at real lens images. No deadline; aim for the strongest honest result.
- **Guard rails that stay:** each upgrade is designed and tested before any model is scored on it; the confirmatory analyses, severities and claims are fixed in the P4 pre-registration; U11 can only report label-free quantities and validates nothing; GPU estimates before every full run (rule 9); U3's fall-back is the oracle limit stated as an upper bound.
- **Srijeet's explanation:** _to fill_

### D-037 | 2026-11-16 | P3 | Information limit: prior work found (v4 search) and how we position it
- **Search:** `configs/p1_lit_search_v4.yaml` = v3 plus five queries on subhalo sensitivity functions, detectability, Fisher and information-geometry analyses, plus 8 papers surfaced by web search (all resolved on arXiv with matching titles). Screening amendment 4: 19 papers added as *related* (a 20th, astro-ph/0501324, fails the online DOI title check and is not cited). `paper/refs.bib` regenerated (85 entries; no existing key changed; all pass `make verify-bib-online`). Note: `docs/research/P3_information_limit_prior_work.md`.
- **Finding:** per-lens *sensitivity functions* (gravitational imaging) are an established concept; ML has been used to *estimate* them; a 2026 preprint (`adam2026`) analyses substructure-nuisance degeneracies with the Fisher matrix and a differentiable simulator. Our oracle S/N is a simplified relative of the sensitivity function, and U3 (marginalised S/N) is a linearised refit that must cite `hezaveh2012` and `adam2026`.
- **Positioning (binding for P7):** the information limit is NOT presented as a new quantity. The contribution is its use as a per-image yardstick for classifier calibration and abstention across a realism ladder, which no paper in the v1-v4 searches does. D-034's "no direct precedent" referred to that use and stays correct in that narrower sense.
- **U3 design consequence:** the marginalised limit depends on which nuisance parameters are allowed (source flexibility matters most, per `adam2026`); the nuisance set is fixed in P4 and reported with every number; the smooth-source limit is an upper bound for real-galaxy sources.
- **Srijeet's explanation:** _to fill_

### D-038 | 2026-11-16 | P3/P3b/P3c | U3 implemented (linear projection + non-linear refit) and U5 instrument settings
- **U3 (`lenser.information`):** per image, the oracle S/N, the S/N left after projecting out small changes of 14 nuisance parameters (7 lens: Einstein radius, ellipticity, centre, external shear; 7 source: amplitude, size, Sérsic index, ellipticity, position), and the S/N left after a NON-LINEAR least-squares refit of the same parameters. Definition and positioning: `docs/research/P3_information_limit_prior_work.md` (D-037). Tests with known answers: a signal inside the nuisance span is fully absorbed; an orthogonal signal keeps the oracle value; degenerate parameters do not change the answer; the amplitude derivative is exact; finite-difference steps have converged; a 1% heavier round lens disguised as "substructure" is absorbed by the refit.
- **Simulator refactor:** `simulate` is now `draw` (all random ingredients) + `render`/`render_flux` (explicit parameters). Checked bit-identical to the previous implementation, with noise, for both presets and all classes, on the P3 test seeds.
- **Run:** `configs/p3_information_v1.yaml` → `results/p3/information_v1.json`, the full P3 simulator test split (paired, registered), two variants (recipe as coded; DeepLenseSim's docstring subhalo slope), oracle cross-checked against `results/p3/oracle_snr_v1.json`. The local run took longer than the ~5-minute guideline (rule 9 / CLAUDE.md compute rule) because the refits were slower on the full split than in the trial; it was CPU work on the Mac, not a Kaggle CPU session. Future runs of this size go to a Kaggle GPU session or are split.
- **U5 (`lenser.sim.deeplense_like.instrument_settings`):** settings derived at run time from lenstronomy's ObservationConfig (Euclid VIS 6-year co-add, the configuration DeepLenseSim's Model II script requests; HST WFC3 F160W): pixel scale, Gaussian PSF with the instrument's seeing as FWHM, background noise and exposure time as lenstronomy's SimAPI derives them, and the source amplitude for a given magnitude (default 20, as in DeepLenseSim's Model II script). Noise is added once. Nothing in these presets is typed by hand; tests compare every value with lenstronomy. No model has been evaluated on them (that is P4/P5).
- **Exploratory observation (Mac trial on throwaway seeds, NOT a result):** for the vortex class almost all of the oracle signal was absorbed by the nuisance parameters, consistent with the vortex mainly changing the overall ring size (hypothesis H2); for the CDM class a larger share survived. The committed run above is the evidence; numbers only from `docs/generated/P3_evidence.md`.
- **Srijeet's explanation:** _to fill_

### D-039 | 2026-11-16 | P3b | U4: pyHalo CDM populations in the simulator
- **Decision:** new simulator option `substructure_model: pyhalo_cdm` (default stays `deeplensesim_point_masses`, so every existing preset and result is unchanged; the golden-value test still passes). The CDM class then gets a pyHalo realization: truncated NFW subhaloes with pyHalo's published concentration and truncation models, the negative convergence sheets pyHalo adds to keep the mean density fixed, and optional line-of-sight haloes rendered with multi-plane ray tracing. The no_sub and axion classes are untouched. Design note: `docs/research/P3b_physical_populations.md`.
- **Version:** new extra `halo` with `pyHalo==1.4.6` (+ colossus, mcfit). pyHalo 1.4.7-1.5.3 import lenstronomy profiles absent from our pinned lenstronomy 1.14.3; moving that pin would change every image (D-020).
- **Seeding:** pyHalo draws from numpy's global state and has no seed argument; each image seeds it from its own substructure stream inside a context manager that restores the global state (tested: same seed, same realization; global state unchanged afterwards).
- **Why the convergence sheet matters:** it keeps the lens's total mass fixed on average, so the population cannot be recognised by ring size alone (hypothesis H2). That makes this population the right test of claim C2.
- **Cost (Mac prototype, exploratory):** with masses down to 10^6 solar masses a realization has thousands of subhaloes and takes seconds; the default lowest mass is therefore 10^7 (a setting; P4 fixes the value used). Generation of full datasets with this model goes to a Kaggle GPU session, with an estimate first.
- **`lenser.information`** now renders the with-substructure image with the deflector redshifts, so the information limit works with multi-plane populations (tested).
- **Srijeet's explanation:** _to fill_

### D-040 | 2026-11-16 | P3 | Simulator baselines in; ViT comparison outside tolerance (above); descriptive information join; predictions committed
- **Simulator job** (`results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/`; clean provenance, T4, every weight and logits file matches its SHA-256; weights and logits kept locally in `models/p3/p3_baselines_sim_v1/`, gitignored).
- **Gate comparison:** `sim_vit_tiny_vs_upstream_transformers_model_I` is OUTSIDE TOLERANCE, on the HIGH side (our ViT-Tiny above the median of the non-failed published Model I transformers by more than the pre-stated 3 points; exact values in `docs/generated/P3_evidence.md`). Reported as is (rules 8 and 1). Candidate explanations, all untested: our data are re-simulated with the recipe, not the original (unavailable) files; a different lenstronomy version; a pretrained ViT versus the upstream transformers' recipes; best-validation-epoch selection on our own validation split.
- **Under-training signal:** every simulator run's best validation epoch was its last or second-to-last, as in the Kaggle-copy v1 runs (D-032). The final study models (U1) need longer training; the v2 diagnostic informs the recipe.
- **Descriptive join** (`results/p3/snr_join_v1.json`, figures `docs/generated/figures/p3_snr_join_*.png`): the CDM class's accuracy and confidence track the refit-marginalised S/N; the vortex class is predicted near-perfectly and confidently exactly where the refit S/N is lowest (negative rank correlation), consistent with the ring-size shortcut (H2).
- **Predictions committed before any shifted evaluation:** `docs/research/P3_predictions_before_P4.md` (P-1 to P-5, with what would count against each). P4 adopts, sharpens or drops them.
- **Srijeet's explanation:** _to fill_

### D-041 | 2026-11-16 | P3b | Information limit for a pyHalo CDM population (claim C2's premise), as a Kaggle job
- **What:** `configs/p3b_information_pyhalo_v1.yaml` runs `scripts/p3_information.py` on the same 5,000 CDM test lenses as the P3 simulator test split (same seeds: identical lens, source and exposure), with the recipe's 25 point masses replaced by a pyHalo CDM realization (subhaloes from 10^7 solar masses, pyHalo's normalisation and mass sheet; U4, D-039). Registered as a pairing with `p3_baselines_sim_v1/test`. New option `classes` in the script (here: cdm only; the vortex class is unchanged by U4).
- **Exploratory hint (Mac, 4 throwaway images, NOT a result):** the oracle S/N was above detection but the refit S/N fell below 1, i.e. the physical population looked almost entirely absorbable by a slightly different smooth lens. The Kaggle run is the evidence.
- **Compute:** CPU-bound (pyHalo realization + linear projection + refit, about 2.6 s per image per worker on the Mac); run in a Kaggle T4 session per Srijeet's rule (big tasks on Kaggle GPU sessions, never Kaggle CPU sessions). **Estimate: about 1-1.5 session hours.** Covered by the standing approval (D-029). Job folder `kaggle/jobs/p3b_information_pyhalo` (bundle mode, extras `[sim,halo]`; the halo extra was tested under Python 3.13 locally).
- **Srijeet's explanation:** _to fill_

### D-042 | 2026-11-16 | P3b | U6: real-galaxy sources (COSMOS) with their own smooth Sersic twins
- **Decision:** new simulator option `source_model`: `sersic` (default, the recipe; nothing existing changes), `cosmos` (a real HST ACS galaxy from the GalSim COSMOS F814W<23.5 sample, CC-BY-4.0, DOI 10.5281/zenodo.3242143, licence recorded by `scripts/p3b_source_licences.py`) or `cosmos_twin` (the same galaxy's catalogued single-Sersic fit). Module `lenser.sim.sources`.
- **Disjoint galaxies (rule 4):** galaxies are assigned to pools by SHA-256 of their COSMOS identifier (10 buckets); each generation split names its buckets, so no galaxy can appear in two splits (P2 finding H4 avoided). Tested.
- **Fair comparison:** a real-galaxy (or twin) source gets exactly the recipe Sersic source's total flux (lenstronomy `total_flux`), so the S/N stays comparable; the galaxy, its rotation and the source position come from the image's source stream, so `cosmos` and `cosmos_twin` images of the same seed show the same galaxy with the same orientation, and the lens is identical to the `sersic` image (pairing; tested). This makes "source complexity" a clean single factor for a U7 rung (real galaxy vs its own smooth twin).
- **Preparation:** catalogued background mean subtracted; pixels below 2 sigma of the catalogued noise set to zero (otherwise magnified HST sky noise would add fake structure); cropped to the galaxy; unit total flux. Sizes kept in arcsec as observed (no redshift rescaling): a stated simplification.
- **Information limit:** the default nuisance set has Sersic shape parameters, which a real-galaxy (INTERPOL) source lacks; `lenser.information` now refuses with a clear message. The marginalised limit for real-galaxy sources needs its own nuisance set (P3c/P4; `adam2026` shows source flexibility matters most).
- **Data:** the 23.5 sample (about 4.4 GB) is downloading into `data/raw/cosmos_real_galaxy/` (gitignored); a manifest and selection counts come from a committed script once it has arrived.
- **Srijeet's explanation:** _to fill_

### D-043 | 2026-11-16 | P3 | P3 gate verdict (for Srijeet's decision)
- **Evidence page:** `docs/generated/P3_evidence.md` (generated by `scripts/p3_report.py`; numbers only there).
- **Comparison 1 (pre-stated, Kaggle copy, ResNet-18 vs the upstream DA ResNet-18):** OUTSIDE tolerance (far below). **Explained, post hoc:** the v2 diagnostic (`results/kaggle/p3_baselines_kaggle_v2/20261116-0312_e98efc9/`; same data, split and seeds; upstream optimiser recipe, up to 50 epochs, selection on our validation set) lands WITHIN the same tolerance. The v1 gap is therefore a training-recipe / under-training effect, not a data or code defect. This explanation is post hoc (D-033) and labelled as such everywhere.
- **Comparison 2 (pre-stated, simulator, ViT-Tiny vs the median of non-failed published Model I transformers):** OUTSIDE tolerance on the HIGH side (ours better than the median by slightly more than the 3-point tolerance). **Not explained by a test.** Candidate explanations: re-simulated data (the original Model I files are unavailable; different random draws and lenstronomy version); an ImageNet-pretrained ViT versus the published runs' recipes; our validation-NLL model selection; the published values' own wide spread. None can be tested without the original files (EMAIL-002 asks for them).
- **Assessment:** the baselines are not under-performing the literature on either dataset once trained properly; the remaining discrepancy is an over-performance on re-simulated data. **Rule 8: the gate as written is not cleanly met (one comparison outside tolerance without a tested explanation); Srijeet decides whether to accept the stated explanation, require a further check, or amend the comparison.** Nothing in P4 depends on this choice except the training recipe.
- **Consequence for U1 (final models):** every run in P3 and v2 peaked in its last epochs; the final training recipe needs more epochs (or early stopping with patience on validation NLL) and the upstream optimiser recipe (or AdamW with a longer schedule), chosen in the pre-registration (§10.1).
- **Srijeet's explanation:** _to fill_

### D-044 | 2026-11-16 | P3 | Fixes from the P3 audit
- **Audit:** `docs/audits/P3_audit.md` (commit `80f1654`): 41 PASS / 8 FAIL / 6 UNCLEAR. Every P3 number reproduced independently (metrics from stored logits, comparisons, file hashes; regenerated test images give the stored logits). No FAIL concerns a P3 number.
- **H1 (high) fixed:** pyHalo's host halo is now the image's own lens (mass = the drawn main-halo mass; concentration derived by pyHalo) instead of pyHalo's default heavier host. Consequences: the running `p3b_information_pyhalo_v1` job and the pyHalo variants of `p4_design_severities_v1` used the wrong host and are SUPERSEDED; v2 configs and jobs (`configs/p3b_information_pyhalo_v2.yaml`, `configs/p4_design_severities_v2.yaml`) re-run them. v1 outputs, if committed, are labelled superseded and support nothing.
- **M1 fixed:** sample sizes per class AND pooled (`configs/p4_power_v2.yaml` → `results/p4/power_v2.json`); the draft pre-registration cites v2.
- **M2 fixed:** the smooth twin's size and ellipticity are now measured on the prepared real-galaxy stamp (light moments; R_sersic as lenstronomy defines it), with the Sersic index from the catalogue fit; checked on real galaxies (sizes match within about a percent for most, orientations within a few degrees; exploratory check, not a result). D-042's "same size" now holds by construction.
- **M3 fixed (interpretation + diagnostics):** the refit starts at the true values, has no bounds and finds a local optimum, so the refit S/N is an UPPER bound on the fully marginalised S/N within the smooth model family; evaluations and the largest parameter shift are now recorded per image (future runs).
- **M4, L1, L2, L5, L6, L8, L9 fixed:** stale data cards; COSMOS inventory v2 (stamp sizes after neighbour removal; explicit FIT_STATUS check); design-note defaults and the mass sheet for subhaloes; pre-registration draft wording (C1 half-established, design split, F7 resampling not implemented); CDM overconfidence in the lowest-S/N bins stated; P3 claim rows C011-C014; non-verbatim double quotes removed.
- **L3 fixed:** the Kaggle-copy loader now checks train/val/test disjointness by content hash itself.
- **L4 (correction to D-040, D-043):** a best epoch at the end of a cosine or one-cycle schedule is expected (the learning rate decays to zero) and is NOT by itself evidence of under-training. Under-training is shown only for the Kaggle-copy v1 ResNet-18 (the v2 diagnostic improved it). For the final models, the pre-registration will compare a longer schedule on validation data only.
- **L10 (rule 4 exception, recorded):** in the recipe as coded (R0) every image uses the same Sersic source shape, so "disjoint source galaxies" cannot hold there; disjointness of images is by seed and content hash. Rule 4's galaxy disjointness applies to the real-galaxy rungs (pools by galaxy ID).
- **L11 fixed:** COSMOS pixel scale read from the catalogue; failed Sersic fits excluded explicitly.
- **L7:** README, master plan and HANDOFF are updated at the end of this session.
- **Srijeet's explanation:** _to fill_

### D-045 | 2026-11-16 | P3b | Kaggle pyHalo run crashed on a colossus cache race; fixed; design jobs consolidated
- **What happened:** `lenser-p3b-information-pyhalo` (v1, already superseded by H1) ended in ERROR: several worker processes started pyHalo at once, and colossus (a pyHalo dependency) creates its cache folders with `os.makedirs` without `exist_ok`, so all but one worker raised `FileExistsError`. No result was produced; nothing was committed from it.
- **Fix:** `lenser.parallel.prewarm_caches()` creates every colossus cache folder in the parent process before a process pool starts (names discovered from the installed colossus source, not typed). Called by `scripts/p3_information.py` and `lenser.data.generate_sim_split`. A test reproduces the crash condition (fresh home folder, several workers drawing pyHalo realizations at once) and now passes.
- **Jobs:** the pyHalo information v2 job (H1 fix) is re-pinned to the fixed code. The design jobs are consolidated: `configs/p4_design_severities_v3.yaml` holds every candidate variant (R0, F1, F2, F3 and the corrected F5) on a new design split; v1 (still running at the time of writing, expected to crash at its pyHalo variants) and v2 (never run) are abandoned. If v1 does finish, its R0/F1/F2/F3 results may be committed for the record, labelled as superseded by v3.
- **Srijeet's explanation:** _to fill_

### D-046 | 2026-11-16 | P3b | Fixes from the focused P3 re-check; D-044's host-mass fix corrected
- **Re-check:** `docs/audits/P3_recheck.md` (commits `20e7b2b` and `64af798`): 24 PASS / 2 FAIL / 3 UNCLEAR; D-045's cache fix confirmed (with the prewarm switched off the crash reproduces).
- **N1 (high) — D-044's H1 fix was itself wrong, corrected here.** The recipe's "main halo mass" (10^12 solar masses) only sets the Einstein radius through a point-mass formula: it is the mass INSIDE the Einstein radius, not the halo's total mass that pyHalo needs. pyHalo's host is now the singular-isothermal-sphere M200 implied by THIS image's Einstein radius (`sis_host_log_m200`: velocity dispersion from theta_E with angular-diameter distances, then the radius where the mean density is 200 times critical). For the R0 lens this gives a host close to pyHalo's own default, i.e. the original audit's H1 premise was mistaken; the isothermal-to-M200 step is an approximation and is stated as such. Tests check the formula's self-consistency independently. **Consequence:** the running `p3b_information_pyhalo_v2` job and the F5 (pyHalo) variants of `p4_design_severities_v3` used the 10^12 host and are superseded; v3/v4 configs re-run them. The report labels superseded files (N4).
- **N2 fixed:** `fov_num_pix` now covers target pixel CENTRES (no fill border for either instrument preset; tested).
- **N3 fixed:** the smooth twin is now an IMAGE on the real stamp's grid, cut at the same level, with its Sersic radius found by bisection so that its TRUNCATED half-light radius equals the real stamp's (and the Sersic index lowered from the catalogue value when that cannot match). A Sersic galaxy's twin reproduces it (tested). On real COSMOS test-pool galaxies (exploratory, not a result) truncated half-light radii match within about 2%; galaxies whose twin cannot be matched are skipped in BOTH source modes so real and twin images stay paired. Real and twin are now both image (INTERPOL) sources, and `lenser.information.IMAGE_SOURCE_NUISANCE` is their (minimal, hence optimistic) nuisance set.
- **N4 fixed:** `scripts/p3b_report.py` shows the newest result file per section and labels superseded ones.
- **N5, N6, N8 fixed in the draft and glossary:** the class-wise ECE estimator is stated as implemented, and its noise floor is listed as still to be simulated; the refit S/N is an upper bound; the GPU estimate covers training only.
- **N7 fixed:** the local environment had pyHalo 1.4.3 (left over from the compatibility search); reinstalled the pinned 1.4.6 and re-ran the tests.
- **Srijeet's explanation:** _to fill_

### D-047 | 2026-11-16 | P3b | astropy version mismatch broke the corrected pyHalo run on Kaggle; fixed and tested in a Kaggle-like environment
- **What happened:** the corrected pyHalo information run (kernel `lenser-p3b-information-pyhalo`, version 3) failed within a minute: `angular_diameter_distance(z1, z2)` with two redshifts exists only in astropy 8, while Kaggle's image has astropy 7.2.3 and our `sim` extra allowed `astropy>=7.0`. Local tests ran on astropy 8 and could not see it. lenstronomy 1.14.3 itself makes the same call for multi-plane lensing, so line-of-sight rungs would also have failed on astropy 7. Earlier Kaggle results are unaffected (single-plane, one-redshift distances only).
- **Fix:** the `sim` extra now requires `astropy>=8.0,<9` (Kaggle's install upgrades it); our own calls go through `angular_diameter_distance_between` (works with both interfaces; tested with stand-ins for both). The simulator, pyHalo, information-limit, source and resampling tests (93) pass in a separate environment matching Kaggle (Python 3.13, Kaggle's numpy, starting from astropy 7.2.3, upgraded by our install), and a tiny end-to-end run of the v3 configuration succeeds there, also from an empty home folder (D-045).
- **Process change:** before pushing a Kaggle job, run its tests in that Kaggle-like environment (scratch venv) as well as locally.
- **Srijeet's explanation:** _to fill_

### D-048 | 2026-11-16 | P3b | Kaggle GPU quota spent on CPU-only jobs; long runs made resumable
- **What happened:** the pyHalo information and design-severity jobs are CPU-only (pyHalo, least squares), but ran in Kaggle GPU sessions under the "big tasks on Kaggle GPU" rule (D-029), spending GPU quota at twice the rate with two sessions open. The weekly GPU quota ran out while `lenser-p3b-information-pyhalo` (v3 config) was still running; it writes its result only at the end, so that run is lost. Design v4 finished and is committed. Planning error, recorded here; the GPU quota is needed for the final model training (P4, `results/p4/gpu_estimate_v1.json`).
- **Fix:** `scripts/p3_information.py` now saves every block of images (`checkpoint_block`, default 250) as a stamped chunk (`lenser.checkpoint`) and resumes from finished chunks; the result is identical with or without interruption (tested). Default chunk folder `<out>.chunks` (gitignored).
- **Where CPU-only work runs from now on:** on this Mac (Srijeet gave standing permission for Mac work on 2026-11-16), resumable, or on Kaggle CPU sessions only if Srijeet changes the D-029 rule. GPU sessions only for GPU work (training).
- **Srijeet's explanation:** _to fill_

### D-049 | 2026-11-16 | P4 prep | Calibration noise floor by consistency resampling (re-check N5); research note
- **Research** (agent-assisted, sources resolved but not yet through the scripted search, so not citable yet): `docs/research/P4_research_U8_U11_N5.md` covers shortcut controls (U8), real-lens data for the label-free look (U11: SLACS/BELLS HST cutouts first, Euclid Q1 second) and calibration noise floors (N5).
- **Implemented:** `lenser.uncertainty.calibration_noise_floor`: labels redrawn from the model's own probabilities (perfect calibration by construction), the production estimator recomputed each time; returns floor mean, 95th percentile and a Monte Carlo p-value. Works for top-label and class-wise ECE alike, per model and per rung. Tests: a calibrated model is not flagged, an overconfident one is; the floor shrinks with sample size.
- **For the pre-registration:** claim miscalibration only above the floor's 95th percentile (with the Holm correction); below it means "not detected".
- **Srijeet's explanation:** _to fill_

### D-050 | 2026-11-16 | P4 prep | Fixes for the 2026-11-16 code review (F1-F16)
- **Review:** `docs/audits/QA_2026-11-16_code.md` (independent code check of D-045 to D-049). Numerical cores were sound; the findings were about run safety, reporting and hardening.
- **Run safety (F1-F3):** `scripts/p3_information.py` now records provenance at the START of a run (the code the workers import) and marks the result dirty if any tracked code or config file changed before it finishes (`lenser.provenance.code_fingerprint`: hash of the committed blob ids under src/, scripts/, kaggle/, configs/, notebooks/ plus uncommitted edits and untracked files in those folders only). In that case the result is still written, marked dirty, so `make_macros.py` keeps it out of the paper. Resume chunks are stamped with that fingerprint (not the commit hash, so docs commits or docs edits do not throw away finished blocks), with Python and package versions, and with the config minus `workers`.
- **Re-check of the fixes** (independent reviewer, same day): found one new bug, now fixed. The first version also left `checkpoint_block` out of the stamp, but chunk ids hold only the start index, so a resume with a different block size would have mixed block layouts silently (reproduced: one image duplicated, one lost). `checkpoint_block` is back in the stamp, and a loaded chunk must hold exactly the expected number of images. Tests that would also have passed on the old code (F5, F7, F15) were tightened.
- **Hardening:** config checked before any work (F4: n_per_class, class names, variant names); NaN condition numbers stored as null in chunks (F5); stronger resume test with two classes, a missing middle block and a stale stamp (F6); noise floor draws with `u >= cum` so a zero-probability class is never drawn, plus input checks and tests of draw frequencies and p-value uniformity (F7-F9); SIS host reference values pinned and theta_E <= 0 refused (F10); resampling snaps round-off at the grid edge and refuses non-positive scales (F12); the astropy-version helper chooses its method from the function signature, so input errors are no longer retried through the old method (F11).
- **Evidence page (F14-F16):** every section heading names its file (unique anchors); in a partly superseded file each superseded variant heading carries the label; the COSMOS file is chosen relative to the report root; every candidate result file must have an explicit status entry or the report stops.
- **Not changed:** F13 (two unused colossus cache folders created; harmless) is left as documented in the review. No committed number moves. The pyHalo v3 run on the Mac started before these fixes at `e54f0cf` and recorded its end commit `daaf422`. Between the two, the only code change was a pure addition to `lenser/uncertainty.py` (D-049), a module the run never imports (checked), so the result is valid and committed as `results/p3b/p3b_information_pyhalo_v3.json`. Under the new F1 rule such a run would have been marked dirty, which is the conservative choice.
- **Srijeet's explanation:** _to fill_

### D-051 | 2026-11-16 | P4 prep | Wider-blur design run (F1 severities), on the Mac
- **Why:** design v3 showed blur up to 0.2 arcsec FWHM barely moves the information, and the Euclid VIS setting (0.16 arcsec, from lenstronomy's ObservationConfig) lies inside that range, so the three F1 rungs cannot yet be chosen to span a real dose-response (P4 open-items proposal 10.2).
- **What:** `configs/p4_design_severities_v5.yaml`: R0 and PSF FWHM 0.2, 0.3, 0.45, 0.6 arcsec (0.6 is good ground-based seeing), all on one new design split (split_id 4, sanity role) so the widths are paired on the same lenses. Descriptive only; no model involved. CPU-only, so it runs on the Mac (D-048).
- **How it will be used:** pick three F1 widths for the pre-registration that span "barely changes" to "information mostly gone", decided before any model is evaluated on them.
- **Srijeet's explanation:** _to fill_

### D-052 | 2026-11-16 | P4 | Pre-registration open items closed (under Srijeet's delegation); build plan
- **Authority:** Srijeet, 2026-11-16: decide the open items without waiting for review, on real formulations, nothing hard-coded, and make sure the test can actually be done. Decisions only in this step; code follows in the next session from `docs/P4_build_plan.md`. Srijeet can overturn any item before the tag; the tag itself still needs an explicit yes.
- **Training (10.1):** three model types, 5 seeds, a fixed 50-epoch budget, selection by validation NLL, and a validation-only adequacy check instead of a 30-versus-50 comparison run (one fewer forking path and less GPU). Only allowed cut if the quota forces one: 3 seeds for the two pretrained models.
- **Severities (10.2):** F1 0.2 / 0.45 / 0.6 arcsec (design v5); F2 noise x2 / x4 / x8; F3 as designed; F5 three abundances with 0.025 as fiducial; F6 at 0.5 and 1 on top of F5-fiducial and applied to ALL classes (interlopers do not care what the lens contains; fallback to the cdm class recorded if pyHalo cannot do it); F7 Euclid VIS and HST F160W. The combined rung is redefined from arbitrary mid levels to an instrument: R4a (Euclid VIS + lens diversity + real galaxies, benchmark substructure) and R4b (R4a + physical subhaloes + line of sight).
- **New yardstick, the prior-aware information limit:** the flat-prior limit does not change when the lens population widens (design v3), because it assumes the lens is completely unknown. The correct limit for an observer who knows the population is S/N^2 = s^T (I + J Sigma J^T)^-1 s, with Sigma the nuisance covariance of the rung's own generating population, read from the simulator settings. It equals the oracle in R0 (same lens in every image, so the fixed-lens cue is legitimate THERE) and tends to the flat-prior limit for a wide population. This makes prediction P-1 measurable against a limit that moves with F3, and explains why near-perfect vortex accuracy in R0 is not by itself dishonest.
- **Test size (10.3):** 2,500 per class per rung; the information limit on all images of R0, F3, F5 and on a fixed first-1,000-per-class subset elsewhere; a script prints the CPU, disk and upload cost before generation, with a stop-and-report rule.
- **Real-galaxy nuisance set (10.4):** `IMAGE_SOURCE_NUISANCE`, reported as minimal (optimistic).
- **Confirmatory family (10.5):** 16 one-sided tests under Holm: C2 (one test, no model) and P-1, P-2, P-3, P-4, P-5 for the 5-seed ensemble of each of the three model types. P-1 is an intersection-union test (accuracy falls AND the confidence gap grows). The gap is defined per true class. Per-rung degradation, calibration and fixes are secondary families. The list will live in a config file and its count is printed by a script.
- **Controls (U8):** lensing-blind logistic floor on a committed feature list, worst group by Einstein-radius tercile, paired flips. No saliency. **U11 (10.6):** separate exploratory report after P5.
- **P3 gate (D-043):** accepted as it stands: the simulator ViT comparison is reported as outside tolerance on the high side with no tested explanation; no P4 choice depends on it, and EMAIL-002 asks for the original files that could test it.
- **Why this serves the paper and the later GSoC proposal:** the ladder generator, the seal, and the information limit become one re-runnable benchmark (a single config renders and seals every rung), which is the reusable piece to offer upstream; the prior-aware limit is the methodological contribution a referee can check from the formula.
- **Srijeet's explanation:** _to fill_

### D-053 | 2026-11-16 | P4 | WP1 and WP4 built; the confidence-gap definition corrected before any evaluation
- **WP1 (prior-aware information limit) built** in `lenser.information`: `prior_aware_snr` (S/N^2 = b^T (I + A Sigma A^T)^-1 b, computed as an augmented least-squares problem so known parameters, Gaussian spreads and flat parameters are handled exactly), `nuisance_prior_from_settings` (each parameter's population variance read from the simulator's own draw rule; unmapped parameters raise), `ideal_observer_accuracy` (Phi(d/2)). Optional in `scripts/p3_information.py` through the config key `prior_aware: true` (older configs give identical results). Tests: dense Woodbury reference, both limits (known population = oracle, flat = projection), monotone in the population width, a mixed known/Gaussian/flat case against an exact reference, a Monte Carlo check that the formula is the separation of the best detection statistic and that Phi(d/2) is the best accuracy, and the settings mapping against the simulator's empirical draws.
- **WP4 (statistics) built** in the new module `lenser.confirmatory`: name-derived resampling seeds, the confidence gap and its paired tests (P-1, P-2, P-4, P-5), exact one-sided McNemar, intersection-union, AUC and the AUC-difference bootstrap (P-3), the exact binomial share test (C2), the frozen-coverage threshold, worst-group and flip summaries, and the lensing-blind floor (image statistics from a config spec; multinomial logistic regression with L-BFGS, no new dependency). Each is tested on synthetic predictions with a known answer.
- **Correction found by the tests:** D-052 defined the gap over images of the TRUE class. For a perfectly calibrated model with classes of unequal difficulty that gap is far from zero (selecting on the outcome); a test with drawn labels shows it. The gap is now taken over images PREDICTED as the class, which is zero in expectation for a calibrated model on every rung and matches the original wording of prediction P-1 ("the gap on vortex predictions"). Accuracy (P-1's other half) stays per true class. `docs/preregistration.md` (draft v2, not frozen) is updated in §4, §5 and §7. No model has been evaluated; nothing else changes.
- **Srijeet's explanation:** _to fill_

### D-054 | 2026-11-16 | P4 | Independent check of WP1 and WP4: findings fixed
- **Verdict of the check:** the prior-aware formula, its units, the settings mapping, the predicted-class gap (D-053), McNemar, the binomial tail, the AUC and the logistic gradient are correct.
- **High, fixed:** the P-3 AUC-difference bootstrap resampled lens-rung rows independently, although the same sealed lens appears on every rung; with four copies of one data set the interval shrank by about half (too optimistic). `auc_difference_test` now takes the lens id of every row and resamples whole lenses with all their rungs, within the lens's true class. Pre-registration §5 (P-3) and §6 say so. Test: copying one data set onto four rungs does not narrow the interval.
- **Medium, fixed:** the singular-value cutoff on the stacked [data; prior] matrix could drop real data directions when one prior variance is tiny but non-zero. The prior-aware limit now scales every column to unit length before the cutoff (the residual does not depend on the scaling). The flat projection is unchanged, so committed results stay reproducible. Test: a variance of 1e-20 gives the same result as a known parameter.
- **Medium, fixed by reporting:** the Gaussian-linear approximation is rough for the source position over its full population spread. New `prior_linearity` (render at plus and minus one population standard deviation against the linear prediction), stored per image as `prior_nonlinearity_max` in prior-aware runs; §4 says the limit is labelled approximate where that is large.
- **Low, fixed:** "equals the oracle in R0" holds for the lens parameters only (the source position varies), reworded in §4 and the learning note; undefined bootstrap resamples now count as not showing the effect; coverage threshold rounds before `ceil` and refuses non-finite input; `auc` and `quantile_groups` refuse non-finite input and ties share a group; the logistic gradient is checked numerically; the settings-mapping test covers all 14 parameters; settings with random source knots raise; `two_class_accuracy` added for the ideal-observer comparison.
- **Srijeet's explanation:** _to fill_

### D-055 | 2026-11-16 | P4 | WP2: line of sight for every class, unknown-clutter treatment in the yardstick, instrument rungs
- **Line of sight for all classes:** with `pyhalo_los_normalization > 0`, pyHalo line-of-sight haloes (field haloes on many planes, two-halo term, negative convergence sheets; no subhaloes) are added to EVERY class from a new random stream `line_of_sight`. The subhalo realization is now always drawn without line of sight, so switching the line of sight on leaves every subhalo, vortex, macro lens, source and exposure unchanged (paired rungs F5 to F6). With normalisation 0 everything is bit-identical to before: re-computed per-image values of the committed `p3b_information_pyhalo_v3` and `p4_design_severities_v5` results match exactly. Earlier code drew line of sight and subhaloes in one realization; no committed result used a non-zero normalisation.
- **Information limit:** `Parts.smooth_lens()` is the reference image without the class's substructure (macro lens + line of sight). A probe showed that treating the line of sight as KNOWN (as the oracle does) leaves the limit unchanged, which would make F6 look harmless by construction. A real observer does not know the interlopers, so the prior-aware limit now adds their image covariance, estimated from `los_samples` other line-of-sight realizations of the same lens (`line_of_sight_columns`; entered into `prior_aware_snr` as extra columns with variance 1/(M-1), i.e. S/N^2 = s^T (N + A Sigma A^T + C_LOS)^-1 s). The oracle, flat and refit measures still hold the line of sight fixed (stated). A finite sample under-estimates C_LOS, so the design run repeats one variant with doubled samples.
- **Instrument rungs:** `instrument_rung_settings` renders on the instrument grid over the R0 field of view (`fov_num_pix`) with pyHalo's cone fixed to the R0 one, so the same seed gives the same lens, subhaloes and line of sight as on the R0 grid (tested). `scripts/p3_information.py` accepts the variant keys `instrument` and `los_samples`.
- **Observation for the record:** the instrument source brightness is magnitude 20, the convention of DeepLenseSim's Model II Euclid script (6-year co-add). A dry run shows the Euclid rungs then carry far more signal than R0. The paper must describe F7/R4 as "DeepLense Model II-like Euclid conditions", not typical survey depth; a fainter-source variant is listed in `docs/later.md` (not in the pre-registered ladder).
- **Design runs (configs committed before running):** `p4_design_los_v1` (F5 fiducial, F6 at 0.5 and 1, convergence check with doubled samples) and `p4_design_r4_v1` (R4a, R4b on the Euclid grid, real galaxies from the VALIDATION pool). Descriptive; no model.
- **Cost noted for WP3:** with line of sight at normalisation 1, one information-limit image takes about a minute on the Mac (multi-plane rendering of several hundred haloes).
- **Srijeet's explanation:** _to fill_

### D-056 | 2026-11-16 | P4 | Independent check of WP2: findings fixed; convergence rule fixed before the design runs
- **Verdict of the check:** no high finding. Confirmed: line of sight off is identical to before; pyHalo with no subhaloes gives line of sight and two-halo haloes only; the separate subhalo and line-of-sight mass sheets add up exactly to those of one joint realization; lenstronomy sorts multi-plane redshifts itself; keeping the image's own line of sight in the reference is the correct Gaussian-marginal choice; the 1/(M-1) scaling is right; a finite M biases the limit upwards (optimistic).
- **Medium, fixed:** the unknown-line-of-sight limit was still moving with M in the reviewer's probe, and no pass/fail rule existed. Now every image reports the limit at nested M (M/4, M/2, M from the same draws, at almost no extra cost); `scripts/p3_information.py` writes the median relative change between M/2 and M per class with a tolerance of 0.05 fixed here, before any run (`LOS_CONVERGENCE_TOLERANCE`). If it is not met, the value is reported as optimistic and the sealed-set runs use a larger M. The design configs (never run) now use M = 64 (nested 16/32/64); the separate doubled-sample variant is dropped.
- **Medium, fixed:** `snr_prior` keeps its meaning (line of sight known); the unknown-line-of-sight value is `snr_prior_los` (+ nested values, + `los_projection_kurtosis`, the excess kurtosis of the clutter along the signal direction as a Gaussianity check). Results record the effective `los_samples` and the rendering grid per variant.
- **Medium/low, documented:** the limit on instrument rungs is computed on the native instrument grid, an upper bound for the resampled images (pre-registration §4).
- **Low, fixed:** pyHalo's negative-convergence sheets now use the realization's own mass range (pyHalo's default is 10^7 to 10^10 whatever the rendered range; identical for the 7/10 used so far, checked: sheets and all lens kwargs equal); docstring corrected (the two-halo term gets no sheet); `validate_config` builds every variant's settings up front (bad instrument or setting names, `los_samples` in config-level overrides) and notes a `los_samples` without line of sight; stronger tests (dense formula check of the line-of-sight covariance, nested samples, convergence rule, instrument variant key, mass-sheet range).
- **Reproducibility, corrected statement:** while re-checking committed results I found that pyHalo-based images can differ in the last digits depending on what the same process computed before (measured: up to about 1e-8 relative, in the refit S/N; oracle and linear S/N about 1e-10), with or without today's changes. So pyHalo results reproduce to about 1e-8 relative, not bit for bit (images without pyHalo do reproduce bit for bit). D-055's "bit-identical" holds for the per-image values checked in the same call order; the general claim is this tolerance. No statistic is affected at this size.
- **Srijeet's explanation:** _to fill_

### D-057 | 2026-11-16 | P4 | Design runs for F6 and R4 committed; the line-of-sight convergence rule failed; corrected estimator
- **Committed:** `results/p4/p4_design_los_v1.json` (F5 fiducial, F6 at 0.5 and 1; Mac, 4.5 h) and `results/p4/p4_design_r4_v1.json` (R4a, R4b on the Euclid grid; started after the docs-only commit `614f41e`, code identical to `9bae9bb`). Descriptive, no model. Also committed: the Kaggle copy of `p3b_information_pyhalo_v3` (`results/kaggle/p3b_information_pyhalo_v3/20261116-1230_618c10a/`) and `results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json` (`scripts/p3b_crosscheck.py`): the 5,000-image run reproduces on a second machine with other Python/numpy/scipy versions within the D-056 tolerance (numbers on `docs/generated/P3b_evidence.md`).
- **The D-056 convergence rule failed** for the unknown-line-of-sight limit in most class/variant cells (page shows each). Per that rule the plug-in values are reported as optimistic. An independent research note (scratchpad `research_los/NOTE.md`, agent-assisted; references not yet through the scripted search, so not citable) and my own independent toy check show why: the plug-in s^T (K + C_hat)^-1 s is biased upwards at every sample size (the quadratic form is convex in C), and a small step from M/2 to M cannot reveal the bias.
- **Corrected estimator (adopted for every later run; POST HOC with respect to the two design runs above, which stay as they are):** inflate the sample covariance by t*, the root of t (1 - theta(t)) = 1 with theta(t) = (1/n) sum_k t lambda_k / (1 + t lambda_k) over the eigenvalues of the K-whitened sample covariance (random-matrix deterministic equivalent); report it beside the plug-in (upper) and a 4-fold cross-fit (conservative). When no finite t* exists the image is flagged "too few samples" instead of reported. Toy check (Gaussian clutter, exact truth): plug-in +0.2% to +19% too high, inflated within 0.5% when finite, flagged when M is too small. Line-of-sight clutter is mildly non-Gaussian (kurtosis on the page), so the inflated value can stay a few percent optimistic; the bracket is reported.
- **New convergence rule (fixed before the re-run):** t* finite for at least 95% of images, signed median change of the inflated value from M/2 to M below 0.02 in size, and cross-fit <= inflated <= plug-in for at least 90% of images. D-056's metric is still reported.
- **Next:** re-run the line-of-sight design with the corrected estimator on Kaggle CPU (Srijeet allowed Kaggle CPU on 2026-11-16 and asked to keep the Mac load moderate), new versioned config.
- **Srijeet's explanation:** _to fill_

### D-058 | 2026-11-16 | P4 | Independent check of the D-057 estimator: fixes before the Kaggle re-run
- **Verdict of the check:** the random-matrix inflation (t (1 - theta(t)) = 1), the K-whitening, the flat-parameter projection and the root finding are correct; toys with exact truth show the inflated value unbiased within Monte Carlo error.
- **High, fixed:** a run would have crashed at the very end if every image of a class was flagged or the samples were few (empty summary; NaN in strict JSON). Summaries of empty sets are now null, convergence dictionaries hold no NaN, `condition_number_max` uses `nanmax`, and `los_samples` must be 0 or at least 16 (checked before any work).
- **Medium, fixed:** the cross-fit averaged per-fold ratios whose denominators come from few held-out samples, which biases it upwards (E[1/sqrt(X)] > 1/sqrt(E[X])). It is now pooled over folds, mean(f^T b) / sqrt(mean variance), with at least 8 held-out samples per fold (otherwise reported as missing).
- **Medium, rule changed BEFORE the re-run (no result of it exists):** criterion (iii) of D-057 asked for cross-fit <= inflated <= plug-in in at least 90% of IMAGES. The check showed a correct estimator can fail that through cross-fit noise alone (80-82% in a Gaussian toy). It now compares the CLASS MEDIANS; the per-image share is still reported. Criteria (i) and (ii) unchanged.
- **Medium, fixed:** the tests could not see a missing K-whitening or a mis-scaled t* (their effect on the S/N is small unless samples are scarce). A new exact algebraic test (dense K^-1/2, t* from those samples, dense formula with that t*) fails for both deliberate bugs and passes for the code (mutation check run).
- **Low, fixed:** flat-parameter columns are normalised before their cutoff (as in prior_aware_snr); negative or NaN prior variances raise; bisection steps reduced (cost negligible, about 50 ms per image).
- **Srijeet's explanation:** _to fill_

### D-059 | 2026-11-16 | P4 | WP3: the sealed shift ladder (generator, sealing, cost estimate) and the final-model splits
- **Ladder config** `configs/p4_ladder_v1.yaml`: the 21 rungs of pre-registration §3 (R0; F1 0.2/0.45/0.6 arcsec; F2 noise x2/x4/x8; F3 small/medium/large; F4 COSMOS twin and real galaxy, TEST galaxy pool (bucket 9); F5 pyHalo 0.025/0.05/0.1; F6 line of sight 0.5/1; F7 Euclid VIS, HST F160W; R4a, R4b), 2,500 per class per rung, base seed 20261201, split 4. Which rungs get the information limit on all images and which on the first 1,000 per class, with which nuisance set, and the cost budget are in the same file.
- **Registered** (`configs/split_registry.yaml`): final-model train (split 0), validation (1), domain-adaptation target (2, unlabelled, role train), validation sets for the shift fixes (3), the sealed R0 test set (4) with every rung as a test pairing of it, and a timing split (5, sanity) used only by the cost estimate. Distinct split ids give disjoint image seeds by construction; content hashes are kept for the hash check against training data.
- **Code:** `lenser.ladder` (config validation incl. registration of every rung as a pairing of R0; rung settings; rendering as the models see the images: noisy, R0 grid, instrument rungs resampled, per-image min-max, float16; scalar parameters and content hashes per image) and `scripts/p4_ladder.py` (`estimate`, `generate`, `seal`). Each rung is its own sealed set `data/sealed/p4_ladder_v1__<rung>/` (one top-level folder per rung, so its `SEAL.json` is committed under the existing `.gitignore` rule). Generation is resumable block by block; a block made with other code, config or packages stops the run; sealing requires every block complete and from one code state.
- **Plan detail settled here:** classes a factor does not change are re-rendered rather than linked; with the same seeds they are bit-identical to R0's (tested), so the pre-registered "re-use" holds in content and every rung stays self-contained.
- **Tests** on a tiny ladder: pairing image by image (same lens parameters; unchanged classes bit-identical; changed classes differ), instrument images on the R0 grid, resume of a deleted block reproduces it exactly, sealing catches a one-bit change and refuses incomplete or mixed sets, registration enforced.
- **Next:** the cost estimate (single process on the Mac, timing split only), then generation on Kaggle CPU sessions if within budget; otherwise stop and report.
- **Srijeet's explanation:** _to fill_
