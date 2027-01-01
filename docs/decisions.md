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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** We chose Python 3.11 as the language version, the uv tool to build the project's isolated environment, and hatchling to package the code from the `src/` folder. It is like picking a well-supported, slightly older model of a tool so that the scientific add-ons we need later are more likely to fit; the `src/` layout makes the tests use the installed package rather than stray files lying around. The entry openly flagged that Kaggle's Python version and the lensing packages' requirements were still unchecked at that point (D-031 later widened the range).

### D-002 | 2026-11-15 | P0 | Minimal core dependencies
- **Decision:** P0 depends only on numpy and pyyaml (+ pytest for dev). torch, lenstronomy, pyHalo are added in P2/P3 with their own entries.
- **Why:** every dependency is something to explain and a thing that can break CI; add only when needed.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** At the setup stage the package depends only on numpy and pyyaml, with pytest for testing; heavier libraries such as torch, lenstronomy and pyHalo join later, each with its own entry. Every dependency is something we must be able to explain and something that can break the automatic checks, so we only pack what the trip actually needs.

### D-003 | 2026-11-15 | P0 | Provenance stamp and the results writer
- **Decision:** `lenser.provenance.collect()` records commit, dirty flag, seed, full config + its SHA-256, dataset version, Python and package versions, UTC time. `lenser.results_io.write_results()` is the only way to write results; it refuses a dirty git tree unless `allow_dirty=True`, writes atomically, and rejects NaN.
- **Why:** rules 1 and 7. A result from uncommitted code cannot be reproduced, so it must never reach the paper; `make_macros.py` refuses dirty results a second time.
- **Detail (revised after the P0 audit, see D-011):** "dirty" = edited tracked files, OR untracked files in code folders (`src/ scripts/ kaggle/ configs/ notebooks/`), OR an untracked/edited entry-point script (recorded with its SHA-256). Untracked files elsewhere, such as the new results file, do not count. There is no environment-variable override: Kaggle jobs run from a real git checkout, so the commit is always read from git.
- **Known limitations (accepted):** untracked code hidden by `.git/info/exclude` or by a `.gitignore` pattern (e.g. `build/`) is not counted as dirty; an untracked script could name a committed script as its `entry_point`. Both need deliberate misuse; the audit re-runs scripts from a clean clone, which would expose them.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Every result is saved with a provenance stamp, a kind of receipt listing the exact code commit, whether the code had uncommitted edits (called dirty), the seed, the full config and the package versions; one writer function is the only way to save results, and by default it refuses dirty code. A number made from code nobody can check out again cannot be reproduced, so it must never reach the paper, and the macro script refuses such results a second time. The entry also lists two known loopholes, both of which need deliberate misuse and would be exposed by re-running from a clean copy.

### D-004 | 2026-11-15 | P0 | Leakage check by content hash (exact duplicates only)
- **Decision:** `lenser.hashing.array_sha256` fingerprints dtype + shape + values; `assert_disjoint` fails if any two splits share a fingerprint or an ID.
- **Why:** rule 4. **Limitation:** catches exact duplicates only. Near-duplicates are prevented by construction (disjoint seeds and source galaxy IDs, also checked with `assert_disjoint` on the ID lists). A near-duplicate check (e.g. perceptual hash) can be added in P2 if the data needs it.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** To prevent data leakage (the same image sneaking into both training and test data, like a student seeing the exam questions in the homework), every image gets a content fingerprint, a hash of its type, shape and values, and a check fails if any two splits share a fingerprint or an ID. This only catches exact copies; near-copies are prevented by construction, because splits use different random seeds and different source galaxies, and those ID lists are checked the same way.

### D-005 | 2026-11-15 | P0 | Seal mechanism: tags + manifest read from the tag
- **Decision (revised after the P0 audit):** sealed sets carry a committed `SEAL.json` (file hashes; data files stay out of git). `open_sealed_set()` requires tag `prereg-v1`, then tag `models-frozen-v1` on a **strictly later** commit that descends from it, then HEAD descending from the freeze tag; model hashes come from `models/FROZEN_MANIFEST.json` **as stored at the freeze tag** (paths must stay inside `models/`); set files must match `SEAL.json`, and `SEAL.json` must match **its copy at `prereg-v1`**. Models are loaded only through `frozen_model_path()`, which re-hashes the file. `.DS_Store` files are ignored inside sealed folders.
- **Why:** rules 2-3. Reading manifest and seal from tags (not the working tree) means editing them afterwards cannot sneak a retrained model or a re-sealed, tampered test set past the check (both tested).
- **Limitation:** someone can still delete and re-create a tag (`git tag -f`), or tamper with data, re-seal and commit before the tag. Defence: tags are pushed to GitHub at once and never moved (CLAUDE.md rule 3); a check comparing local tags with GitHub's and tag dates with result dates is planned for P4 (`docs/HANDOFF.md`).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Test sets are sealed like a tamper-evident envelope: a committed `SEAL.json` lists the hash of every file, and the opening function refuses unless the pre-registration tag exists, the model-freeze tag sits on a strictly later commit, and both the seal and the model list match the copies stored at those tags. Reading these lists from the git tags rather than from the current files means nobody can quietly swap in a retrained model or a re-sealed test set afterwards. The remaining hole is moving or re-creating a tag, which is why tags are pushed to GitHub at once and never moved.

### D-006 | 2026-11-15 | P0 | Bibliography check: arXiv + Crossref, no ADS
- **Decision:** `scripts/verify_bib.py` requires an arXiv ID or DOI on every entry; `--online` resolves them and compares titles.
- **Why:** rule 5. NASA ADS needs a personal API token; arXiv and Crossref are open. If an ADS check is wanted later, add it with a token kept outside the repo.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Every bibliography entry must carry an arXiv ID or a DOI (a permanent identifier for a paper), and an online check looks each one up and compares the titles. We use arXiv and Crossref because they are open; NASA ADS needs a personal token, so it is left out for now. This makes an invented or mistyped reference fail automatically instead of relying on anyone's memory.

### D-007 | 2026-11-15 | P0 | Language check with claim markers
- **Decision:** `scripts/check_language.py` fails on rule-12 phrases, and allows rule-6 phrases ("outperforms", "state of the art", "the first", ...) only with a `% claim:Cxxx` marker whose row in `docs/claims.md` is PASS.
- **Why:** turns two wording rules into something CI can check. Scans `paper/` and `README.md` only (CLAUDE.md and the brief necessarily contain the words).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A script scans the paper and the README for banned phrases and allows strong comparative wording only when a claim marker points to a row in `docs/claims.md` marked PASS. This turns two wording rules into something the automatic checks can enforce, like a spell checker that also knows which boasts have been earned. The rules file and the brief are not scanned, because they must contain the banned words in order to list them.

### D-008 | 2026-11-15 | P0 | Kaggle job template
- **Decision (revised after the P0 audit):** `kaggle/jobs/_template/` = `kernel-metadata.json` + `launch.py` + `job.py`. `launch.py` (pushed to Kaggle) clones into `/tmp/Lenser` with a read-only `GITHUB_TOKEN` Kaggle Secret sent as an HTTP header, checks out the full pinned commit, installs, and runs `job.py` **from that checkout**. `job.py` restores matching checkpoints from an attached previous run, runs pending chunks, stops before `MAX_SECONDS`, then writes `results.json`. The same `job.py` runs locally for tests.
- **Why:** rule 9: pinned commit = reproducible (and the job code is guaranteed to be the pinned code); chunks = resumable when Kaggle kills a session; chunks carry a stamp (config hash, seed, commit, uncommitted-edits fingerprint, dataset version) so stale or dirty-code chunks are never mixed into a clean result; the token is passed through git's `GIT_CONFIG_*` environment variables, so it is not in any saved file, URL, command line or error message, and `results/kaggle/**/*.log` is gitignored as a second guard.
- **Open:** a private repo needs that token (HANDOFF open question 2). Kaggle paths and time limit are unverified until the first smoke job (`kaggle/jobs/README.md`).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Heavy jobs on Kaggle follow a template: a small launcher clones the repository at one pinned commit, installs it and runs the job script from that checkout, and the job works in resumable chunks that stop before the time limit. Pinning the commit means the run can be repeated exactly, and stamping each chunk with its config, seed, commit and code state means a chunk from different or edited code is never mixed into a clean result, like refusing to bind pages from two different drafts into one book. The access token travels only through environment variables, so it never lands in a saved file, URL, command line or log.

### D-009 | 2026-11-15 | P0 | Commit identity and attribution guard
- **Decision:** all commits as `bytes06runner <cybrobasics@gmail.com>`; no co-author trailers or AI-tool names; `tests/test_repo_hygiene.py` scans tracked files and the commit log.
- **Why:** Srijeet's instruction: the repo's contributor list must show only Srijeet.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Every commit is made under the one project identity (bytes06runner) with no co-author lines or tool names, and a test scans the tracked files and the commit history for them. This follows Srijeet's instruction that the repository's contributor list shows only him, and the test makes sure a slip is caught automatically rather than by luck.

### D-010 | 2026-11-15 | P0 | Paper build without LaTeX
- **Decision:** `make paper` always runs macros, language check and bib format check; it builds the PDF only if `latexmk` exists (it does not on the Mac today).
- **Why:** the checks matter from day one; the PDF matters from P7. Install a TeX distribution before P7.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The paper command always runs the checks (number macros, language check, bibliography format) but builds the PDF only if LaTeX is installed, which it was not on the Mac at the time. The checks protect us from day one, while the PDF only matters at the paper stage, so a TeX installation is due before P7.

### D-011 | 2026-11-15 | P0 | Fixes from the first P0 audit
- **Decision:** the independent audit (`docs/audits/P0_audit_round1.md`, run on commit `7e564bc`) found 12 FAIL rows. All were fixed rather than accepted:
  seal anchored in git (committed `SEAL.json`, compared with the copy at `prereg-v1`); untracked code and uncommitted entry scripts count as dirty; the `LENSER_GIT_COMMIT` override was removed; `make_macros` requires committed, unedited results files whose commit is an ancestor of HEAD, and provenance values are type-checked; Kaggle chunks are stamped and stale ones refused; job code runs from the pinned checkout; the token is no longer saved anywhere; the brief copy's leftover product name was replaced and the hygiene test now checks commit identity and catches it; stale docs were corrected.
  Also fixed: strict prereg-before-freeze order, manifest paths restricted to `models/`, `.DS_Store` ignored in seals, stricter bibliography title match plus first-author check, line-break-proof language check, LaTeX escaping of `{ } ^ ~`, and the test that changed the working directory.
- **Why:** rule 8 / verification protocol: FAIL items are fixed and the audit re-run before asking for approval.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The independent audit of the setup phase found 12 failing rows, and every one was fixed rather than accepted. The main fixes: the seal was anchored in git, untracked code now counts as dirty, the override that let a run declare its own commit was removed, Kaggle chunks are stamped and stale ones refused, and the token is no longer saved anywhere. This follows the verification rule that failures are fixed and the audit re-run before asking to move on, like a building inspection that must be passed again after the repairs.

### D-012 | 2026-11-15 | P0 | Fixes from the second P0 audit
- **Decision:** round 2 (`docs/audits/P0_audit_round2.md`, commit `bf23c0b`) confirmed the round-1 FAILs fixed and found three new defects, all fixed: (1) checkpoint stamps now include a fingerprint of uncommitted edits and the dataset version, so chunks from dirty code are not reused after reverting; (2) the Kaggle launcher passes the token via `GIT_CONFIG_*` environment variables and never prints the clone command, so a failed clone cannot leak it into the run log; (3) the seal addresses tags by their full name `refs/tags/<name>` (after round 3: looked up exactly with `git show-ref --verify`), so a same-named branch or ref cannot shadow them. Also: the language check sees through LaTeX `~` and `\-`; doc slips corrected.
- **Accepted (documented, not fixed):** see the limitations in D-003 and D-005; the Kaggle paths and time limit stay unverified until the first smoke job.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The second audit confirmed the earlier fixes and found three new defects, all fixed: chunk stamps now also fingerprint uncommitted edits and the dataset version, the Kaggle launcher can no longer leak its token into a log, and tags are looked up by their full name so that a branch with the same name cannot impersonate them. The known limitations described in D-003 and D-005 were accepted and documented rather than fixed.

### D-013 | 2026-11-15 | P0 | Low-severity fixes after the round-3 audit
- **Decision:** round 3 (`docs/audits/P0_audit.md`, commit `aa927e8`) passed with no FAIL rows and listed five low defects. Fixed after that audit, each with a test: exact tag lookup via `git show-ref --verify`; `worktree_fingerprint` handles odd file names and dangling symlinks; language check also catches `out-performs`, `state\ of\ the\ art`, `out{}performs`; stale stamp wording; `DATASET_VERSION` must carry the data checksum (documented in `job.py` and `kaggle/jobs/README.md`).
- **Not audited yet:** these five small changes were made after round 3. The next phase's audit covers them.
- **Still accepted:** the language check cannot see through arbitrary LaTeX macros (e.g. `\emph{out}performs`) or comment-split lines; human review of the paper remains necessary.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The third audit passed with no failing rows and listed five low-severity defects, which were fixed afterwards, each with a test: exact tag lookup, safer handling of odd file names, and more disguised spellings caught by the language check. Because these small changes came after that audit, the next phase's audit covers them. The language check still cannot see through every LaTeX trick, so a human still has to read the paper.

### D-014 | 2026-11-15 | P1 | Literature search as scripts with dated results
- **Decision:** the search is `scripts/lit_search.py` (arXiv API, queries in `configs/p1_lit_search.yaml`, 3 s pause per request), `scripts/fulltext_scan.py` (PDF keyword counts with per-file SHA-256; PDFs cached in gitignored `data/cache/p1_pdfs/`) and `scripts/upstream_scan.py` (DeepLense repo at a pinned commit, checkout kept outside this repo). `scripts/p1_report.py` writes every count to `docs/generated/P1_evidence.md`; a test fails if that page is stale.
- **Why:** rule 1 (counts in docs come from scripts) and reproducibility of a novelty claim. Web searches cannot be scripted reproducibly, so their queries are logged in `docs/novelty_check.md` and any papers they surfaced were added by ID to the scripted search.
- **Not done:** NASA ADS (needs a token); see the limits section of `docs/novelty_check.md`.
- **New dependency:** `pypdf` as optional extra `[lit]`, only for `fulltext_scan.py`; CI does not need it.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The literature search is done by committed scripts: one queries arXiv using queries stored in a config, one counts keywords in the PDFs and records each PDF's fingerprint, one scans the DeepLense repository at a pinned commit, and a report script writes every count to a generated page that a test keeps up to date. A claim that nobody has done something is only as good as the search behind it, so the search must be repeatable like a lab protocol. Web searches cannot be scripted, so their queries are logged, and any paper they turned up was added to the scripted search by its ID.

### D-015 | 2026-11-15 | P1 | Screening and its one amendment
- **Decision:** screening categories are recorded in `configs/p1_screening.yaml`; unlisted hits are "off-topic on title screen" and listed by title in the evidence page. After the final run, the off-topic list was re-read in full and four papers were moved to "related" after reading their abstracts; the amendment is written in the config header.
- **Why:** screening is judgement; recording it (and its change) lets a reviewer disagree with specific decisions.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Screening means sorting search hits into relevant and not relevant; the categories are stored in a config, unlisted hits count as off-topic, and when the off-topic list was re-read in full, four papers were moved to related after reading their abstracts, with that amendment written into the config. Screening is a judgement call, so writing it down lets a reviewer disagree with a specific decision instead of having to trust us.

### D-016 | 2026-11-15 | P1 | Bibliography generated from arXiv metadata
- **Decision:** `scripts/make_bib.py` builds `paper/refs.bib` from the committed arXiv metadata of screened papers (keys `surnameYEAR[a|b]`); a test fails if it is stale. `verify_bib.py --online` now also accepts compound surnames (whole-word suffix, e.g. "Diaz Rivero" vs "Rivero") and journal titles that drop a lead-in before a colon; bare substrings still fail. The online check pauses 3 s between entries.
- **Why:** rule 5 with no hand-typed entries. The two relaxations were driven by three real mismatches between arXiv and Crossref records (all genuinely the same papers), and are covered by tests that also keep the round-2 "Dark Matter"-substring attack failing.
- **Limit:** workshop papers without arXiv ID or DOI (DeepLense ML4PS papers) cannot be cited until found on ADS.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The bibliography file is generated by a script from the stored arXiv metadata of screened papers, never typed by hand, and a test fails if it is out of date. The online check was relaxed in two narrow ways (compound surnames, and journal titles that drop a lead-in before a colon) because three real records differed between arXiv and Crossref for the same papers, while tests keep fake partial matches failing. Workshop papers with no arXiv ID or DOI cannot be cited until they are found on ADS.

### D-017 | 2026-11-15 | P1 | Quotes are checked by a test
- **Decision:** in `docs/related_work.md` and `docs/novelty_check.md`, double quotes are reserved for evidence. `tests/test_p1_docs.py` checks each quote (4+ words) appears verbatim in a stored abstract or full-text snippet, is under 15 words, and that every cited key exists in `refs.bib`. Emphasis uses italics instead.
- **Why:** rule 5 requires quoted evidence; the test catches quotes that are not verbatim in a stored source. The 15-word limit keeps quotes as short evidence, not reproduction.
- **Revised after the P1 audit (D-018):** the first version missed quotes split across lines, quotes under 4 words, and did not check that a quote comes from the paper it is credited to.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** In the literature documents, double quotes are reserved for evidence, and a test checks that each quote appears word for word in a stored abstract or full-text snippet, stays under 15 words, and that every cited key exists in the bibliography. It works like a fact-checker comparing every quotation against the original page. The P1 audit later found gaps in this version (quotes split across lines, very short quotes, and quotes credited to the wrong paper), which D-018 closed.

### D-018 | 2026-11-15 | P1 | Fixes from the P1 audit
- **Decision:** the P1 audit (`docs/audits/P1_audit.md`, commit `667116a`) passed the gate and supported the verdict, with no FAIL rows. Its medium findings were fixed rather than accepted: (D1, D2) `tests/test_p1_docs.py` now checks quotes of 2+ words, also across line breaks, against the stored text of the paper cited in the same table row or paragraph, and blockquotes against the project brief; (D3) full-text keys now equal the `refs.bib` keys, enforced by a test. Also: `fulltext_scan.py` counts both readings of line-break hyphens; `lit_search.py` fails on arXiv error responses; `verify_bib.py` retries network calls and reports a final network failure instead of crashing; four papers the audit found were added through a v2 search config; the reading depth, unstored web sources and the upstream file-type scope are now stated.
- **Versioning:** committed configs are never edited, so the fixes created `configs/p1_lit_search_v2.yaml` (same queries + four IDs) and `configs/p1_fulltext_scan_v2.yaml` (renamed keys + four papers); results in `results/p1/*_v2.json`. v1 files stay as history.
- **Re-check:** `docs/audits/P1_recheck.md` (commit `b3de4d3`) confirmed D1-D3, R11, C006 and the v2 process; its three low wording FAILs (Susmit Neogi README, Lens-LeJEPA setting, refs.bib sentence) and the test gaps below were fixed afterwards.
- **Also fixed after the re-check:** the quote test now also reads curly double quotes, has no length cap and checks 1-word quotes.
- **Accepted (low):** in a row citing several keys, a quote passes if it is in any of them (rows are kept to one quoted paper where possible); `fulltext_scan.py` can undercount by one when a single paper needs both hyphen readings (never a false zero); audit D6 (PDF cache is reused without re-checking, and arXiv PDFs are fetched without a version, so a re-run after a new arXiv version can give a different SHA-256 with no warning: the stored SHA-256 is what identifies the text we scanned); audit D8 (the colon rule in `verify_bib.py` could let a short generic bib title such as *A review* match a different paper; titles come from arXiv metadata, so the risk is low).
- **Accepted (low):** bib keys can change if a new paper with the same first author and year is screened in (keys are regenerated and checked by tests, but old references to a key would need updating).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The P1 audit passed the gate with no failing rows, and its medium findings were fixed anyway: the quote test now checks even very short quotes, across line breaks, against the specific paper cited next to them, and the full-text keys now match the bibliography keys. Because committed configs are never edited, the fixes went into new v2 configs and results while the v1 files stay as history, like a lab notebook where you add a new page instead of erasing the old one. Several small weaknesses were accepted and written down with their reasons.

### D-019 | 2026-11-15 | P2 | P2 started (Account B); research first
- **Decision:** P2 started on Srijeet's instruction in the Account B session of 2026-11-15, after a wide research pass. The instruction was given in chat, not as a separate "P1 approved" message; quoted: *"try to improve our work, improve the scientific knowledge, the mathematical intuition, and everything. And yeah, work."* If that was not meant as P1 approval, nothing done here is irreversible: it is research notes, a learning notebook and a source-check script.
- **What the research changed:** the official Model I-III links are dead, and the simulator's code differs from its READMEs in ways that matter for our study (`docs/research/P2_findings.md`).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Phase P2 was started on Srijeet's chat instruction, which was not an explicit P1 approval, so the entry quotes it and notes that nothing done under it is irreversible (research notes, a learning notebook and a source-check script). The research changed the picture: the official download links for Models I to III are dead, and the simulator's code differs from its READMEs in ways that matter for this study. Recording the ambiguity lets Srijeet confirm or overturn it later.

### D-020 | 2026-11-15 | P2 | `sim` extra: lenstronomy pinned exactly
- **Decision:** new optional extra `sim` = `lenstronomy==1.14.3`, astropy, scipy, matplotlib, and nbformat/nbclient/ipykernel (to execute the notebook headless). CI still installs only `[dev]`; tests that need astropy use `pytest.importorskip`.
- **Why:** image pixels depend on lenstronomy's numerics, so its version is part of the data's identity (rule 7); an exact pin means a version bump is a deliberate decision. 1.14.3 is the current release and lists Python 3.11-3.13 (PyPI metadata, checked 2026-11-15). DeepLenseSim pins 1.9.2, which predates renamed arguments its code uses, so its pin cannot simply be copied.
- **Alternatives:** lenstronomy 1.9.2 (matches DeepLenseSim, but old and needs old dependencies); deeplenstronomy (another simulation wrapper; extra layer to explain).
- **Not yet:** pyHalo (needed for line-of-sight halos, rung R3) is added when that rung is built, with its own entry.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A new optional install group, `sim`, pins the lensing simulator lenstronomy to one exact version, plus a few helper packages. The pixel values of a simulated image depend on lenstronomy's numerics, so its version is part of the data's identity, like a recipe that names the exact oven; an exact pin means any upgrade becomes a deliberate, recorded decision. DeepLenseSim's own pin could not simply be copied, because that older version predates arguments its code uses.

### D-021 | 2026-11-15 | P2 | Data strategy (PROPOSED; needs Srijeet's choice)
- **Situation:** every documented Model I-III download link returns 404 (`docs/generated/P2_evidence.md` E1). Copies exist only as third-party Kaggle uploads with no licence or provenance. The code that made Models II and III, as committed, adds no noise (H1), and the Model III data was made with code that is not in the repository.
- **Proposal:** (1) primary data from our own seeded simulator that reproduces DeepLenseSim Model I by default and exposes each realism factor and each documented quirk as a switch; (2) optionally, one Kaggle mirror of the GSoC Common Test I data, downloaded once with Srijeet's OK, checksummed, used only for the P3 comparison with published numbers; (3) EMAIL-002 to ML4SCI asking for current links and the generating code version.
- **Proposed P2 gate amendment:** for Model I-III, *availability documented (links dead) + the chosen substitute checksummed* replaces *official files checksummed*. Srijeet decides; until then the original gate stands.
- **Why:** rules 4 and 7 need seeds and disjoint splits, which the official data cannot provide (no seed is set anywhere in DeepLenseSim). A factor-by-factor ladder needs a simulator we control anyway.
- **Cost:** CPU simulation (no GPU). A committed timing run will precede any Kaggle estimate (rule 9).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** This was a proposal, not a decision: the official DeepLense Model I to III downloads are gone, the only copies are third-party uploads with no licence or provenance, and the committed code for Models II and III adds no noise. So we proposed our own seeded simulator that reproduces Model I and exposes each realism factor as a switch, one Kaggle copy for comparing with published numbers, and a draft email to ML4SCI. A controlled study needs seeds and disjoint splits, which the official data cannot provide, and a step-by-step shift ladder needs a simulator we control anyway, like a lab growing its own samples instead of buying unlabelled ones; Srijeet's choice is recorded in D-024.

### D-022 | 2026-11-15 | P2 | Source check as a script, plus a generated evidence page
- **Decision:** `scripts/p2_source_check.py` (config `configs/p2_source_check.yaml`) records link status, DeepLenseSim file hashes and code patterns at a pinned commit, repository licences, the Einstein-radius comparison and a seeded mass-function draw. `scripts/p2_report.py` renders `docs/generated/P2_evidence.md`; a test fails if that page is stale.
- **Why:** rule 1. The findings in `docs/research/P2_findings.md` point to evidence sections instead of typing numbers, and anyone can re-run the check (links may change).
- **Bug caught while writing it:** PyYAML (YAML 1.1) reads `1.0e12` as a *string*. The config uses `1.0e+12`; the script casts to float anyway, and a test guards both.
- **Limits:** the pattern checks are static code reading (the simulator was not run); a pattern's line number can move if upstream changes, which is why the commit is pinned.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A script records the evidence behind the P2 findings (link status, file fingerprints and code patterns of DeepLenseSim at a pinned commit, licences, and a couple of physics cross-checks), and a report script renders it into a generated page that a test keeps up to date. The findings note points to these evidence sections instead of typing numbers, so anyone can re-run the check when links change. Writing it caught a real trap: the YAML reader treats a number written like 1.0e12 as text, so the config uses another spelling and a test guards against it.

### D-023 | 2026-11-15 | P2 | Learning notebook is not evidence
- **Decision:** `notebooks/P2_lenstronomy_tour.ipynb` is committed *with outputs* so it can be read without running it. Its printed numbers are illustrations, not results: none may be copied into docs or the paper (rule 1). It is seeded and re-executable (`nbclient`).
- **Why:** the brief asks for a notebook of about 10 images changing one setting at a time. Saved outputs make the GitHub view useful.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The learning notebook is saved with its outputs so it can be read on GitHub without running it, but its printed numbers are illustrations only and may never be copied into the docs or the paper. It is seeded and can be re-run. Think of it as a textbook diagram, not a measurement.

### D-024 | 2026-11-15 | P2 | Data strategy chosen: own seeded simulator + one Kaggle copy (resolves D-021)
- **Decision (Srijeet, 2026-11-15, chat: "Simulator + Kaggle copy"):** primary data come from `lenser.sim.deeplense_like` (a seeded re-implementation of DeepLenseSim Model I with every setting and quirk as a switch); one third-party Kaggle mirror of the GSoC Common Test I data (`lumijek/deeplense`) is downloaded once, inventoried and used only to compare P3 with published numbers. EMAIL-002 stays a draft until Srijeet decides.
- **Simulator design:** per-image `SeedSequence(base_seed, (split_id, class_id, index))` (disjoint splits by construction, rule 4); one child stream per ingredient so switching a factor gives *paired* images; DeepLenseSim defaults checked by tests; presets `deeplensesim_model_I` (quirks kept) and `model_I_corrected` (textbook Einstein radius, single noise draw, Poisson subhalo count). Explained in `docs/learning/P2_simulator_walkthrough.md`.
- **Why the mirror `lumijek/deeplense`:** the oldest of the same-size uploads found (Feb 2024), with the folder layout of the Common Test I data; no mirror states a licence or provenance, so the choice is otherwise arbitrary and is recorded.
- **Cost:** timing run (`docs/generated/P2_evidence.md` E6) puts a Model-I-sized set at a fraction of a CPU-hour, but its float32 size is several GB; full sets will be generated inside the Kaggle job that uses them (P3), from a committed config, rather than stored or uploaded.
- **Proposed P2 gate reading:** simulator data = committed config + generator results (file hashes, image-hash digest, disjointness check); Kaggle copy = per-file SHA-256 manifest. Official Model I-III = documented unavailable. Still for Srijeet to confirm.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet chose the simulator plus one Kaggle copy: the main data come from our seeded re-implementation of DeepLenseSim Model I, with every setting and quirk as a switch, and one third-party Kaggle mirror is used only to compare P3 with published numbers. Each image gets its own seed derived from its split, class and index, so splits are disjoint by construction, and each ingredient (lens, source, noise and so on) has its own random stream, so changing one factor gives paired images that differ only in that factor, like photographing the same scene with and without a filter. The particular mirror was picked as the oldest same-size upload, and the choice is recorded because no mirror states a licence or provenance.

### D-025 | 2026-11-15 | P2 | Handling third-party data safely
- **Decision:** downloaded archives live in `data/raw/<name>/` (gitignored) and are extracted into their own `extracted/` folder; `scripts/p2_inventory.py` runs with `python -I` and loads arrays with `allow_pickle=False` (a pickled `.npy` can execute code when loaded; such files are refused and listed). The per-file SHA-256 list is committed under `data/manifests/` so any later copy can be compared file by file.
- **Why:** rule 11 (record what we use) and basic safety for files whose origin we cannot verify.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Downloaded third-party archives go into their own gitignored folder, and the inventory script runs in isolated mode and loads arrays with pickling disabled, because a pickled numpy file can run code when it is opened; such files are refused and listed. A committed per-file fingerprint list lets any later copy be compared file by file. It is basic hygiene for files whose origin we cannot verify, like opening unknown mail with gloves on.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The P2 audit found no high-severity defect but some failing and unclear rows, and the gate as written was not met because the official data cards could not be completed. The failures were fixed: the notebook's noise now has its own seeded generator, overstated wording was softened, and an append-only split registry now ensures a seed and split pair is reused only for a declared pairing with a test split, never for training or validation. A few low items were accepted with reasons, and the gate reading and the P1 approval were left for Srijeet to confirm.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A focused re-check of the P2 fixes found one stale handoff and confirmed the earlier failures fixed. The split registry was tightened further: roles must match split names, append-only is tested against the file's git history, every pairing must point to an existing test entry with the same seeds, and seeds must be real integers. These guard rails work like a sign-in sheet for random seeds that cannot be rewritten, and the P4 audit must look at the registry again before any test set is sealed.

### D-028 | 2026-11-15 | P2 | P2 closed under the amended gate reading
- **Decision (Srijeet, chat, 2026-11-15: "Yes, close P2"):** the P2 gate is met by (a) the simulator data inventory: committed configs plus generator results with file SHA-256s, an image-hash digest and the split-disjointness check (`results/p2/generate_timing_v1.json`; every later generation run adds its own); (b) the Kaggle-copy manifest (`data/manifests/kaggle_lumijek_deeplense.sha256`, `results/p2/inventory_kaggle_lumijek_deeplense.json`); (c) official Model I-IV documented as unavailable (`docs/generated/P2_evidence.md` E1, data cards). This supersedes the original wording *dataset inventory complete and checksummed* for P2 only. It resolves audit F1 and the gate questions of D-021 and D-024.
- **Still open:** D-019 (whether the earlier instruction was P1 approval); the "Srijeet's explanation" fields.
- **Consequence:** P3 must commit and register its training/validation generation config (`configs/split_registry.yaml`) before training, and its results carry the generator checksums.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet closed P2 under an amended gate reading: the gate is met by the simulator's committed configs and generator results (with fingerprints and the disjointness check), the Kaggle copy's checksum manifest, and documented evidence that the official Model I to IV files are unavailable. You cannot checksum files that no longer exist, so the gate was reworded to what can honestly be checked. As a consequence, P3 must register its training and validation generation config before training.

### D-029 | 2026-11-15 | P3 | Kaggle jobs get the code from a git bundle (no GitHub token)
- **Decision:** P3 job launchers (`kaggle/jobs/p3_*/launch.py`) clone the repository from `lenser.bundle`, a git bundle (the history of `main` in one file) stored in the **private** Kaggle dataset `srijeetbanerjee/lenser-src`. Each launcher checks out its `PINNED_COMMIT`, verifies it, installs from that checkout and runs `job.py` from it, as in D-008. Before pushing a job, refresh the bundle so it contains the pinned commit: `git bundle create <dir>/lenser.bundle main`, then `kaggle datasets version -p <dir> -m "<commit>"`.
- **Why:** a Kaggle Secret (needed for the token route of D-008) can only be created in the Kaggle web editor. The bundle keeps everything else: a real git checkout, exact commit, provenance read from git, and no credentials anywhere.
- **Credentials:** the Kaggle API credentials stay in `~/.kaggle` on the Mac and are never written into the repo. A token pasted in chat on 2026-11-15 was not stored or used; rotating it is recommended.
- **Compute rule (Srijeet, 2026-11-15):** big tasks run on a Kaggle **GPU** (T4: `kaggle kernels push --accelerator NvidiaTeslaT4`), never on a Kaggle CPU session; small tasks and downloads may run on the Mac. Srijeet gave standing approval to run Kaggle jobs; GPU-hour estimates are still written down before each full run (rule 9) and recorded here and in HANDOFF.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Kaggle jobs get the code from a git bundle (the whole history of `main` packed into one file) stored in a private Kaggle dataset, instead of cloning from GitHub with a token. The launcher still checks out the pinned commit and runs from it, so reproducibility is kept while no credential is needed anywhere, since the token route would need a Kaggle Secret that can only be created in the web editor. The entry also records Srijeet's compute rule at that time: big tasks on a Kaggle GPU session, small ones on the Mac, with a GPU-hour estimate written down before each full run.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The baseline plan was fixed before any training: two data sources (the Kaggle copy and our simulator), two models (a ResNet-18 trained from scratch and a small pretrained vision transformer), the training recipe, the rule that the epoch with the lowest validation NLL (negative log-likelihood, a loss that punishes confident mistakes) is kept, and how our numbers are compared with published ones within stated tolerances. Writing the comparison rule before training is like setting the pass mark before seeing the exam scores, so the result cannot bend the rule. Calibration numbers at this stage (how well confidence matches accuracy) are descriptive only; the study's estimator is fixed later in the pre-registration.

### D-031 | 2026-11-15 | P3 | Python range widened to 3.11-3.13 (Kaggle runs 3.13)
- **Finding:** the first Kaggle smoke job failed at `pip install` because the Kaggle image runs Python 3.13 and `pyproject.toml` said `<3.13` (D-001 had flagged this as unchecked).
- **Decision:** `requires-python = ">=3.11,<3.14"`. The local `.venv` stays on 3.11. CI now tests both 3.11 and 3.13. The full suite (with the `sim` and `ml` extras, including the simulator golden-value test) passed under Python 3.13 on this Mac before the change was pushed.
- **Why it is safe:** lenstronomy 1.14.3 and astropy 8 declare 3.13 support (PyPI metadata), and the tests confirm it.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The project's allowed Python range was widened to include 3.13, because the Kaggle image runs 3.13 and the earlier cap made installation fail there, a risk D-001 had flagged as unchecked. The local environment stays on 3.11, the automatic checks test both versions, and the full suite passed under 3.13 on the Mac before the change was pushed.

### D-032 | 2026-11-15 | P3 | Kaggle-copy ResNet-18 outside its tolerance (PROPOSED; needs Srijeet's choice)
- **Finding (committed results, `results/kaggle/p3_baselines_kaggle/20261115-2133_18ba9ca/`):** the pre-stated comparison `kaggle_resnet18_vs_upstream_da_resnet18` is OUTSIDE TOLERANCE: our mean test accuracy over 3 seeds is about 20 percentage points below the published single-run value (exact numbers in the results file and, once generated, `docs/generated/P3_evidence.md`). Provenance is clean (commit `18ba9ca`, not dirty, all files of the copy re-verified on Kaggle). ViT-Tiny on the same data has no published counterpart.
- **Diagnosis from the recorded training histories (no new runs):** ResNet-18 stayed at chance level for roughly its first third of training, validation NLL jumped between epochs, and the best validation epoch was the last or second-to-last for every seed: training stopped while the model was still improving. ViT-Tiny also peaked in its final epochs.
- **Differences from the upstream recipe** (`Domain_Adaptation_for_DeepLense_Marcos_Tidball`, read-only at `0f17e80`): same architecture and input size (ResNet-18 from scratch, 1 channel, 150 px); upstream uses Adam with L2 weight decay 5e-5, a one-cycle learning-rate schedule and up to 50 epochs with early stopping (patience 15); ours uses AdamW with weight decay 0.05, warm-up + cosine, 30 epochs. Upstream keeps the epoch with the best accuracy **on its test loader** and reports one run (optimistic); we select on a separate validation set and average 3 seeds. That the Kaggle copy equals upstream's "Model A" is inferred from class sizes only.
- **Rule 8:** the gate allows "within tolerance, or the gap explained". The differences above are a plausible explanation but untested. No retraining or config change was made after seeing the result.
- **Options for Srijeet:**
  1. *(recommended)* A labelled **post-hoc** diagnostic job `p3_baselines_kaggle_v2` (new config; v1 stays as is): ResNet-18 only, upstream optimiser recipe (Adam, wd 5e-5, one-cycle, up to 50 epochs, early stopping on our **validation** set, never the test set), 3 seeds. Estimate about 1 GPU-hour on a T4 (v1 epochs took about 25 s). If it lands near the published value, the gap is explained as a training-recipe effect and v2 becomes the ResNet-18 baseline frozen in P4; if not, data identity becomes the leading explanation.
  2. Accept the gap as explained by the listed differences without a new run (weaker: the explanation stays untested, and an under-trained ResNet-18 would be frozen as a study baseline).
  3. Drop the Kaggle-copy comparison as uninformative (copy provenance unverified) and rely on the simulator comparison only.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The pre-stated comparison for the Kaggle-copy ResNet-18 came out outside its tolerance, well below the published value, so following rule 8 we stopped and reported instead of changing anything. The recorded training histories suggest the model was still improving when training stopped, and the upstream recipe differs in optimiser, schedule and length, and picks its best epoch on its test data, which flatters a single run; these are plausible but untested explanations. Three options were laid out for Srijeet, with a clearly labelled post-hoc diagnostic run recommended.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet chose the recommended option: review the training and evaluation methods, try things on the Mac, then run the v2 diagnostic. The review added new training options, a module of uncertainty measures (calibration errors, risk-coverage curves that show how accuracy changes when the model may abstain on its least confident images, temperature scaling) and a statistics module (bootstrap intervals, the exact McNemar test, the Holm correction), all with tests and with the old behaviour unchanged by default. The v2 run is labelled post hoc, meaning it was designed after seeing a result, so it can help explain the gap but does not count as a pre-planned test.

### D-034 | 2026-11-16 | P3 | Proposed centrepiece: score classifiers against a physical information limit (PROPOSED; needs Srijeet's choice)
- **Context:** Srijeet asked for the highest-impact direction available. Three were examined (`docs/research/P3_breakthrough_candidates.md`): a shortcut audit (not supported on the Kaggle copy in a Mac trial), calibration conditioned on observing conditions (close ML precedents), and an oracle signal-to-noise per image as a physical ground truth for confidence and abstention (no direct precedent found; feasible with our simulator).
- **Proposal:** make the oracle signal the organising axis of the study: claims C1-C4 in that document, each to be verified with committed scripts and fixed in the P4 pre-registration before any model is scored. Keep the shortcut audit as a control and the condition-aware calibration as an extra P6 arm.
- **Not done:** nothing here is a result. The trials are exploratory (`docs/research/exploratory/`), used unregistered seeds, and the subhalo-population claim (C2) needs a properly normalised population before it can be stated.
- **Cost:** the oracle computation is cheap (seconds per hundred images on the Mac); the extra cost is design care, a pyHalo-based population for C2, and one more axis in the P5 analysis.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** This was a proposal: make a physical information limit the centrepiece of the study by computing, for each simulated image, an oracle signal-to-noise, that is, how strongly the dark-matter substructure stands out above the noise for an observer who knows everything else about the image. That gives a per-image ground truth for how confident a classifier ought to be and when it should abstain, like grading a weather forecaster against how predictable each day actually was. Nothing in it is a result yet; its claims are to be checked by committed scripts and fixed in the pre-registration before any model is scored.

### D-035 | 2026-11-16 | P3 | D-034 accepted by Srijeet; oracle signal-to-noise implemented for the P3 test split
- **Srijeet's decision (2026-11-16, in chat):** adopt D-034: the physical information limit becomes the study's centrepiece.
- **Implemented:** `lenser.oracle` (definition, noise-variance model, paired noise-free renderings), `scripts/p3_oracle_snr.py`, `configs/p3_oracle_snr_v1.yaml`, tests (`tests/test_oracle.py`, including a Monte-Carlo check that the variance formula equals the simulator's noise, and that the signal is zero without subhalos and grows with subhalo mass).
- **Seeds:** the config re-renders the P3 simulator TEST images (same base seed and split id) without noise; it is registered in `configs/split_registry.yaml` as a pairing with `p3_baselines_sim_v1/test`, which the registry allows for test splits only. Nothing new is drawn, so image i of class c lines up with the test logits.
- **Status of claims:** this run supports C1 only (signal size in the recipe as coded). C2 (physical subhalo population) still needs a properly normalised population; C3/C4 need the trained models' logits and belong in the P4 pre-registration for the confirmatory version.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet adopted D-034, and the oracle signal-to-noise was implemented with tests, including a simulation check that the noise formula matches the simulator's noise and that the signal is zero without subhaloes (small dark-matter clumps) and grows with their mass. It re-renders the existing P3 test images without noise using the same seeds, so image by image it lines up with the stored model outputs; this pairing is registered and allowed for test splits only. So far it supports claim C1 only; the other claims need more work.

### D-036 | 2026-11-16 | P3 | Scope: upgrades U3, U4, U7 and U11 are in (Srijeet's decision)
- **Decision (Srijeet, in chat, 2026-11-16):** all four optional upgrades of `docs/master_plan.md` are in scope: U3 marginalised information limit, U4 physically normalised subhalo populations, U7 dose-response ladders, U11 label-free look at real lens images. No deadline; aim for the strongest honest result.
- **Guard rails that stay:** each upgrade is designed and tested before any model is scored on it; the confirmatory analyses, severities and claims are fixed in the P4 pre-registration; U11 can only report label-free quantities and validates nothing; GPU estimates before every full run (rule 9); U3's fall-back is the oracle limit stated as an upper bound.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet put all four optional upgrades in scope: an information limit that allows for unknown lens and source details (U3), physically normalised subhalo populations (U4), step-by-step dose-response ladders (U7), and a label-free look at real lens images (U11). The guard rails stay: each upgrade is designed and tested before any model is scored on it, the confirmatory analyses are fixed in the pre-registration, and the real-image look can only report label-free quantities and validates nothing.

### D-037 | 2026-11-16 | P3 | Information limit: prior work found (v4 search) and how we position it
- **Search:** `configs/p1_lit_search_v4.yaml` = v3 plus five queries on subhalo sensitivity functions, detectability, Fisher and information-geometry analyses, plus 8 papers surfaced by web search (all resolved on arXiv with matching titles). Screening amendment 4: 19 papers added as *related* (a 20th, astro-ph/0501324, fails the online DOI title check and is not cited). `paper/refs.bib` regenerated (85 entries; no existing key changed; all pass `make verify-bib-online`). Note: `docs/research/P3_information_limit_prior_work.md`.
- **Finding:** per-lens *sensitivity functions* (gravitational imaging) are an established concept; ML has been used to *estimate* them; a 2026 preprint (`adam2026`) analyses substructure-nuisance degeneracies with the Fisher matrix and a differentiable simulator. Our oracle S/N is a simplified relative of the sensitivity function, and U3 (marginalised S/N) is a linearised refit that must cite `hezaveh2012` and `adam2026`.
- **Positioning (binding for P7):** the information limit is NOT presented as a new quantity. The contribution is its use as a per-image yardstick for classifier calibration and abstention across a realism ladder, which no paper in the v1-v4 searches does. D-034's "no direct precedent" referred to that use and stays correct in that narrower sense.
- **U3 design consequence:** the marginalised limit depends on which nuisance parameters are allowed (source flexibility matters most, per `adam2026`); the nuisance set is fixed in P4 and reported with every number; the smooth-source limit is an upper bound for real-galaxy sources.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An extended literature search showed that per-lens sensitivity functions (how detectable a clump would be in a given lens) are an established idea, and that a recent preprint analyses the same kind of trade-offs with the Fisher matrix, so our oracle signal-to-noise is a simplified relative of known quantities. We therefore do not present the information limit as new; the contribution is using it as a per-image yardstick for classifier confidence and abstention across a ladder of realism, which none of the searched papers do. The marginalised version depends on which nuisance parameters (things we must allow to vary but do not care about) are included, so that set is fixed in P4 and reported with every number.

### D-038 | 2026-11-16 | P3/P3b/P3c | U3 implemented (linear projection + non-linear refit) and U5 instrument settings
- **U3 (`lenser.information`):** per image, the oracle S/N, the S/N left after projecting out small changes of 14 nuisance parameters (7 lens: Einstein radius, ellipticity, centre, external shear; 7 source: amplitude, size, Sérsic index, ellipticity, position), and the S/N left after a NON-LINEAR least-squares refit of the same parameters. Definition and positioning: `docs/research/P3_information_limit_prior_work.md` (D-037). Tests with known answers: a signal inside the nuisance span is fully absorbed; an orthogonal signal keeps the oracle value; degenerate parameters do not change the answer; the amplitude derivative is exact; finite-difference steps have converged; a 1% heavier round lens disguised as "substructure" is absorbed by the refit.
- **Simulator refactor:** `simulate` is now `draw` (all random ingredients) + `render`/`render_flux` (explicit parameters). Checked bit-identical to the previous implementation, with noise, for both presets and all classes, on the P3 test seeds.
- **Run:** `configs/p3_information_v1.yaml` → `results/p3/information_v1.json`, the full P3 simulator test split (paired, registered), two variants (recipe as coded; DeepLenseSim's docstring subhalo slope), oracle cross-checked against `results/p3/oracle_snr_v1.json`. The local run took longer than the ~5-minute guideline (rule 9 / CLAUDE.md compute rule) because the refits were slower on the full split than in the trial; it was CPU work on the Mac, not a Kaggle CPU session. Future runs of this size go to a Kaggle GPU session or are split.
- **U5 (`lenser.sim.deeplense_like.instrument_settings`):** settings derived at run time from lenstronomy's ObservationConfig (Euclid VIS 6-year co-add, the configuration DeepLenseSim's Model II script requests; HST WFC3 F160W): pixel scale, Gaussian PSF with the instrument's seeing as FWHM, background noise and exposure time as lenstronomy's SimAPI derives them, and the source amplitude for a given magnitude (default 20, as in DeepLenseSim's Model II script). Noise is added once. Nothing in these presets is typed by hand; tests compare every value with lenstronomy. No model has been evaluated on them (that is P4/P5).
- **Exploratory observation (Mac trial on throwaway seeds, NOT a result):** for the vortex class almost all of the oracle signal was absorbed by the nuisance parameters, consistent with the vortex mainly changing the overall ring size (hypothesis H2); for the CDM class a larger share survived. The committed run above is the evidence; numbers only from `docs/generated/P3_evidence.md`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** U3 was built: for each image we compute the oracle signal-to-noise, the part of it left after removing what small changes of lens and source parameters could also explain, and the part left after a full non-linear refit of those parameters. This asks the honest question: could a slightly different smooth lens fake this signal? If it could, the signal is not real evidence of substructure. The simulator was also split into a draw step and a render step (checked identical to before), and Euclid and HST instrument settings are now derived from lenstronomy's own settings without typing any value by hand.

### D-039 | 2026-11-16 | P3b | U4: pyHalo CDM populations in the simulator
- **Decision:** new simulator option `substructure_model: pyhalo_cdm` (default stays `deeplensesim_point_masses`, so every existing preset and result is unchanged; the golden-value test still passes). The CDM class then gets a pyHalo realization: truncated NFW subhaloes with pyHalo's published concentration and truncation models, the negative convergence sheets pyHalo adds to keep the mean density fixed, and optional line-of-sight haloes rendered with multi-plane ray tracing. The no_sub and axion classes are untouched. Design note: `docs/research/P3b_physical_populations.md`.
- **Version:** new extra `halo` with `pyHalo==1.4.6` (+ colossus, mcfit). pyHalo 1.4.7-1.5.3 import lenstronomy profiles absent from our pinned lenstronomy 1.14.3; moving that pin would change every image (D-020).
- **Seeding:** pyHalo draws from numpy's global state and has no seed argument; each image seeds it from its own substructure stream inside a context manager that restores the global state (tested: same seed, same realization; global state unchanged afterwards).
- **Why the convergence sheet matters:** it keeps the lens's total mass fixed on average, so the population cannot be recognised by ring size alone (hypothesis H2). That makes this population the right test of claim C2.
- **Cost (Mac prototype, exploratory):** with masses down to 10^6 solar masses a realization has thousands of subhaloes and takes seconds; the default lowest mass is therefore 10^7 (a setting; P4 fixes the value used). Generation of full datasets with this model goes to a Kaggle GPU session, with an estimate first.
- **`lenser.information`** now renders the with-substructure image with the deflector redshifts, so the information limit works with multi-plane populations (tested).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The simulator can now give the CDM (cold dark matter) class a physical subhalo population from pyHalo, with published concentration and truncation models, instead of the recipe's point masses; the default stays the old recipe, so nothing existing changes. pyHalo also adds a negative mass sheet that keeps the lens's total mass fixed on average, so a classifier cannot recognise the class from ring size alone (hypothesis H2), which makes this the right test of claim C2. pyHalo has no seed argument, so each image seeds it inside a wrapper that restores the global random state afterwards, and the pyHalo version was chosen to work with the pinned lenstronomy.

### D-040 | 2026-11-16 | P3 | Simulator baselines in; ViT comparison outside tolerance (above); descriptive information join; predictions committed
- **Simulator job** (`results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/`; clean provenance, T4, every weight and logits file matches its SHA-256; weights and logits kept locally in `models/p3/p3_baselines_sim_v1/`, gitignored).
- **Gate comparison:** `sim_vit_tiny_vs_upstream_transformers_model_I` is OUTSIDE TOLERANCE, on the HIGH side (our ViT-Tiny above the median of the non-failed published Model I transformers by more than the pre-stated 3 points; exact values in `docs/generated/P3_evidence.md`). Reported as is (rules 8 and 1). Candidate explanations, all untested: our data are re-simulated with the recipe, not the original (unavailable) files; a different lenstronomy version; a pretrained ViT versus the upstream transformers' recipes; best-validation-epoch selection on our own validation split.
- **Under-training signal:** every simulator run's best validation epoch was its last or second-to-last, as in the Kaggle-copy v1 runs (D-032). The final study models (U1) need longer training; the v2 diagnostic informs the recipe.
- **Descriptive join** (`results/p3/snr_join_v1.json`, figures `docs/generated/figures/p3_snr_join_*.png`): the CDM class's accuracy and confidence track the refit-marginalised S/N; the vortex class is predicted near-perfectly and confidently exactly where the refit S/N is lowest (negative rank correlation), consistent with the ring-size shortcut (H2).
- **Predictions committed before any shifted evaluation:** `docs/research/P3_predictions_before_P4.md` (P-1 to P-5, with what would count against each). P4 adopts, sharpens or drops them.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The simulator baselines finished with clean provenance; the pre-stated ViT comparison came out outside tolerance on the high side (ours above the published median), and it is reported as is, with untested candidate explanations. A descriptive comparison with the information limit showed CDM accuracy and confidence tracking the refit signal, while the vortex class was predicted confidently exactly where its refit signal was lowest, consistent with the models using ring size as a shortcut (H2). Predictions about the shifted evaluation were committed before any of it ran, so they cannot be shaped by the answers.

### D-041 | 2026-11-16 | P3b | Information limit for a pyHalo CDM population (claim C2's premise), as a Kaggle job
- **What:** `configs/p3b_information_pyhalo_v1.yaml` runs `scripts/p3_information.py` on the same 5,000 CDM test lenses as the P3 simulator test split (same seeds: identical lens, source and exposure), with the recipe's 25 point masses replaced by a pyHalo CDM realization (subhaloes from 10^7 solar masses, pyHalo's normalisation and mass sheet; U4, D-039). Registered as a pairing with `p3_baselines_sim_v1/test`. New option `classes` in the script (here: cdm only; the vortex class is unchanged by U4).
- **Exploratory hint (Mac, 4 throwaway images, NOT a result):** the oracle S/N was above detection but the refit S/N fell below 1, i.e. the physical population looked almost entirely absorbable by a slightly different smooth lens. The Kaggle run is the evidence.
- **Compute:** CPU-bound (pyHalo realization + linear projection + refit, about 2.6 s per image per worker on the Mac); run in a Kaggle T4 session per Srijeet's rule (big tasks on Kaggle GPU sessions, never Kaggle CPU sessions). **Estimate: about 1-1.5 session hours.** Covered by the standing approval (D-029). Job folder `kaggle/jobs/p3b_information_pyhalo` (bundle mode, extras `[sim,halo]`; the halo extra was tested under Python 3.13 locally).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A job computes the information limit for the same CDM test lenses as before, but with the recipe's point masses replaced by a pyHalo population, to check claim C2's premise that a physical population may be hard to tell apart from a slightly different smooth lens. A quick Mac look at a handful of throwaway images hinted at this but is not evidence; the Kaggle run is. The work is CPU-bound and was planned for a Kaggle GPU session under the compute rule of the time, with an estimate written down beforehand.

### D-042 | 2026-11-16 | P3b | U6: real-galaxy sources (COSMOS) with their own smooth Sersic twins
- **Decision:** new simulator option `source_model`: `sersic` (default, the recipe; nothing existing changes), `cosmos` (a real HST ACS galaxy from the GalSim COSMOS F814W<23.5 sample, CC-BY-4.0, DOI 10.5281/zenodo.3242143, licence recorded by `scripts/p3b_source_licences.py`) or `cosmos_twin` (the same galaxy's catalogued single-Sersic fit). Module `lenser.sim.sources`.
- **Disjoint galaxies (rule 4):** galaxies are assigned to pools by SHA-256 of their COSMOS identifier (10 buckets); each generation split names its buckets, so no galaxy can appear in two splits (P2 finding H4 avoided). Tested.
- **Fair comparison:** a real-galaxy (or twin) source gets exactly the recipe Sersic source's total flux (lenstronomy `total_flux`), so the S/N stays comparable; the galaxy, its rotation and the source position come from the image's source stream, so `cosmos` and `cosmos_twin` images of the same seed show the same galaxy with the same orientation, and the lens is identical to the `sersic` image (pairing; tested). This makes "source complexity" a clean single factor for a U7 rung (real galaxy vs its own smooth twin).
- **Preparation:** catalogued background mean subtracted; pixels below 2 sigma of the catalogued noise set to zero (otherwise magnified HST sky noise would add fake structure); cropped to the galaxy; unit total flux. Sizes kept in arcsec as observed (no redshift rescaling): a stated simplification.
- **Information limit:** the default nuisance set has Sersic shape parameters, which a real-galaxy (INTERPOL) source lacks; `lenser.information` now refuses with a clear message. The marginalised limit for real-galaxy sources needs its own nuisance set (P3c/P4; `adam2026` shows source flexibility matters most).
- **Data:** the 23.5 sample (about 4.4 GB) is downloading into `data/raw/cosmos_real_galaxy/` (gitignored); a manifest and selection counts come from a committed script once it has arrived.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The simulator can now use real galaxy images from the COSMOS HST sample as the lensed background source, or each galaxy's own smooth Sersic twin (a smooth mathematical light profile fitted to that galaxy). Giving real galaxy and twin the same total brightness, orientation and lens makes source complexity a clean single factor, like testing a face detector on a photo and on a cartoon of the same face. Galaxies are assigned to pools by a hash of their ID, so no galaxy can appear in two splits.

### D-043 | 2026-11-16 | P3 | P3 gate verdict (for Srijeet's decision)
- **Evidence page:** `docs/generated/P3_evidence.md` (generated by `scripts/p3_report.py`; numbers only there).
- **Comparison 1 (pre-stated, Kaggle copy, ResNet-18 vs the upstream DA ResNet-18):** OUTSIDE tolerance (far below). **Explained, post hoc:** the v2 diagnostic (`results/kaggle/p3_baselines_kaggle_v2/20261116-0312_e98efc9/`; same data, split and seeds; upstream optimiser recipe, up to 50 epochs, selection on our validation set) lands WITHIN the same tolerance. The v1 gap is therefore a training-recipe / under-training effect, not a data or code defect. This explanation is post hoc (D-033) and labelled as such everywhere.
- **Comparison 2 (pre-stated, simulator, ViT-Tiny vs the median of non-failed published Model I transformers):** OUTSIDE tolerance on the HIGH side (ours better than the median by slightly more than the 3-point tolerance). **Not explained by a test.** Candidate explanations: re-simulated data (the original Model I files are unavailable; different random draws and lenstronomy version); an ImageNet-pretrained ViT versus the published runs' recipes; our validation-NLL model selection; the published values' own wide spread. None can be tested without the original files (EMAIL-002 asks for them).
- **Assessment:** the baselines are not under-performing the literature on either dataset once trained properly; the remaining discrepancy is an over-performance on re-simulated data. **Rule 8: the gate as written is not cleanly met (one comparison outside tolerance without a tested explanation); Srijeet decides whether to accept the stated explanation, require a further check, or amend the comparison.** Nothing in P4 depends on this choice except the training recipe.
- **Consequence for U1 (final models):** every run in P3 and v2 peaked in its last epochs; the final training recipe needs more epochs (or early stopping with patience on validation NLL) and the upstream optimiser recipe (or AdamW with a longer schedule), chosen in the pre-registration (§10.1).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The P3 gate verdict for Srijeet: the Kaggle-copy comparison is explained post hoc, because the v2 diagnostic with the upstream recipe landed within tolerance (so the earlier gap was a training-recipe effect, not a data or code defect), while the simulator ViT comparison stays outside tolerance on the high side with no tested explanation. By rule 8 the gate is therefore not cleanly met, and Srijeet decides whether to accept, check further or amend. Only the final training recipe in P4 depends on this choice.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The P3 audit reproduced every P3 number independently and found no failure in them, but it found other problems, which were fixed: the pyHalo host halo was changed (a fix later shown to be wrong and corrected in D-046), sample sizes are now computed per class and pooled, the smooth twin's size is measured on the real galaxy stamp, and the refit signal is described as an upper bound because the refit can stop in a local optimum. A correction was also recorded: a best epoch at the end of a decaying learning-rate schedule is expected and is not by itself evidence of under-training. Runs that used the wrong host were labelled superseded and re-run with new configs.

### D-045 | 2026-11-16 | P3b | Kaggle pyHalo run crashed on a colossus cache race; fixed; design jobs consolidated
- **What happened:** `lenser-p3b-information-pyhalo` (v1, already superseded by H1) ended in ERROR: several worker processes started pyHalo at once, and colossus (a pyHalo dependency) creates its cache folders with `os.makedirs` without `exist_ok`, so all but one worker raised `FileExistsError`. No result was produced; nothing was committed from it.
- **Fix:** `lenser.parallel.prewarm_caches()` creates every colossus cache folder in the parent process before a process pool starts (names discovered from the installed colossus source, not typed). Called by `scripts/p3_information.py` and `lenser.data.generate_sim_split`. A test reproduces the crash condition (fresh home folder, several workers drawing pyHalo realizations at once) and now passes.
- **Jobs:** the pyHalo information v2 job (H1 fix) is re-pinned to the fixed code. The design jobs are consolidated: `configs/p4_design_severities_v3.yaml` holds every candidate variant (R0, F1, F2, F3 and the corrected F5) on a new design split; v1 (still running at the time of writing, expected to crash at its pyHalo variants) and v2 (never run) are abandoned. If v1 does finish, its R0/F1/F2/F3 results may be committed for the record, labelled as superseded by v3.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The Kaggle pyHalo job crashed because several worker processes tried to create the same cache folders at once in a helper library (colossus), and all but one of them failed; nothing was produced or committed. The fix creates those folders once in the parent process before the workers start, and a test reproduces the crash condition and now passes. The design jobs were also consolidated into one config, with older versions abandoned or labelled superseded.

### D-046 | 2026-11-16 | P3b | Fixes from the focused P3 re-check; D-044's host-mass fix corrected
- **Re-check:** `docs/audits/P3_recheck.md` (commits `20e7b2b` and `64af798`): 24 PASS / 2 FAIL / 3 UNCLEAR; D-045's cache fix confirmed (with the prewarm switched off the crash reproduces).
- **N1 (high) — D-044's H1 fix was itself wrong, corrected here.** The recipe's "main halo mass" (10^12 solar masses) only sets the Einstein radius through a point-mass formula: it is the mass INSIDE the Einstein radius, not the halo's total mass that pyHalo needs. pyHalo's host is now the singular-isothermal-sphere M200 implied by THIS image's Einstein radius (`sis_host_log_m200`: velocity dispersion from theta_E with angular-diameter distances, then the radius where the mean density is 200 times critical). For the R0 lens this gives a host close to pyHalo's own default, i.e. the original audit's H1 premise was mistaken; the isothermal-to-M200 step is an approximation and is stated as such. Tests check the formula's self-consistency independently. **Consequence:** the running `p3b_information_pyhalo_v2` job and the F5 (pyHalo) variants of `p4_design_severities_v3` used the 10^12 host and are superseded; v3/v4 configs re-run them. The report labels superseded files (N4).
- **N2 fixed:** `fov_num_pix` now covers target pixel CENTRES (no fill border for either instrument preset; tested).
- **N3 fixed:** the smooth twin is now an IMAGE on the real stamp's grid, cut at the same level, with its Sersic radius found by bisection so that its TRUNCATED half-light radius equals the real stamp's (and the Sersic index lowered from the catalogue value when that cannot match). A Sersic galaxy's twin reproduces it (tested). On real COSMOS test-pool galaxies (exploratory, not a result) truncated half-light radii match within about 2%; galaxies whose twin cannot be matched are skipped in BOTH source modes so real and twin images stay paired. Real and twin are now both image (INTERPOL) sources, and `lenser.information.IMAGE_SOURCE_NUISANCE` is their (minimal, hence optimistic) nuisance set.
- **N4 fixed:** `scripts/p3b_report.py` shows the newest result file per section and labels superseded ones.
- **N5, N6, N8 fixed in the draft and glossary:** the class-wise ECE estimator is stated as implemented, and its noise floor is listed as still to be simulated; the refit S/N is an upper bound; the GPU estimate covers training only.
- **N7 fixed:** the local environment had pyHalo 1.4.3 (left over from the compatibility search); reinstalled the pinned 1.4.6 and re-ran the tests.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The re-check found that D-044's host-mass fix was itself wrong: the recipe's main halo mass is the mass inside the Einstein radius (the size of the ring), not the total halo mass that pyHalo needs, so the host is now the total mass implied by each image's own ring size under an isothermal model, stated as an approximation. Admitting and correcting a fix is exactly what re-checks are for; the affected runs were labelled superseded and re-run. Other fixes covered pixel coverage of the field of view, a smooth twin that matches the real galaxy's half-light size after the same cut, labels for superseded files, and reinstalling the pinned pyHalo version.

### D-047 | 2026-11-16 | P3b | astropy version mismatch broke the corrected pyHalo run on Kaggle; fixed and tested in a Kaggle-like environment
- **What happened:** the corrected pyHalo information run (kernel `lenser-p3b-information-pyhalo`, version 3) failed within a minute: `angular_diameter_distance(z1, z2)` with two redshifts exists only in astropy 8, while Kaggle's image has astropy 7.2.3 and our `sim` extra allowed `astropy>=7.0`. Local tests ran on astropy 8 and could not see it. lenstronomy 1.14.3 itself makes the same call for multi-plane lensing, so line-of-sight rungs would also have failed on astropy 7. Earlier Kaggle results are unaffected (single-plane, one-redshift distances only).
- **Fix:** the `sim` extra now requires `astropy>=8.0,<9` (Kaggle's install upgrades it); our own calls go through `angular_diameter_distance_between` (works with both interfaces; tested with stand-ins for both). The simulator, pyHalo, information-limit, source and resampling tests (93) pass in a separate environment matching Kaggle (Python 3.13, Kaggle's numpy, starting from astropy 7.2.3, upgraded by our install), and a tiny end-to-end run of the v3 configuration succeeds there, also from an empty home folder (D-045).
- **Process change:** before pushing a Kaggle job, run its tests in that Kaggle-like environment (scratch venv) as well as locally.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The corrected pyHalo run failed on Kaggle within a minute because a distance function taking two redshifts exists only in astropy 8, while Kaggle had astropy 7; our local tests ran on astropy 8 and could not see it. The install now requires astropy 8, our code goes through a helper that works with both versions, and the relevant tests and a tiny end-to-end run pass in an environment built to match Kaggle. The new habit: before pushing a Kaggle job, test it in a Kaggle-like environment too, like a dress rehearsal on the real stage.

### D-048 | 2026-11-16 | P3b | Kaggle GPU quota spent on CPU-only jobs; long runs made resumable
- **What happened:** the pyHalo information and design-severity jobs are CPU-only (pyHalo, least squares), but ran in Kaggle GPU sessions under the "big tasks on Kaggle GPU" rule (D-029), spending GPU quota at twice the rate with two sessions open. The weekly GPU quota ran out while `lenser-p3b-information-pyhalo` (v3 config) was still running; it writes its result only at the end, so that run is lost. Design v4 finished and is committed. Planning error, recorded here; the GPU quota is needed for the final model training (P4, `results/p4/gpu_estimate_v1.json`).
- **Fix:** `scripts/p3_information.py` now saves every block of images (`checkpoint_block`, default 250) as a stamped chunk (`lenser.checkpoint`) and resumes from finished chunks; the result is identical with or without interruption (tested). Default chunk folder `<out>.chunks` (gitignored).
- **Where CPU-only work runs from now on:** on this Mac (Srijeet gave standing permission for Mac work on 2026-11-16), resumable, or on Kaggle CPU sessions only if Srijeet changes the D-029 rule. GPU sessions only for GPU work (training).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** CPU-only jobs had been run in Kaggle GPU sessions under the earlier rule, which used up the weekly GPU quota, and one long run was lost because it saved its result only at the end; this is recorded as a planning error. Long runs now save each block of images as a stamped checkpoint and resume from finished blocks with an identical result. CPU-only work now runs on the Mac, keeping the GPU quota for training.

### D-049 | 2026-11-16 | P4 prep | Calibration noise floor by consistency resampling (re-check N5); research note
- **Research** (agent-assisted, sources resolved but not yet through the scripted search, so not citable yet): `docs/research/P4_research_U8_U11_N5.md` covers shortcut controls (U8), real-lens data for the label-free look (U11: SLACS/BELLS HST cutouts first, Euclid Q1 second) and calibration noise floors (N5).
- **Implemented:** `lenser.uncertainty.calibration_noise_floor`: labels redrawn from the model's own probabilities (perfect calibration by construction), the production estimator recomputed each time; returns floor mean, 95th percentile and a Monte Carlo p-value. Works for top-label and class-wise ECE alike, per model and per rung. Tests: a calibrated model is not flagged, an overconfident one is; the floor shrinks with sample size.
- **For the pre-registration:** claim miscalibration only above the floor's 95th percentile (with the Holm correction); below it means "not detected".
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** We added a calibration noise floor: labels are redrawn from the model's own probabilities, which gives a model that is calibrated by construction, and the calibration error is recomputed many times to see how large it gets from chance alone. Miscalibration (confidence not matching accuracy) is then claimed only above the floor's 95th percentile, with the Holm correction for testing many things at once, like knowing how much a bathroom scale jitters before declaring that someone gained weight. The research note behind it is not yet citable.

### D-050 | 2026-11-16 | P4 prep | Fixes for the 2026-11-16 code review (F1-F16)
- **Review:** `docs/audits/QA_2026-11-16_code.md` (independent code check of D-045 to D-049). Numerical cores were sound; the findings were about run safety, reporting and hardening.
- **Run safety (F1-F3):** `scripts/p3_information.py` now records provenance at the START of a run (the code the workers import) and marks the result dirty if any tracked code or config file changed before it finishes (`lenser.provenance.code_fingerprint`: hash of the committed blob ids under src/, scripts/, kaggle/, configs/, notebooks/ plus uncommitted edits and untracked files in those folders only). In that case the result is still written, marked dirty, so `make_macros.py` keeps it out of the paper. Resume chunks are stamped with that fingerprint (not the commit hash, so docs commits or docs edits do not throw away finished blocks), with Python and package versions, and with the config minus `workers`.
- **Re-check of the fixes** (independent reviewer, same day): found one new bug, now fixed. The first version also left `checkpoint_block` out of the stamp, but chunk ids hold only the start index, so a resume with a different block size would have mixed block layouts silently (reproduced: one image duplicated, one lost). `checkpoint_block` is back in the stamp, and a loaded chunk must hold exactly the expected number of images. Tests that would also have passed on the old code (F5, F7, F15) were tightened.
- **Hardening:** config checked before any work (F4: n_per_class, class names, variant names); NaN condition numbers stored as null in chunks (F5); stronger resume test with two classes, a missing middle block and a stale stamp (F6); noise floor draws with `u >= cum` so a zero-probability class is never drawn, plus input checks and tests of draw frequencies and p-value uniformity (F7-F9); SIS host reference values pinned and theta_E <= 0 refused (F10); resampling snaps round-off at the grid edge and refuses non-positive scales (F12); the astropy-version helper chooses its method from the function signature, so input errors are no longer retried through the old method (F11).
- **Evidence page (F14-F16):** every section heading names its file (unique anchors); in a partly superseded file each superseded variant heading carries the label; the COSMOS file is chosen relative to the report root; every candidate result file must have an explicit status entry or the report stops.
- **Not changed:** F13 (two unused colossus cache folders created; harmless) is left as documented in the review. No committed number moves. The pyHalo v3 run on the Mac started before these fixes at `e54f0cf` and recorded its end commit `daaf422`. Between the two, the only code change was a pure addition to `lenser/uncertainty.py` (D-049), a module the run never imports (checked), so the result is valid and committed as `results/p3b/p3b_information_pyhalo_v3.json`. Under the new F1 rule such a run would have been marked dirty, which is the conservative choice.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An independent code review found the numerical cores sound and raised run-safety and reporting issues, all fixed: the information script now records its provenance at the start and marks its result dirty if code changed while it ran, and resume chunks are stamped with a fingerprint of the code that matters. The re-check of those fixes caught one new bug (resuming with a different block size could duplicate one image and lose another), now fixed and tested. A pyHalo run that spanned a small, unrelated code change was checked and kept, while noting that the new rule would have marked it dirty, the more cautious outcome.

### D-051 | 2026-11-16 | P4 prep | Wider-blur design run (F1 severities), on the Mac
- **Why:** design v3 showed blur up to 0.2 arcsec FWHM barely moves the information, and the Euclid VIS setting (0.16 arcsec, from lenstronomy's ObservationConfig) lies inside that range, so the three F1 rungs cannot yet be chosen to span a real dose-response (P4 open-items proposal 10.2).
- **What:** `configs/p4_design_severities_v5.yaml`: R0 and PSF FWHM 0.2, 0.3, 0.45, 0.6 arcsec (0.6 is good ground-based seeing), all on one new design split (split_id 4, sanity role) so the widths are paired on the same lenses. Descriptive only; no model involved. CPU-only, so it runs on the Mac (D-048).
- **How it will be used:** pick three F1 widths for the pre-registration that span "barely changes" to "information mostly gone", decided before any model is evaluated on them.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An earlier design run showed that blur within the range tried barely changes the information, and the Euclid setting lies inside that range, so the blur rungs could not yet span a real dose-response, from barely changes to information mostly gone. This design run adds wider blurs, up to good ground-based seeing, on the same paired lenses, descriptive only and with no model involved, so that the three blur rungs can be chosen before any model is evaluated on them.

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
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Under Srijeet's delegation, the open pre-registration items were decided: the training plan, the strength of each shift (blur, noise, lens variety, subhaloes, line-of-sight haloes, instruments, and combined realistic rungs), the test size, the confirmatory family of tests under the Holm correction, and the controls. The key new idea is the prior-aware information limit: an observer who knows the population of lenses can use that knowledge, so the yardstick moves as the lens population widens, which also explains why very high vortex accuracy in the benchmark is not by itself dishonest. These were decisions only; code followed from the build plan, and the tag still needed an explicit yes.

### D-053 | 2026-11-16 | P4 | WP1 and WP4 built; the confidence-gap definition corrected before any evaluation
- **WP1 (prior-aware information limit) built** in `lenser.information`: `prior_aware_snr` (S/N^2 = b^T (I + A Sigma A^T)^-1 b, computed as an augmented least-squares problem so known parameters, Gaussian spreads and flat parameters are handled exactly), `nuisance_prior_from_settings` (each parameter's population variance read from the simulator's own draw rule; unmapped parameters raise), `ideal_observer_accuracy` (Phi(d/2)). Optional in `scripts/p3_information.py` through the config key `prior_aware: true` (older configs give identical results). Tests: dense Woodbury reference, both limits (known population = oracle, flat = projection), monotone in the population width, a mixed known/Gaussian/flat case against an exact reference, a Monte Carlo check that the formula is the separation of the best detection statistic and that Phi(d/2) is the best accuracy, and the settings mapping against the simulator's empirical draws.
- **WP4 (statistics) built** in the new module `lenser.confirmatory`: name-derived resampling seeds, the confidence gap and its paired tests (P-1, P-2, P-4, P-5), exact one-sided McNemar, intersection-union, AUC and the AUC-difference bootstrap (P-3), the exact binomial share test (C2), the frozen-coverage threshold, worst-group and flip summaries, and the lensing-blind floor (image statistics from a config spec; multinomial logistic regression with L-BFGS, no new dependency). Each is tested on synthetic predictions with a known answer.
- **Correction found by the tests:** D-052 defined the gap over images of the TRUE class. For a perfectly calibrated model with classes of unequal difficulty that gap is far from zero (selecting on the outcome); a test with drawn labels shows it. The gap is now taken over images PREDICTED as the class, which is zero in expectation for a calibrated model on every rung and matches the original wording of prediction P-1 ("the gap on vortex predictions"). Accuracy (P-1's other half) stays per true class. `docs/preregistration.md` (draft v2, not frozen) is updated in §4, §5 and §7. No model has been evaluated; nothing else changes.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The prior-aware information limit and the statistics module were built and tested against known answers. The tests also caught a flaw in D-052's definition of the confidence gap (average confidence minus actual accuracy): measured over images of the true class, even a well-calibrated model shows a gap when classes differ in difficulty, because it selects on the outcome. The gap is now taken over images predicted as the class, which is zero on average for a calibrated model, and the draft pre-registration was updated before any model was evaluated.

### D-054 | 2026-11-16 | P4 | Independent check of WP1 and WP4: findings fixed
- **Verdict of the check:** the prior-aware formula, its units, the settings mapping, the predicted-class gap (D-053), McNemar, the binomial tail, the AUC and the logistic gradient are correct.
- **High, fixed:** the P-3 AUC-difference bootstrap resampled lens-rung rows independently, although the same sealed lens appears on every rung; with four copies of one data set the interval shrank by about half (too optimistic). `auc_difference_test` now takes the lens id of every row and resamples whole lenses with all their rungs, within the lens's true class. Pre-registration §5 (P-3) and §6 say so. Test: copying one data set onto four rungs does not narrow the interval.
- **Medium, fixed:** the singular-value cutoff on the stacked [data; prior] matrix could drop real data directions when one prior variance is tiny but non-zero. The prior-aware limit now scales every column to unit length before the cutoff (the residual does not depend on the scaling). The flat projection is unchanged, so committed results stay reproducible. Test: a variance of 1e-20 gives the same result as a known parameter.
- **Medium, fixed by reporting:** the Gaussian-linear approximation is rough for the source position over its full population spread. New `prior_linearity` (render at plus and minus one population standard deviation against the linear prediction), stored per image as `prior_nonlinearity_max` in prior-aware runs; §4 says the limit is labelled approximate where that is large.
- **Low, fixed:** "equals the oracle in R0" holds for the lens parameters only (the source position varies), reworded in §4 and the learning note; undefined bootstrap resamples now count as not showing the effect; coverage threshold rounds before `ceil` and refuses non-finite input; `auc` and `quantile_groups` refuse non-finite input and ties share a group; the logistic gradient is checked numerically; the settings-mapping test covers all 14 parameters; settings with random source knots raise; `two_class_accuracy` added for the ideal-observer comparison.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An independent check confirmed the formulas and led to several fixes; the important one was that a bootstrap resampled rows independently although the same lens appears on every rung, which made one interval about half as wide as it should be (too optimistic). It now resamples whole lenses together with all their rungs, like drawing whole families in a survey rather than individual siblings who answer alike. Other fixes made a matrix cutoff robust to tiny prior variances and added a per-image check of how far the linear approximation is from the real simulator.

### D-055 | 2026-11-16 | P4 | WP2: line of sight for every class, unknown-clutter treatment in the yardstick, instrument rungs
- **Line of sight for all classes:** with `pyhalo_los_normalization > 0`, pyHalo line-of-sight haloes (field haloes on many planes, two-halo term, negative convergence sheets; no subhaloes) are added to EVERY class from a new random stream `line_of_sight`. The subhalo realization is now always drawn without line of sight, so switching the line of sight on leaves every subhalo, vortex, macro lens, source and exposure unchanged (paired rungs F5 to F6). With normalisation 0 everything is bit-identical to before: re-computed per-image values of the committed `p3b_information_pyhalo_v3` and `p4_design_severities_v5` results match exactly. Earlier code drew line of sight and subhaloes in one realization; no committed result used a non-zero normalisation.
- **Information limit:** `Parts.smooth_lens()` is the reference image without the class's substructure (macro lens + line of sight). A probe showed that treating the line of sight as KNOWN (as the oracle does) leaves the limit unchanged, which would make F6 look harmless by construction. A real observer does not know the interlopers, so the prior-aware limit now adds their image covariance, estimated from `los_samples` other line-of-sight realizations of the same lens (`line_of_sight_columns`; entered into `prior_aware_snr` as extra columns with variance 1/(M-1), i.e. S/N^2 = s^T (N + A Sigma A^T + C_LOS)^-1 s). The oracle, flat and refit measures still hold the line of sight fixed (stated). A finite sample under-estimates C_LOS, so the design run repeats one variant with doubled samples.
- **Instrument rungs:** `instrument_rung_settings` renders on the instrument grid over the R0 field of view (`fov_num_pix`) with pyHalo's cone fixed to the R0 one, so the same seed gives the same lens, subhaloes and line of sight as on the R0 grid (tested). `scripts/p3_information.py` accepts the variant keys `instrument` and `los_samples`.
- **Observation for the record:** the instrument source brightness is magnitude 20, the convention of DeepLenseSim's Model II Euclid script (6-year co-add). A dry run shows the Euclid rungs then carry far more signal than R0. The paper must describe F7/R4 as "DeepLense Model II-like Euclid conditions", not typical survey depth; a fainter-source variant is listed in `docs/later.md` (not in the pre-registered ladder).
- **Design runs (configs committed before running):** `p4_design_los_v1` (F5 fiducial, F6 at 0.5 and 1, convergence check with doubled samples) and `p4_design_r4_v1` (R4a, R4b on the Euclid grid, real galaxies from the VALIDATION pool). Descriptive; no model.
- **Cost noted for WP3:** with line of sight at normalisation 1, one information-limit image takes about a minute on the Mac (multi-plane rendering of several hundred haloes).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Line-of-sight haloes (dark-matter clumps along the path between us and the source, not inside the lens) can now be added to every class from their own random stream, so switching them on changes nothing else in the image. A probe showed that treating these interlopers as known would make that rung look harmless by construction, so the prior-aware limit now treats them as unknown clutter whose effect is estimated from extra line-of-sight samples. Instrument rungs render on the instrument's own grid with the same lens and haloes, and the entry warns that the bright-source Euclid setting must be described as DeepLense Model II-like conditions, not as typical survey depth.

### D-056 | 2026-11-16 | P4 | Independent check of WP2: findings fixed; convergence rule fixed before the design runs
- **Verdict of the check:** no high finding. Confirmed: line of sight off is identical to before; pyHalo with no subhaloes gives line of sight and two-halo haloes only; the separate subhalo and line-of-sight mass sheets add up exactly to those of one joint realization; lenstronomy sorts multi-plane redshifts itself; keeping the image's own line of sight in the reference is the correct Gaussian-marginal choice; the 1/(M-1) scaling is right; a finite M biases the limit upwards (optimistic).
- **Medium, fixed:** the unknown-line-of-sight limit was still moving with M in the reviewer's probe, and no pass/fail rule existed. Now every image reports the limit at nested M (M/4, M/2, M from the same draws, at almost no extra cost); `scripts/p3_information.py` writes the median relative change between M/2 and M per class with a tolerance of 0.05 fixed here, before any run (`LOS_CONVERGENCE_TOLERANCE`). If it is not met, the value is reported as optimistic and the sealed-set runs use a larger M. The design configs (never run) now use M = 64 (nested 16/32/64); the separate doubled-sample variant is dropped.
- **Medium, fixed:** `snr_prior` keeps its meaning (line of sight known); the unknown-line-of-sight value is `snr_prior_los` (+ nested values, + `los_projection_kurtosis`, the excess kurtosis of the clutter along the signal direction as a Gaussianity check). Results record the effective `los_samples` and the rendering grid per variant.
- **Medium/low, documented:** the limit on instrument rungs is computed on the native instrument grid, an upper bound for the resampled images (pre-registration §4).
- **Low, fixed:** pyHalo's negative-convergence sheets now use the realization's own mass range (pyHalo's default is 10^7 to 10^10 whatever the rendered range; identical for the 7/10 used so far, checked: sheets and all lens kwargs equal); docstring corrected (the two-halo term gets no sheet); `validate_config` builds every variant's settings up front (bad instrument or setting names, `los_samples` in config-level overrides) and notes a `los_samples` without line of sight; stronger tests (dense formula check of the line-of-sight covariance, nested samples, convergence rule, instrument variant key, mass-sheet range).
- **Reproducibility, corrected statement:** while re-checking committed results I found that pyHalo-based images can differ in the last digits depending on what the same process computed before (measured: up to about 1e-8 relative, in the refit S/N; oracle and linear S/N about 1e-10), with or without today's changes. So pyHalo results reproduce to about 1e-8 relative, not bit for bit (images without pyHalo do reproduce bit for bit). D-055's "bit-identical" holds for the per-image values checked in the same call order; the general claim is this tolerance. No statistic is affected at this size.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The independent check of the line-of-sight work found no high-severity problem but showed that the unknown-clutter limit was still moving as the number of samples grew, with no pass/fail rule; a convergence rule with a fixed tolerance was therefore set before any run. Results now report nested sample sizes, a check of how Gaussian the clutter is, and clearer names. The entry also corrects an earlier claim: pyHalo images reproduce to a tiny relative tolerance, not bit for bit, which affects no statistic at this size.

### D-057 | 2026-11-16 | P4 | Design runs for F6 and R4 committed; the line-of-sight convergence rule failed; corrected estimator
- **Committed:** `results/p4/p4_design_los_v1.json` (F5 fiducial, F6 at 0.5 and 1; Mac, 4.5 h) and `results/p4/p4_design_r4_v1.json` (R4a, R4b on the Euclid grid; started after the docs-only commit `614f41e`, code identical to `9bae9bb`). Descriptive, no model. Also committed: the Kaggle copy of `p3b_information_pyhalo_v3` (`results/kaggle/p3b_information_pyhalo_v3/20261116-1230_618c10a/`) and `results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json` (`scripts/p3b_crosscheck.py`): the 5,000-image run reproduces on a second machine with other Python/numpy/scipy versions within the D-056 tolerance (numbers on `docs/generated/P3b_evidence.md`).
- **The D-056 convergence rule failed** for the unknown-line-of-sight limit in most class/variant cells (page shows each). Per that rule the plug-in values are reported as optimistic. An independent research note (scratchpad `research_los/NOTE.md`, agent-assisted; references not yet through the scripted search, so not citable) and my own independent toy check show why: the plug-in s^T (K + C_hat)^-1 s is biased upwards at every sample size (the quadratic form is convex in C), and a small step from M/2 to M cannot reveal the bias.
- **Corrected estimator (adopted for every later run; POST HOC with respect to the two design runs above, which stay as they are):** inflate the sample covariance by t*, the root of t (1 - theta(t)) = 1 with theta(t) = (1/n) sum_k t lambda_k / (1 + t lambda_k) over the eigenvalues of the K-whitened sample covariance (random-matrix deterministic equivalent); report it beside the plug-in (upper) and a 4-fold cross-fit (conservative). When no finite t* exists the image is flagged "too few samples" instead of reported. Toy check (Gaussian clutter, exact truth): plug-in +0.2% to +19% too high, inflated within 0.5% when finite, flagged when M is too small. Line-of-sight clutter is mildly non-Gaussian (kurtosis on the page), so the inflated value can stay a few percent optimistic; the bracket is reported.
- **New convergence rule (fixed before the re-run):** t* finite for at least 95% of images, signed median change of the inflated value from M/2 to M below 0.02 in size, and cross-fit <= inflated <= plug-in for at least 90% of images. D-056's metric is still reported.
- **Next:** re-run the line-of-sight design with the corrected estimator on Kaggle CPU (Srijeet allowed Kaggle CPU on 2026-11-16 and asked to keep the Mac load moderate), new versioned config.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The design runs for the line-of-sight and combined rungs were committed, and the convergence rule from D-056 failed in most cells, so those values are reported as optimistic. The reason is that the simple plug-in estimate is biased upwards at every sample size, so comparing two sample sizes cannot reveal the bias, like a ruler that is always a little short. A corrected estimator from random-matrix theory inflates the sample covariance, is reported beside the plug-in and a cross-fit version, and comes with a new rule fixed before the re-run; it is post hoc with respect to the two committed design runs.

### D-058 | 2026-11-16 | P4 | Independent check of the D-057 estimator: fixes before the Kaggle re-run
- **Verdict of the check:** the random-matrix inflation (t (1 - theta(t)) = 1), the K-whitening, the flat-parameter projection and the root finding are correct; toys with exact truth show the inflated value unbiased within Monte Carlo error.
- **High, fixed:** a run would have crashed at the very end if every image of a class was flagged or the samples were few (empty summary; NaN in strict JSON). Summaries of empty sets are now null, convergence dictionaries hold no NaN, `condition_number_max` uses `nanmax`, and `los_samples` must be 0 or at least 16 (checked before any work).
- **Medium, fixed:** the cross-fit averaged per-fold ratios whose denominators come from few held-out samples, which biases it upwards (E[1/sqrt(X)] > 1/sqrt(E[X])). It is now pooled over folds, mean(f^T b) / sqrt(mean variance), with at least 8 held-out samples per fold (otherwise reported as missing).
- **Medium, rule changed BEFORE the re-run (no result of it exists):** criterion (iii) of D-057 asked for cross-fit <= inflated <= plug-in in at least 90% of IMAGES. The check showed a correct estimator can fail that through cross-fit noise alone (80-82% in a Gaussian toy). It now compares the CLASS MEDIANS; the per-image share is still reported. Criteria (i) and (ii) unchanged.
- **Medium, fixed:** the tests could not see a missing K-whitening or a mis-scaled t* (their effect on the S/N is small unless samples are scarce). A new exact algebraic test (dense K^-1/2, t* from those samples, dense formula with that t*) fails for both deliberate bugs and passes for the code (mutation check run).
- **Low, fixed:** flat-parameter columns are normalised before their cutoff (as in prior_aware_snr); negative or NaN prior variances raise; bisection steps reduced (cost negligible, about 50 ms per image).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An independent check confirmed the corrected estimator and found issues that were fixed before the Kaggle re-run: a crash at the end when every image of a class was flagged, an upward bias in the cross-fit from averaging noisy ratios, and tests too weak to notice two deliberate bugs (now caught by an exact algebraic test). One pass criterion was changed from a per-image share to class medians, because a correct estimator could fail the old version through noise alone; this was done before any result of the re-run existed, so it could not be tuned to a result.

### D-059 | 2026-11-16 | P4 | WP3: the sealed shift ladder (generator, sealing, cost estimate) and the final-model splits
- **Ladder config** `configs/p4_ladder_v1.yaml`: the 21 rungs of pre-registration §3 (R0; F1 0.2/0.45/0.6 arcsec; F2 noise x2/x4/x8; F3 small/medium/large; F4 COSMOS twin and real galaxy, TEST galaxy pool (bucket 9); F5 pyHalo 0.025/0.05/0.1; F6 line of sight 0.5/1; F7 Euclid VIS, HST F160W; R4a, R4b), 2,500 per class per rung, base seed 20261201, split 4. Which rungs get the information limit on all images and which on the first 1,000 per class, with which nuisance set, and the cost budget are in the same file.
- **Registered** (`configs/split_registry.yaml`): final-model train (split 0), validation (1), domain-adaptation target (2, unlabelled, role train), validation sets for the shift fixes (3), the sealed R0 test set (4) with every rung as a test pairing of it, and a timing split (5, sanity) used only by the cost estimate. Distinct split ids give disjoint image seeds by construction; content hashes are kept for the hash check against training data.
- **Code:** `lenser.ladder` (config validation incl. registration of every rung as a pairing of R0; rung settings; rendering as the models see the images: noisy, R0 grid, instrument rungs resampled, per-image min-max, float16; scalar parameters and content hashes per image) and `scripts/p4_ladder.py` (`estimate`, `generate`, `seal`). Each rung is its own sealed set `data/sealed/p4_ladder_v1__<rung>/` (one top-level folder per rung, so its `SEAL.json` is committed under the existing `.gitignore` rule). Generation is resumable block by block; a block made with other code, config or packages stops the run; sealing requires every block complete and from one code state.
- **Plan detail settled here:** classes a factor does not change are re-rendered rather than linked; with the same seeds they are bit-identical to R0's (tested), so the pre-registered "re-use" holds in content and every rung stays self-contained.
- **Tests** on a tiny ladder: pairing image by image (same lens parameters; unchanged classes bit-identical; changed classes differ), instrument images on the R0 grid, resume of a deleted block reproduces it exactly, sealing catches a one-bit change and refuses incomplete or mixed sets, registration enforced.
- **Next:** the cost estimate (single process on the Mac, timing split only), then generation on Kaggle CPU sessions if within budget; otherwise stop and report.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The sealed shift ladder was built: one config defines every rung (blur, noise, lens variety, real galaxies, subhaloes, line of sight, instruments and the combined rungs), each rendered exactly as the models will see the images and sealed as its own test set. The final-model splits were registered with distinct split IDs, so their image seeds cannot overlap by construction, and content hashes are kept for the leakage check. It is like printing every version of an exam in advance, each in its own sealed envelope, with tests showing that a one-bit change or an incomplete set is caught.

### D-060 | 2026-11-16 | P4 | WP5 (family, evaluation, dry run, gap power) and the fixes from the independent check of WP3
- **WP5 built.** `configs/prereg_family_v1.yaml` is the confirmatory family of pre-registration §5 in machine-readable form (C2 + P-1..P-5 for the 5-seed ensemble of each of the three architectures: 16 tests, Holm at 0.05, 10,000 bootstrap resamples). `lenser.evaluate` expands it and computes every test from model probabilities on the sealed rungs and per-image information values (row i = the same sealed lens on every rung, so row indices are the lens ids of the cluster bootstrap); it never opens sealed data itself. `scripts/p4_family.py` prints the count and the Holm levels and checks that every rung exists in the ladder, every hypothesis is in the pre-registration, the stated family size equals the count, and 1/(B+1) is below the smallest Holm level. `scripts/p4_power_gap.py` (config `configs/p4_power_gap_v1.yaml`) gives the power of the gap tests at the pre-registered sample size (normal approximation with the bootstrap standard error).
- **Dry run (tests/test_dry_run.py):** the complete path in a temporary git repository: generate a tiny ladder, seal it, tag the pre-registration, train throw-away models (the lensing-blind floor), freeze and tag them, open every rung only through `open_sealed_set`, load models only through `frozen_model_path`, compute the information limit, run all 16 tests with Holm, then show that tampering is still refused. It found one gap, fixed: a test whose statistic is undefined on the data aborted the whole family; it now counts as NOT supported (p = 1) with the reason reported (pre-registration §6).
- **Independent check of WP3 (e71cf7e): rendering sound** (hashes match training's definition, stored R0 images byte-identical to the training path, pairing holds, galaxy pool honoured, .gitignore commits each SEAL.json). **Sealing fixed:** it now refuses (1) a set generated under other sealed settings than the current config, (2) any stray, stale or missing file or a sub-folder, (3) a set whose generation run was dirty (generation itself refuses a dirty tree unless --allow-dirty, and such a set can never be sealed), and checks the generation results file lists exactly the folder's files. (4) The block stamp now covers only what determines the images (sealed settings, rendering code `src/lenser` + the generator, packages, platform, COSMOS catalogue hashes for real-galaxy rungs), so information, budget or timing edits and unrelated configs no longer invalidate finished blocks (`provenance.code_fingerprint(paths=...)`). Also: blocks are saved as each finishes; sidecars and array shape/dtype validated; the results-file check happens before rendering; a `disjoint` subcommand checks sealed hashes against training hash lists (the training-data job must write its hash list); hash docstring corrected for instrument rungs.
- **Estimate fixed:** a warm-up image before timing, three information images per class, classes a rung does not change found from the data (first timing image vs R0's) and not counted twice, upload size reported, budget rationale written in the config (about ten 12-hour 4-core Kaggle CPU sessions for the information limit, four for generation). A first estimate run made with the unfixed code (started before the check) is discarded and NOT committed; the ladder config's information, budget and timing parts were therefore still editable.
- **Pre-registration (draft v2) amended:** unchanged classes are re-rendered bit-identically (not linked); F6 for all classes (no fallback needed) with the line-of-sight convergence gate before sealing F6/R4b; the D-057/D-058 estimator and rule; generation on Kaggle CPU or the Mac with seal/disjoint checks.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The confirmatory family was written as a machine-readable config, evaluation code computes every test from model probabilities on the sealed rungs, and a script checks the count and the Holm levels. A dry run walks the complete path in a throwaway repository, from generating and sealing a tiny ladder to tagging, freezing, opening the sealed sets and running all tests, like a fire drill before the real thing; it found one gap (an undefined statistic aborted the whole family), which now counts as not supported. The independent check of the ladder found the rendering sound and led to stricter sealing rules, such as refusing stray files and sets made from dirty code.

### D-061 | 2026-11-16 | P4 | Independent re-check of WP3 fixes and WP5: findings fixed before the tag
- **Verdict of the re-check:** the sealing fixes hold (edited sealed settings, stray/missing files, folders, dirty runs, mixed stamps and mismatched results files are all refused; SEAL.json covers everything a model reads; the narrowed code fingerprint covers everything rendering reads). Every one of the 16 tests is computed as §5 states; Holm and the undefined rule are correct.
- **High, fixed: errors no longer look like results.** `run_family` caught every ValueError, so a truncated array, a short information array or a class-name typo became "not supported, p = 1". Now only `lenser.confirmatory.UndefinedStatistic` (a statistic undefined on the data) does that; inputs are validated first (every probability array present, shape and validity; information arrays; class, measure and field names per kind); any other problem stops the run.
- **High, fixed: the gap-power table was ~100x too optimistic.** The first construction only sharpened probabilities, so no prediction changed and the paired statistic was almost noise-free. It was never committed. The new simulation (`scripts/p4_power_gap.py`, config replaced before any committed run) flips predictions as a shortcut collapse would (true vortex images lost to other classes, others confidently called vortex), measures the ACHIEVED gap increase and its bootstrap standard error, and reports the McNemar part exactly.
- **Medium, fixed: the dry run hid failures.** It now uses the canonical loader (`lenser.evaluate.load_sealed_rung`: labels from block files, lens ids from sidecars, order checked), distinct models per unit, more images, toy features that can see substructure, and asserts that NO test is undefined.
- **Medium, fixed: rows are the same lenses.** `run_family` takes each rung's labels and lens ids from the sealed files and refuses rungs whose rows differ; missing information values are counted per test (C2, P-3).
- **Medium, settled in the pre-registration:** the robustness rule is defined (point estimate in the hypothesised direction for at least 80% of members: 4 of 5, or 3 of 3 with the allowed 3-seed cut; P-1 needs both parts; C2 exempt) and implemented (`share_of_seeds` in the family file); P-5 scales the ensemble after pooling with one temperature (members with their own for the robustness rule).
- **Medium, fixed: order of events.** The final training and validation images follow from their registered seeds, so their content hashes are recorded BEFORE the tag (`scripts/p4_training_hashes.py`, `configs/p4_final_data_v1.yaml`; the training job must reproduce the digests); `disjoint` verifies every seal first and writes a results file. §10 reordered accordingly.
- **Low, fixed:** sealing from the command line needs a committed, unmodified ladder config; numba in the block stamp; the COSMOS mount path removed from the sealed settings (file hashes stay); stricter `p4_family.py` (three unique model units, robustness share); tests with a distinct planted answer per unit and per test, and checks that P-3 is directional and P-5 uses the scaled probabilities.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The re-check confirmed the sealing fixes and found two serious problems, fixed before the tag: any input error had been silently treated as a not-supported result, and the power simulation for the gap tests (power is the chance a test detects a real effect) was far too optimistic because it never changed any prediction. Errors now stop the run, and the new power simulation flips predictions the way a shortcut collapse would. The robustness rule across seeds was defined, and the training images' hashes are recorded before the tag so the training job must reproduce them.

### D-062 | 2026-11-17 | P4 | F6 gate: line-of-sight design v2 (half strength) and the ladder cost estimate
- **Line-of-sight design v2, normalisation 0.5** (`results/p4/p4_design_los_v2_half.json`, Kaggle CPU, pinned `a547574`, clean): with the corrected estimator the vortex class passes the D-058 rule (t* finite for every image, signed change from 32 to 64 samples well inside 2%, class medians ordered cross-fit <= inflated <= plug-in); the cdm class fails it narrowly (signed change just over 2%; everything else passes). The bracket is tight (numbers on the page). By the rule fixed beforehand, the cdm values on F6 are reported as optimistic, and the information-limit runs on the sealed F6 and R4b sets use M = 128 line-of-sight samples. That setting goes into those runs' own versioned config, because `configs/p4_ladder_v1.yaml` was used by a committed result and is never edited.
- **Full strength (normalisation 1):** the first Kaggle session reached its time limit after 7 of 8 blocks; version 2 of the kernel resumes from them (`kernel_sources` attached; same pinned commit, so the block stamps match).
- **Ladder cost estimate committed** (`results/p4/ladder_cost_v1.json`): made at commit `4df9090`; the D-061 changes after it did not touch the estimate's timing or projection code or anything it imports (checked with `git diff`). Within budget: generation and disk far below, information limit about a third of its budget, dominated by the line-of-sight rungs (M = 128 for F6/R4b raises that part but stays within budget). Classes a rung does not change are detected from the data (e.g. the pyHalo rungs change only cdm).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The half-strength line-of-sight design run passed the D-058 rule for the vortex class and narrowly failed it for CDM, so by the rule fixed beforehand the CDM values on that rung are reported as optimistic and the sealed-set information runs use more line-of-sight samples. Because a config used by a committed result is never edited, that setting goes into new versioned configs. The ladder cost estimate was committed and came out within budget, dominated by the line-of-sight rungs.

### D-063 | 2026-11-17 | P4 | Independent audit of the P4 preparation (D-046 to D-062): fixes, corrections, one open cost decision
- **Audit** `docs/audits/P4_prep_audit.md` (independent reviewer; repo path, phase goal and checklist only). Confirmed: no tags exist, no sealed set or P4 model exists, nothing evaluated on a shifted set; every results file clean and its stored config equal to the committed one; every recomputed number matches its results file; R0 renders bit-identically on the Mac and on Kaggle; the seal, registry, statistics and family file match the text.
- **F1 fixed:** the "intermittent" failure was `test_seal_refuses_incomplete_or_mixed_sets`, which only passed when the working tree had uncommitted changes (it relied on the tree being dirty to test the dirty-run refusal); the test now marks the run dirty explicitly. The sealing code itself was correct.
- **F2 fixed:** the §2 adequacy check could never fail (the selected epoch has the best validation NLL by definition). New rule: adequately trained if the best validation NLL improved on the best NLL within the first 80% of the budget by less than 2% of the total improvement.
- **F3 fixed:** the lensing-blind feature list is committed (`configs/p4_lensing_blind_v1.yaml`, with its penalty); `peak_flux` dropped, because it is 1 for every min-max scaled image (tested).
- **Corrections to earlier entries (entries themselves left as written):** D-062 says the cost estimate was made at `4df9090`; the file records `7773ed0` (the estimate code is identical in both, so the result stands). D-057 says the Mac/Kaggle reproduction is within the D-056 tolerance; D-056's figure (about 1e-8) was for repeated runs on one machine, the cross-machine maximum is larger (on the page), still far below any statistical effect.
- **Pre-registration amended:** C2 is reported as a pre-registered replication on fresh lenses (the design runs already show it descriptively); P-4 is framed relative to the lens-marginalised (refit) signal, because the prior-aware S/N for the benchmark's fixed lens stays high; M = 128 for the sealed F6/R4b information runs (D-062); glossary wording updated; the line-of-sight research note copied into `docs/research/P4_research_los_estimator.md` (not citable).
- **Missing piece added:** the R0/F3 prior-aware design run promised by WP1 (`configs/p4_design_prior_v1.yaml`, registered; run on the Mac).
- **OPEN, for Srijeet (rule 8, stop and report):** the line-of-sight information limit costs far more on Kaggle CPU than the Mac-based estimate projected (the committed design run's Kaggle time per image against the estimate's), and M = 128 doubles its sampling part. Keeping the pre-registered first 1,000 images per class on F6 and R4b would likely exceed the information budget. No confirmatory test uses F6/R4b information values (C2 uses F5; P-3 uses R0, F2, F3), so the options touch secondary results only: (a) a smaller pre-stated subset on F6/R4b (e.g. the first 250 per class); (b) keep 1,000 and accept several weeks of Kaggle CPU sessions; (c) M = 64 with the cdm values labelled optimistic. A re-estimate on the machine that will run it comes first. The pre-registration marks this OPEN.
- **Still to do before the tag (from the audit):** the final-model training config (recipe of §2 as code), the settings of the P6 fix data (domain-adaptation target, augmentation, condition-aware temperature), and their hash checks; the sealed sets themselves.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An independent audit of the P4 preparation confirmed that nothing had been evaluated on a shifted set and that every recomputed number matched its results file; its findings were fixed, including a test that only passed on a dirty working tree and an adequacy check that could never fail. Two earlier entries were corrected in a note rather than rewritten. One cost question was stopped and reported to Srijeet (rule 8): the line-of-sight information limit was much more expensive on Kaggle CPU than estimated, with three options that affect only secondary results.

### D-064 | 2026-11-17 | P4 | Prior-aware design run committed; real-galaxy rungs of the sealed ladder generated and sealed on the Mac
- `results/p4/p4_design_prior_v1.json` (R0 and F3 small/medium/large, new design lenses, prior-aware limit; Mac, clean): descriptive. For an observer who knows the lens POPULATION, the vortex signal collapses as soon as the lens population widens even slightly, while the cdm signal falls much less (numbers on `docs/generated/P3b_evidence.md`). This is the mechanism behind prediction P-1 measured with the D-052 yardstick: in the benchmark, most of the vortex's apparent signal is information about the fixed lens. No model involved; no confirmatory claim.
- Sealed on the Mac (they need the local COSMOS files): `p4_ladder_v1__F4_cosmos_twin`, `__F4_cosmos`, `__R4a`, `__R4b` (generation results `results/p4/ladder/*.json`, clean; every seal verified; every source galaxy from the TEST pool, the same galaxies on the four rungs). Their `SEAL.json` files are committed now; the image data stay local and gitignored.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A design run showed, descriptively, that for an observer who knows the lens population the vortex signal collapses as soon as that population widens slightly, while the CDM signal falls much less: in the benchmark, most of the vortex's apparent signal is really information about the fixed lens. This is the mechanism behind prediction P-1. The four real-galaxy rungs were generated and sealed on the Mac because they need the local COSMOS files; their seals are committed while the images stay local.

### D-065 | 2026-11-17 | P4 | Line-of-sight information subset decided by Srijeet
- **Decision (Srijeet, 2026-11-17, option (a) of D-063):** on the line-of-sight rungs F6 (both strengths) and R4b, the information limit is computed on the first 250 images per class, with M = 128 line-of-sight samples. All other rungs keep the pre-registered subsets (all images on R0, F3, F5; first 1,000 per class elsewhere).
- **Why acceptable:** no confirmatory test uses F6/R4b information values; the descriptive line-of-sight results keep a pre-stated, fixed subset; the cost stays within the information budget.
- Pre-registration §4 updated (the OPEN item is closed). The information runs on the sealed sets get their own versioned configs carrying these sizes; `configs/p4_ladder_v1.yaml` stays unchanged (a committed result used it).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Srijeet chose option (a) of D-063: on the line-of-sight rungs the information limit is computed on a smaller, pre-stated subset of images with M = 128 line-of-sight samples, while all other rungs keep their pre-registered subsets. This is acceptable because no confirmatory test uses those values, the subset is fixed in advance, and the cost stays within budget. The ladder config stays unchanged, and the sizes go into new versioned configs.

### D-066 | 2026-11-17 | P4 | Twelve ladder rungs sealed on Kaggle (group A); where the sealed images live
- `lenser-p4-ladder-v1-gen-a` (Kaggle CPU, pinned `400fb19`) generated and sealed R0, F1 (3), F2 (3), F3 (3), F7 (2). Checked here: each `SEAL.json` lists exactly the files of its clean generation results file, every block record matches its seal entry, 2,500 images per class. Committed: the 12 `SEAL.json` files and generation results (`results/p4/ladder/`).
- **Where the images live:** the sealed image arrays (several GB) stay in the Kaggle kernel outputs, where the evaluation will run (they are attached to the evaluation kernel, which opens them through `lenser.seal.open_sealed_set` against the committed seals). Locally only the seals and block records are kept; downloading every image file one by one was too slow and is not needed.
- **Consequence for the leakage check:** `p4_ladder.py disjoint` verifies each seal against the images, so it runs where the images are (a small Kaggle CPU job), against `results/p4/final_data_hashes_v1.json`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A Kaggle job generated and sealed twelve rungs (group A), and each seal was checked against its clean generation results file. The sealed images stay in the Kaggle outputs, where the evaluation will run and open them only through the seal check, while only the seals and block records are kept locally, because downloading every file was too slow and not needed. So the leakage check must also run where the images are.

### D-067 | 2026-11-17 | P4 | Literature search v5: the papers behind the P3b/P4 methods, simulators and data
- `configs/p1_lit_search_v5.yaml` = v4 (same queries and known ids) + 24 known ids for pyHalo, lenstronomy, line-of-sight lensing, real substructure detections and non-detections, consistency resampling, DANN, the inverse-covariance bias, the COSMOS sample and the SLACS, BELLS and Euclid Q1 lens samples (from the research notes in `docs/research/`). Run committed (`results/p1/lit_search_v5.json`, clean): every new id resolved; titles and abstracts read before screening (screening amendment 5). One paper newly returned by the unchanged queries since v4 (Euclid DR1 lens segmentation) was read: data context, no threat to the novelty angle.
- `paper/refs.bib` regenerated from v5: 108 entries (was 85), all pass `make verify-bib-online`; no existing key changed. `scripts/make_bib.py`, `scripts/p1_report.py`, the P1 tests and the Makefile now read v5.
- Not on arXiv, so not yet in the bibliography: Holm (1979), McNemar (1947), Efron's bootstrap; they need DOI support in the bibliography builder (paper stage, P7).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The literature search was extended (v5) with the papers behind the methods, simulators and data used since P1, all resolved and read before screening, and the bibliography was regenerated and verified online. Classic statistics papers that are not on arXiv (Holm, McNemar, Efron's bootstrap) need DOI support before they can be cited. A same-day correction records that the commit actually renamed two existing citation keys and broke tests; keys can now be fixed in the screening file, and commits are made only after a passing test run has been read.
- **Correction (same day, before anything else used it):** commit `51e3b3d` went in with two failing tests: two new papers collided with existing keys (same first author and year), the builder renamed `collaboration2025` and `vegetti2009`, and text citing them broke; the statement above that no existing key changed was wrong at that commit. Fixed: the screening file may now fix a paper's key (`key:`), the two new papers carry explicit keys, no existing key changes (checked against the previous `refs.bib`), a test covers the rule, and the full suite passes. Process fix: commits are made only after the test run is read and passes.

### D-068 | 2026-11-17 | P4 | Real NASA/ESA data: what will be used, how, and when
- **Research:** `docs/research/P4_research_real_data.md` (agent-assisted; archive metadata only).
- **U11 (pre-registered exploratory look, after P5; §9):** real HST lens images closest to the training pixel scale: SLACS (ACS F814W), BELLS (ACS F814W) and BELLS GALLERY (WFC3/UVIS F606W), about 120 lenses, from MAST (public; acknowledgement and dataset DOI required); Euclid Q1 grade-A lenses (250; 0.1 arcsec pixels, a resolution shift; Zenodo record vs ESA terms conflict, so the stricter ESA non-commercial terms are recorded). Within those, the published substructure analyses give weak tags only: 28 non-detections (11 SLACS, 17 BELLS GALLERY) and one contested detection (SDSS J0946+1006). They are reported as context, never as validation (rule 12).
- **How (before U11 runs):** a scripted, checksummed acquisition (MAST cutouts with recorded dataset DOIs; Euclid files with their record), a data card per sample, and a pre-stated preprocessing (cutout size and centring, resampling to the R0 grid, whether and how lens light is subtracted) written BEFORE any frozen model sees a real image.
- **Not now (scope, `docs/later.md`):** a realism rung with real correlated HST noise (CANDELS blank fields, CC BY 4.0) or empirical HST/Euclid PSFs would strengthen F7/R4 but would be a new rung; JWST COWLS lenses (terms of the images unknown); flux-ratio quasar samples (not images; citation context only).
- **Papers:** the papers behind these samples and analyses enter through the next scripted search before they are cited.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** For real NASA/ESA data, the plan is a label-free look after P5 at real HST lens images (SLACS, BELLS) and at Euclid Q1 lenses, with published substructure analyses used only as weak context tags, never as validation. Before any frozen model sees a real image, the download is scripted and checksummed, each sample gets a data card with its terms of use, and the preprocessing is fixed in advance. Extra realism rungs with real HST noise or measured blur patterns are moved to the later list to keep the scope under control.

### D-069 | 2026-11-17 | P4 | Resuming Kaggle jobs: a kernel's own earlier output is not restored; attach finished blocks as a zipped dataset
- **Found:** version 2 of `lenser-p4-design-los-v2-full` (resume with `kernel_sources` pointing at itself) logged "restored 0 finished blocks" and recomputed from scratch; at about 6,000 s per block it could not finish within the 12-hour session limit either.
- **Probed (throw-away kernel `lenser-input-probe`, listing /kaggle/input only):** a dataset uploaded from a folder is FLATTENED by Kaggle (the folder name the restore step looks for disappears); a dataset uploaded as our own zip that contains the folder keeps it.
- **Fix:** the first session's 7 finished blocks (downloaded the same morning, one consistent stamp) were uploaded as the private dataset `srijeetbanerjee/lenser-los-v2-full-chunks-z` (zip keeping the folder) and attached to version 3 (`dataset_sources`), with the same pinned commit, so the block stamps can match; the stamp check still refuses blocks from other code, config or package versions. A first flattened upload (`lenser-los-v2-full-chunks`) is unused.
- **Rule from now on:** to resume a Kaggle job, attach its finished blocks as a zipped dataset (or split the work so each kernel finishes in one session); never rely on a kernel's own output.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Resuming a Kaggle job by attaching its own earlier output did not work: it restored nothing and started over. A probe showed that Kaggle flattens folders when a dataset is uploaded from a folder but keeps them when we upload our own zip, so the finished blocks were uploaded as a zipped private dataset and attached, with the same pinned commit so the stamps match. The rule from now on: resume by attaching finished blocks as a zipped dataset, or split the work so each kernel finishes in one session.

### D-070 | 2026-11-17 | P4 | F6 design run at full line-of-sight strength committed; M = 128 kept
- **Result committed** (`results/p4/p4_design_los_v2_full.json`, Kaggle CPU, pinned `a547574`, clean; resumed from the zipped dataset of finished blocks, D-069; the job log confirms the 7 earlier blocks were restored and only the last one was computed). Numbers on `docs/generated/P3b_evidence.md`.
- **Reading by the rule fixed beforehand (D-058):** at normalisation 1 both classes pass the corrected-estimator check with M = 64 (t* finite for every image, signed change from 32 to 64 samples inside 2%, class medians ordered cross-fit <= inflated <= plug-in). The older D-056 check still flags cdm, which is why D-057/D-058 replaced it.
- **Decision:** M = 128 on the sealed F6/R4b information runs stays as decided (D-062, D-065). It was triggered by the half-strength result, and a design run that happens to converge at full strength is no reason to relax a pre-stated, more conservative setting.

### D-071 | 2026-11-17 | P4 | Group B: two rungs sealed; the three remaining rungs split so each Kaggle session fits in 12 hours
- **Sealed and committed:** `lenser-p4-ladder-v1-gen-b` (pinned `400fb19`) generated and sealed F5_pyhalo_0.025 and F5_pyhalo_0.05 before its 12-hour limit. Same checks as D-066: each `SEAL.json` lists exactly the files of its clean generation results file, the block records match their hashes, 2,500 images per class. The images stay in that kernel's output.
- **Not finished:** F5_pyhalo_0.1 (only its cheap no_sub blocks), F6_los_0.5, F6_los_1. Measured on Kaggle CPU, one block of 250 images costs about 9 times the Mac's per-image render time of `results/p4/ladder_cost_v1.json` times 250 (calibrated on the two finished F5 rungs, whose wall times agree). F5_pyhalo_0.1 alone then needs about 11 hours, too close to the limit; the F6 rungs fit one session each.
- **Plan (no new science code; the simulator and `scripts/p4_ladder.py` are unchanged since `400fb19`, so the rendering-code fingerprint in every block stamp is the same):**
  - `kaggle/jobs/p4_ladder_v1_rungs/job.py`: the group-B generate-and-seal loop with the rung list as an argument. Kernels `gen_f6a` (F6_los_0.5) and `gen_f6b` (F6_los_1).
  - `kaggle/jobs/p4_ladder_v1_rungs/blocks.py`: renders chosen blocks of one rung with exactly `generate`'s stamp and files, but writes no results file and no seal. Kernels `f5x_part1` and `f5x_part2` render the ten slow cdm blocks of F5_pyhalo_0.1, five each.
  - Then kernel `gen_f5x` restores those blocks from a zipped dataset (D-069), renders the cheap blocks, writes the results file and seals. `generate` re-checks every restored block (count, hashes, shape, dtype, stamp); a block from a different code or package set is re-rendered, never mixed in.
  - Test `test_block_subset_job_matches_generate`: blocks from the split job are byte-identical to `generate`'s, are reused (not re-rendered), and give the same results file content.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Group B sealed two pyHalo rungs before the session time limit; the three remaining rungs did not all fit, so the slowest one is split into parts that render chosen blocks, followed by a job that restores those blocks, renders the cheap ones and seals the rung. The simulator and the ladder script are unchanged, so every block carries the same rendering-code fingerprint, and a test shows that the split blocks are byte-identical to normal generation. It is like baking one large cake in several ovens from the same recipe and checking that every slice matches.

### D-072 | 2026-11-18 | P4 | Leakage check of the sealed ladder runs on Kaggle; F6 rungs sealed
- `lenser-p4-ladder-v1-gen-f6a` / `-gen-f6b` (pinned `7982844`) sealed F6_los_0.5 and F6_los_1; same checks as D-066; committed (20 of 21 rungs).
- `kaggle/jobs/p4_ladder_v1_disjoint/job.py`: attaches every ladder kernel output plus the private zipped dataset `lenser-ladder-cosmos-z` (the four real-galaxy rungs made on the Mac, each verified against its seal before upload), links into `data/sealed/<set>/` only an attached copy whose `SEAL.json` is byte-identical to the committed one, then runs `p4_ladder.py disjoint` (seal verification of every file + content-hash disjointness against `results/p4/final_data_hashes_v1.json`). Tested (`test_disjoint_job_links_only_committed_seals`). Runs after the last rung is sealed.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The two line-of-sight rungs were sealed, and a leakage-check job was prepared that gathers every sealed set, accepts only copies whose seal is byte-identical to the committed one, re-verifies every file, and checks that no sealed image matches any final training or validation image by content hash. Running it where the images live keeps the same guarantees without moving the images around.

### D-073 | 2026-11-18 | P4 | The F5_pyhalo_0.1 sealing job refused the restored blocks: astropy 8.0.2 -> 8.0.3 on PyPI
- `lenser-p4-ladder-v1-gen-f5x` v1 stopped at the stamp check (`_block_done`): the ten cdm blocks from the two parts carry astropy 8.0.2; the new session installed 8.0.3 (released in between; `pyproject.toml` allows `>=8.0,<9`). A probe kernel printed the new stamp: astropy is the only difference. Nothing was mixed or sealed: the guard did its job.
- **Fix:** the sealing launcher installs `astropy==8.0.2` (`PIP_PINS`), the version of every other block of this rung; the stamp check then passes only if the whole environment matches. Not changed for already sealed rungs (their stamps are fixed in their blocks).
- **Lesson:** a resumable or split job must pin every stamped package version, not just the code. Before evaluation, the evaluation environment is recorded the same way; the images are already rendered, so later package drift cannot change them.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The sealing job for the strongest pyHalo rung refused its restored blocks because a newer astropy patch version had been released between sessions, so the stamp no longer matched; nothing was mixed or sealed, which means the guard did its job. The fix pins astropy to the version used for every other block of that rung. The lesson: a resumable or split job must pin every stamped package version, not just the code.

### D-074 | 2026-11-18 | P4 | Information-limit configs for the sealed ladder (written now, run after the tag)
- **All 21 rungs sealed** (F5_pyhalo_0.1 by `lenser-p4-ladder-v1-gen-f5x` v2: the 20 files of the two parts were reused byte-identical).
- **Six configs** `configs/p4_info_sealed_v1_{a1,a2,b,c,d,e}.yaml`, run with the existing `scripts/p3_information.py` (no new science code): a1 = every image of R0 and F3; a2 = every cdm image of F5 (F5 changes only cdm); b = first 1,000 per class of F1, F2, F7; c = first 1,000 per class of the real-galaxy rungs F4 (both) and R4a with the minimal image-source nuisance set; d = first 250 per class of F6 (both), M = 128; e = first 250 per class of R4b, M = 128, image-source nuisance set. Registered (append-only) as test pairings of `p4_ladder_v1_R0/test`.
- **Why the same lenses:** the information script and the ladder use the same seed rule (`image_seed(base_seed, split_id, class, index)`), and every variant must equal its rung's simulator settings: `tests/test_info_sealed_configs.py` checks that, every rung covered once, the pre-registered subset sizes, M and nuisance sets (three deliberate config errors each made it fail).
- **When:** only after `prereg-v1`. C2 (F5) and P-3 (R0, F2, F3) use these values; computing them before the tag would show a confirmatory result before the plan is locked.
- **Where and cost (projection from `results/p4/ladder_cost_v1.json`, Mac timing):** about 83 Mac CPU-hours in all, about two thirds of it the line-of-sight rungs. Kaggle CPU was about 9 times slower per worker on the F5/F6 jobs, so the Mac (4 workers, kept awake) is the better machine: about 21 hours of wall time. The real-galaxy rungs need the local COSMOS files anyway.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** With all rungs sealed, six information-limit configs were written that cover every rung once with the pre-registered subsets, sample numbers and nuisance sets, and a test checks that each config matches its rung's simulator settings. They run only after the pre-registration tag, because confirmatory tests use these values and computing them earlier would reveal a confirmatory result before the plan is locked, like peeking at the answer key. The Mac was judged the better machine for these CPU runs; D-084 later notes that the cost figures here were typed projections, not script output.

### D-075 | 2026-11-18 | P4 | A timed-out Kaggle kernel's output cannot be attached to another kernel
- The leakage-check job (D-072) found every sealed set except F5_pyhalo_0.025 and F5_pyhalo_0.05. A probe kernel showed why: `kernel_sources` mounts the output of `gen-a` (finished normally) under `/kaggle/input/notebooks/<user>/<kernel>/`, but nothing at all of `gen-b`, whose session was stopped at the 12-hour limit. Its output can still be downloaded through the API.
- **Fix:** the two sets were downloaded from `gen-b` and uploaded as the private zipped dataset `lenser-ladder-genb-z`; the leakage job attaches it instead of `gen-b`. The job still uses only copies whose `SEAL.json` equals the committed one, and `disjoint` re-verifies every file against the seal.
- **Rule from now on:** a Kaggle job that produces data other jobs need must finish inside one session (or its data must be re-uploaded as a dataset). Sealed images for the evaluation come from finished kernels or zipped datasets only.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The leakage job could not see the two sets from a Kaggle session that had been stopped at its time limit: Kaggle does not attach a timed-out kernel's output to another kernel, although it can still be downloaded. Those sets were downloaded and re-uploaded as a zipped private dataset, still accepted only if their seals match and every file re-verifies. The rule: data that other jobs need must come from a kernel that finished normally, or from a re-uploaded dataset.

### D-076 | 2026-11-18 | P4 | Final-model training config fixed before the tag (audit U5, training part)
- `configs/p4_final_models_v1.yaml`: the §2 recipe as code. ResNet-18 from scratch with the upstream Adam/one-cycle recipe of the P3 v2 diagnostic; ResNet-18 ImageNet-pretrained and ViT-Tiny with the AdamW warm-up/cosine recipes of P3 (v2 and sim v1 respectively); 50 epochs each, best validation NLL kept, 5 seeds; data = the registered final splits (train 0, validation 1) with NO test split. A test checks every recipe against the P3 configs it copies.
- **Same data as the leakage check:** `lenser.baselines` gained `expected_hashes`: the training job re-renders the images and stops unless each split reproduces the per-split digest recorded before the tag (`results/p4/final_data_hashes_v1.json`). Tested with a changed image, a missing split and a wrong split id.
- **No test split:** `run_one` now trains and saves weights and validation logits without any test data (the P3 behaviour with a test split is unchanged); the final models meet test images only through `lenser.seal.open_sealed_set`, after both tags.
- **Cost (rule 9):** the committed estimate `results/p4/gpu_estimate_v1.json` gives about 22.75 T4 GPU-hours for all 15 runs (plus about 18 minutes of image generation per session). Planned as four Kaggle GPU sessions (resnet18; resnet18_pt; vit_tiny seeds 0-2; vit_tiny seeds 3-4), each under 7 hours, two at a time. **Needs Srijeet's approval before launch**, and runs only after `prereg-v1`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The final-model training recipe was written as a config before the tag: the three model types with the recipes copied from P3 (checked by a test), a fixed epoch budget, the best validation NLL kept, several seeds, and the registered training and validation splits with no test split at all. The training job re-renders the images and stops unless they reproduce the hashes recorded before the tag, so the models are trained on exactly the data the leakage check cleared. The GPU estimate is written down, and training needs Srijeet's approval and the tag before launch.

### D-077 | 2026-11-18 | P4 | Leakage check of the whole sealed ladder passed (§10 step 3 complete)
- `results/p4/disjoint_v1.json` (Kaggle CPU `lenser-p4-ladder-v1-disjoint` v2, pinned `c613944`, clean): all 21 sealed sets verified file by file against their committed seals, and no sealed image equals any final training or validation image by content hash (`n_sealed` and the training counts are in the file). Inputs: the finished ladder kernels plus the zipped datasets of D-072 and D-075.
- Still outside this check (audit U6): the DANN target split and the fix-validation split of `configs/p4_final_data_v1.yaml` (splits 2 and 3) and any augmentation draws; they come from registered seeds disjoint by construction, and get their own hash check when their configs are written (P6 settings, before the tag).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The full leakage check passed: every sealed set was verified file by file against its committed seal, and no sealed image equals any final training or validation image by content hash. Some training-side data for the later fixes were not yet included and get their own hash check once their configs are written. This is the rule-4 check (no exam question in the homework) done on the real data.

### D-078 | 2026-11-18 | P4 | Settings of fixes 3-5 fixed before the tag (audit U5/U6; research note `docs/research/P4_research_fix_settings.md`)
Decision only; configs, hashes and code follow in their own commits. R0 values: `psf_fwhm` 0.087″, `background_rms` 0.01 (preset `deeplensesim_model_I`).
- **Fix 3, realism augmentation (ResNet-18 pretrained, seeds 0-4, recipe of model b unchanged).** Each training image is RE-RENDERED by the simulator (blur before noise, as physics and the F1/F2 rungs do; post-hoc blur/noise on stored min-max images would be unphysical) with conditions drawn per image from a new random stream `augment` (component 7; other streams unchanged): PSF kept at 0.087″ with probability 1/2, else log-uniform on [0.087, 0.6]″; noise kept at 0.01 with probability 1/2, else log-uniform on [0.01, 0.08]; independent. Same lenses as the training split (`p4_final_v1` split 0, 30,000 per class), one augmented copy shared by all seeds; checkpoint = best NLL on the split-1 lenses rendered with the same draw rule. No new registry entry: the seeds are the registered train/val splits; the renders are identified by their config and content hashes. **Reporting:** F1 and F2 lie inside the training conditions of fix 3 and are labelled "covered by augmentation"; claims of generalisation rest on F3-F7 and R4.
- **Fix 4, DANN (ResNet-18 pretrained, seeds 0-2).** Unlabelled target = R4a-like images rendered from split 2 (`dann_target`): Euclid VIS on its own grid resampled to R0 (the ladder's path), F3-medium lens spreads, real COSMOS galaxies from the TRAINING pool (hash buckets 0-7; never 8 = validation or 9 = test). Balanced, 10,000 per class (indices 0-9,999) for training plus 1,000 per class (10,000-10,999) held out as a label-free diagnostic. Domain head on the 512-d pooled features: 512→1024→1024→1, ReLU, binary cross-entropy; gradient-reversal weight λ_p = 2/(1+exp(−10p)) − 1, p = step / total steps (Ganin et al.); otherwise model b's recipe (AdamW 3e-4, warm-up 2, cosine, 50 epochs); each step 128 source + 128 target images. Checkpoint = lowest R0-validation NLL among epochs with p ≥ 0.5. No target label is ever used. **Reporting:** R4a is DANN's matched target ("in-domain for DANN"); the balanced class mix is optimistic.
- **Fix 5, condition-aware temperature.** log T = a + b·ln(ψ/0.087) + c·ln(σ/0.01), ψ = `psf_fwhm`, σ = `background_rms` read from a rung's settings; (a, b, c) minimise the pooled NLL with equal weight per condition, on split 3 (`val_shift`): the first 3,000 lenses per class rendered at 7 conditions (R0, the three F1 and the three F2 settings). Applied to every model and to each pooled ensemble. **Only on R0-grid rungs** (R0, F1-F6), where ψ and σ are the rung's settings; F3-F6 have R0 values, so there it equals a refitted scalar temperature. **Not applied to F7, R4a, R4b**: their noise is on another scale and mapping it would be an extrapolation invented now; reported as "not applicable". On F1/F2 the fit conditions equal the rung's own: labelled "fitted at the rung's own condition" (an upper bound for known-condition calibration). Leave-one-condition-out NLL on split 3 is reported as a check of the form only.
- **Leakage (U6):** content hashes of the augmented train and validation renders, the DANN target set and the 7 × 9,000 validation-shift renders are recorded before the tag and checked against all sealed sets with `disjoint`.
- **Literature:** the DANN, temperature-scaling and calibration-under-shift papers of the note enter only through a scripted literature search before they are cited.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The settings of fixes 3 to 5 were fixed before the tag. Fix 3 re-renders training images under randomly drawn blur and noise (realism augmentation); fix 4 is DANN, a method that trains the network so its internal features cannot tell the training images from unlabelled images of the target conditions, without ever using a target label; fix 5 is a temperature (one knob that softens or sharpens the model's confidence) that depends on a rung's blur and noise settings. Each comes with honest reporting labels, for example rungs inside the augmentation's range are marked as covered by it, so a fix is not credited with generalising to conditions it was trained on.

### D-079 | 2026-11-18 | P4 | Fix data hashed; the leakage check compares sealed sets with each training-side set
- `results/p4/fix_data_hashes_v1.json` (Mac, 4 workers, commit `99cca7c`, clean): content hashes of the augmented training and validation renders, the DANN target set and the seven validation-shift sets of `configs/p4_fix_data_v1.yaml` (counts and per-set digests in the file; every set has only distinct images). About a quarter of the augmented training images equal the plain training images, as the draw rule implies (both conditions kept with probability 1/4).
- **Change to `p4_ladder.py disjoint`:** it used to require every pair of hash sets to be disjoint, which would wrongly flag that intended overlap between two training-side sets. It now checks the sealed images against EACH training-side set (the question of rule 4); training/validation disjointness is checked where the data are built. Test extended (overlap among training-side sets passes; a sealed image in the second file fails).
- Leakage check v2 (`kaggle/jobs/p4_ladder_v1_disjoint_v2`, both hash files) runs on Kaggle CPU -> `results/p4/disjoint_v2.json`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The content hashes of all the fix data were recorded; about a quarter of the augmented training images equal the plain training images, as the draw rule implies. The leakage check was changed to compare the sealed images with each training-side set separately, because the old check would have wrongly flagged that intended overlap between two training-side sets. The question rule 4 asks is whether a test image appears in training, not whether two training sets overlap.

### D-080 | 2026-11-21 | P4 | Render-reproduction probe before any GPU session (Account A)
- **Risk found while preparing the final-training jobs:** the training-image hashes (`results/p4/final_data_hashes_v1.json`) were recorded on the Mac (Python 3.11, the Mac's numpy). The final-training job re-renders the images on Kaggle (Python 3.13, a different numpy) and refuses to train unless every per-split digest matches (D-076). The ladder leakage checks compared recorded hashes only; nothing had yet checked that Kaggle re-renders the same pixels. A mismatch would be found only after a GPU session had started.
- **Check:** `scripts/p4_render_probe.py` with `configs/p4_render_probe_v1.yaml` renders the first images of each class of the final train and validation splits (same registered seeds; no new draws) and compares them image by image with the recorded hashes. It passes on the Mac (test). Kaggle CPU job `kaggle/jobs/p4_render_probe_v1` runs it in the default Kaggle environment, with no version pins, i.e. the environment the training job would get.
- **If Kaggle does not reproduce:** pin the differing packages in the training launchers (as D-073 did for astropy) and repeat the probe until it matches; only then spend GPU time.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Before spending GPU time, a probe checked that Kaggle re-renders the same training pixels as the Mac, because the training job refuses to train unless the hashes match and a mismatch would otherwise have been found only after a GPU session had started. The probe reproduced every probed image in Kaggle's default environment, and the training launchers pin the package versions the probe used. It is like test-printing one page before printing the whole book.
- **Outcome (2026-11-21):** the Kaggle CPU probe reproduced every probed image (first 100 per class of the final train and validation splits) in Kaggle's default environment; `results/p4/render_probe_kaggle_cpu_v1.json` (environment recorded there). The final-training launchers pin `astropy` and `scipy` to the versions the probe used, so every session runs the tested environment (numpy and Python come with the Kaggle image).

### D-081 | 2026-11-21 | P4 | Final-model training split into four GPU sessions plus a CPU assembly job (prepared, not run)
- **Why:** 15 training runs (3 models x 5 seeds, `configs/p4_final_models_v1.yaml`) take about 22.75 T4 GPU-hours in total (`results/p4/gpu_estimate_v1.json`), more than one 12-hour Kaggle session.
- **How:** `lenser.baselines.run_job(only=...)` trains just the listed chunks and writes `results.json` only when every chunk of the config is done; a later session restores finished chunks (same stamp: same commit, config, worktree and data). Sessions: resnet18 seeds 0-4; resnet18_pt seeds 0-4; vit_tiny seeds 0-2; vit_tiny seeds 3-4 (each under the 11-hour budget of the config by the committed estimate), then a CPU job that attaches the four completed kernels, re-renders and checks the data, restores all chunks and writes the results file. Folders `kaggle/jobs/p4_final_v1*`, order in `kaggle/jobs/p4_final_v1/README.md`.
- **Guards:** every launcher refuses to run unless the `prereg-v1` tag is in the code bundle (so the bundle must be created with the tag); a test checks that the four sessions cover each chunk exactly once and that all launchers share one commit and one set of pins; an end-to-end test trains a tiny config in two sessions and assembles it in a third.
- **Nothing is trained before the tag and Srijeet's approval of the GPU estimate.**
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The training runs need more than one Kaggle session, so they are split into four GPU sessions, each training its listed chunks, plus a CPU job that restores all chunks, re-checks the data and writes the results file only when everything is done. Guards refuse to run without the pre-registration tag, and tests check that the sessions cover each chunk exactly once and share one commit and one set of pins. Nothing is trained before the tag and Srijeet's approval.

### D-082 | 2026-11-21 | P4 | Fixes for the 2026-11-21 code review (Q1-Q9), before the tag
- **Review:** `docs/audits/QA_2026-11-21_code.md` (independent code-QA sub-agent, commit `cad4e0d`, range `99da2b7..cad4e0d`). No high-severity defect; the confirmatory statistics (exact binomial tail, bootstrap tests under exact nulls, cluster-bootstrap AUC difference, Holm), the information-limit algebra and the final-model hash guard were independently checked and found correct. Three medium findings on the evaluation path, fixed now because they decide the confirmatory rows:
  - **Q1** `lenser.evaluate.load_sealed_rung` now requires the result of `lenser.seal.open_sealed_set` for the same folder (its SEAL.json must equal the opened seal) and re-hashes every file it reads against the seal. Tested: an un-opened folder, the wrong folder and a tampered file are refused.
  - **Q2** every array entering `run_family` (ensemble, temperature-scaled, per-seed probabilities and information values) is an `evaluate.Rows` carrying the lens id of every row, and is refused unless the ids equal the rung index. Tested with a permuted array and a plain array.
  - **Q3** `evaluate.information_vectors` turns the information-run results into per-row vectors: checks base seed and split against the ladder, fills the pre-stated subsets and leaves the rest NaN, refuses duplicate (rung, class) values, and uses R0's values for a class on another rung ONLY if that class's sealed image files are byte-identical to R0's (read from the SEAL.json hashes, not assumed; e.g. axion and no_sub on F5 are identical, cdm is not). Tested on a fixture.
- **Low findings fixed:** Q4 per-seed robustness uses point estimates only (`n_boot=0` gives the estimate without resampling); Q5 `run_family` refuses fewer resamples than the registered number unless `allow_fewer_resamples=True` (tests and dry runs only); Q6 `accuracy_drop_test` raises `UndefinedStatistic` when the class is absent; Q7 docstring corrected and `metrics._check` refuses negative or non-finite probabilities; Q8 docstring corrected (DANN target uses COSMOS buckets 0-7, never the sealed bucket 9); Q9 test that `prepare_sim` enforces the recorded hashes.
- **Accepted, not changed (low):** Q10 `scripts/p3b_crosscheck.py` compares overrides only (a P3b cross-check, not on the confirmatory path); one seal test skips its positive half when the ladder config has local edits (it runs on a clean tree, as in CI); Q5's check that the ensemble equals the mean of the members (the evaluation script builds both from the same member arrays).
- **No pre-registered setting changed.** The evaluation script that will call these functions after `models-frozen-v1` is still to be written (post-tag work); it must use `open_sealed_set`, `load_sealed_rung(..., opened)`, `rows_from_rung`, `information_vectors` and `run_family` without `allow_fewer_resamples`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** An independent code review found no high-severity defect and confirmed the confirmatory statistics; three medium findings on the evaluation path were fixed because they decide the confirmatory results. Loading a sealed rung now requires the seal-opening result and re-hashes every file, every array carries the lens ID of each row so rows cannot be silently mixed up, and information values are reused across rungs only when the sealed image files are byte-identical. No pre-registered setting changed.

### D-083 | 2026-11-21 | P4 | Pre-tag research pass: P-6 added to the confirmatory family; wording and secondary metrics (Account A)
- **Research:** `docs/research/P4_pretag_research_2026-11-21.md` (independent research sub-agent). No overlap with the novelty claim among papers of 2026-11-10 to 11-21 (Euclid DR1 lens papers, CosmoSim and others). Closest work is an unpublished public repository (`rishabhramteke/lensing_substructure_stress_test`, manuscript said to be submitted; no arXiv record, NOT citable): a one-factor-at-a-time stress test of substructure DETECTORS scored by completeness against an oracle S/N; it has no classifier calibration, abstention or marginalised/prior-aware yardstick. If it appears on arXiv it must be cited, and "one factor at a time" will not be new on its own. The yardstick matches how sensitivity studies define detection (Fisher/Asimov likelihood ratio; evidence thresholds), and C2's threshold of 3 is at the lenient end. ML4SCI/DeepLense is still at `0f17e80`.
- **Decision (taken under Srijeet's standing delegation to take the best decisions, 2026-11-21): add P-6** (3 tests, one per architecture): on F3-large, over true cdm and vortex images, the prior-aware S/N predicts the ensemble's correctness better than the ensemble's own confidence (AUC difference, lens-cluster bootstrap, one-sided). Family 16 → 19, Holm at 0.05 (smallest level 0.05/19; 1/(B+1) with B = 10,000 is below it, checked by `scripts/p4_family.py`). Why: the confirmatory family had no test linking confidence to the information limit, which is the paper's title question; a within-subgroup confidence test would condition on the true class (the flaw D-053 removed). It needs no new data (the a1 information config already computes `snr_prior` on every F3 image) and no GPU. It can only be added before the tag. Prediction recorded in `docs/research/P3_predictions_before_P4.md` (addendum).
- **Code:** test kind `information_vs_confidence` in `lenser.evaluate` (reuses `confirmatory.auc_difference_test`), family entry, planted-answer test (supported when correctness follows the S/N and confidence is uninformative; not supported when confidence ranks the errors), dry run and family checks updated to 19.
- **Wording added to the pre-registration:** how the yardstick maps onto the literature's detection statistics and that every S/N is a noise-free, known-substructure upper bound (§4); secondary metrics failure-detection AUROC and smooth ECE; top-label calibration as the justification of the gap; P-3's row set and the missing-value rule (re-audit L5); the full-strength line-of-sight result (L6); the HST preset description (L8); the secondary families S1-S5 (re-audit M1).
- **Not changed (recommended against by the research):** C2's threshold, P-3's measure, the ideal-observer ceiling's status, rungs or models.
- **Literature:** the papers cited in §4 enter through `configs/p1_lit_search_v6.yaml` (committed; the run is waiting for the arXiv API, which refused requests on 2026-11-21) before they may be cited in the paper.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A pre-tag research pass found no recent paper (from the window it searched) overlapping the novelty claim, and noted an unpublished public repository with a related stress test of substructure detectors that must be cited if it appears on arXiv. We then added P-6: on the rung with the widest spread of lens shapes (F3-large), does the prior-aware signal-to-noise predict when the ensemble is right better than the ensemble's own confidence does? This links confidence to the information limit, which is the paper's title question, needed no new data or GPU, and could only be added before the tag.

### D-084 | 2026-11-21 | P4 | Fixes for the pre-tag re-audit (M1-M3, L3-L8)
- **Re-audit:** `docs/audits/P4_prep_reaudit.md` (independent reviewer, commit `cad4e0d`): verdict "yes after fixes"; no high-severity defect; nothing confirmatory computed; seals, leakage checks, process and family verified.
- **M1** secondary families defined in the pre-registration (§5, S1-S5).
- **M2** `scripts/p3_information.py` refuses any config paired with a sealed ladder split (`pairs_with` starting `p4_ladder_`) unless the `prereg-v1` tag exists; tested, and every `p4_info_sealed_v1_*` config is checked to be guarded.
- **M3** a second copy of every Kaggle-held sealed set is downloaded to the Mac and verified file by file against the committed seals (`scripts/p4_sealed_copies.py`, result file recorded when complete; see HANDOFF).
- **L3** `configs/p6_fixes_v1.yaml` holds every setting of fixes 1-5, with a test tying it to D-078, the fix-data config, the final-model recipe and the ladder. Settings D-078 left open, decided now: an epoch of DANN is one shuffled pass over the 90,000 source images; target batches of 128 come from a loader reshuffled whenever it is exhausted; source and target batches go through the feature extractor together; the domain head's parameters join the model's AdamW groups (same learning rate, schedule and decay rule); loss = CE(source) + BCE(domain), with lambda scaling only the reversed gradient; the condition-aware temperature is fitted with L-BFGS-B from (0, 0, 0). The P6 jobs must also run three leakage checks listed in the config (re-audit L1, L2).
- **L4 (correction note for D-074 and D-071):** the cost figures in those entries were typed from projections, not printed by a committed script, and D-074's "about two thirds" is inconsistent with its own total: with the line-of-sight cost doubled for M = 128 the line-of-sight share is about 0.8 (re-audit row 18). They are planning estimates only; any cost used for a decision is to be printed by a script.
- **L7 (correction note for D-078):** on F3-F6 the condition-aware temperature is exp(a) from the pooled fit (ψ and σ take their R0 values), not "a refitted scalar temperature". The confirmatory.py contents line was corrected in D-082.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The pre-tag re-audit led to more fixes: the secondary families were defined, the information script refuses sealed-ladder configs before the tag, a second copy of each Kaggle-held sealed set is verified on the Mac, and all fix settings went into one config tied to the earlier decisions by a test. Two correction notes were recorded: the cost figures in D-071 and D-074 were typed projections (one of them internally inconsistent), and D-078's description of the temperature on some rungs was imprecise. Any cost used for a decision must now be printed by a script.

### D-085 | 2026-11-21 | P4 | Fixes for the focused re-check of D-080 to D-084
- **Re-check:** `docs/audits/P4_pretag_recheck_2026-11-21.md` (independent reviewer, commit `cfd98e1`): no high-severity defect; P-6, the 19-test family, split training, the render probe, the fix settings and the sealed copies confirmed. Fixed:
  - **Row 5:** an assembly session (`--only ""`) that cannot write `results.json` now exits with status 3 (tested), so Kaggle cannot show a failed assembly as complete.
  - **Row 15:** §4 no longer calls every S/N an upper bound: oracle and refit are upper bounds for the stated knowledge; the flat-prior linear and prior-aware values are linear-Gaussian approximations.
  - **Row 18:** the information-run tag guard is keyed on the sealed random streams (any config whose base seed and split id are a sealed ladder test split, read from the registry), not only on the `pairs_with` text; editing the text no longer bypasses it (tested).
  - **M-A:** S3's "P-6 excluding non-linear images" now has its cut fixed before the tag: `prior_nonlinearity_max` > 1, the scale of the measure's own definition (the non-linear residual as large as the linear term). S5's baseline for fix 2 (the ensemble) is the mean of its members' single-model values; the other fixes are compared with the uncorrected ensemble.
  - **Low:** launchers also require the pinned commit to descend from `prereg-v1`; every training chunk records where it was trained (device, GPU, torch, platform), because a split run's results file is written by the CPU assembly session; `information_vectors` refuses wrong lengths and variant names that are not rungs; P-6 also reports both AUCs per true class (descriptive).
- **M-C (second copy of the four real-galaxy rungs):** they are on the Mac and in the private Kaggle dataset `lenser-ladder-cosmos-z`; that copy is being downloaded and verified with `scripts/p4_sealed_copies.py` (result file `results/p4/sealed_copies_v2.json`).
- **Not changed, recorded:** D-080's "every session runs the tested environment" is too strong: the probe ran on Kaggle's CPU image; the training job's per-split digest check is the actual guarantee. `rows_from_rung` attaches lens ids by position (the evaluation must predict in the loader's order, never shuffled). The one failure of `tests/test_parallel.py::test_parallel_pyhalo_workers_start_with_an_empty_cache` happened while two test suites ran at once on the Mac; it passed 15 of 15 times alone. `results/p4/family_v1.json` (16 tests) is superseded by `family_v2.json` (19 tests, D-083).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A focused re-check confirmed the recent work, and its findings were fixed: a failed assembly session now exits with an error, the pre-registration no longer calls every signal-to-noise an upper bound, and the tag guard now depends on the seeds of the sealed sets rather than on editable text. The cut-offs for two secondary analyses were fixed before the tag. Some earlier statements were softened on the record, for example the render probe ran on Kaggle's CPU image, so the training job's own hash check is the real guarantee.

### D-086 | 2026-11-21 | P4/P5 | Freezing the models and computing predictions (prepared before the tag; run after)
- `scripts/p4_freeze_models.py` writes `models/FROZEN_MANIFEST.json` from the final-model training results: it refuses a dirty or incomplete results file or a different config, and checks every weights file against the hash the training run recorded (tested).
- `scripts/p5_predict.py` computes the logits of every frozen model on every sealed rung. It opens each rung only through `open_sealed_set` and `load_sealed_rung` (files re-hashed against the seal), loads each model only through `frozen_model_path` (re-hashed against the manifest at the freeze tag), predicts in the canonical order and saves the lens id of every row with the logits (tested).
- **Where it runs (decision):** on the Mac's GPU (Apple MPS). Every sealed set has a verified copy on the Mac (`results/p4/sealed_copies_v1.json`); inference is light compared with training; the models (about 45 MB each for ResNet-18) are pulled from the training kernels once. Kaggle GPU stays reserved for training.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Two scripts were prepared before the tag, to run after it: one writes the frozen-model manifest from the training results after checking every weights file's hash, and the other computes each frozen model's outputs on every sealed rung, opening rungs and models only through the seal and freeze checks and saving each row's lens ID. Inference runs on the Mac's GPU, since a verified copy of every sealed set is there and inference is light compared with training. Kaggle GPU stays reserved for training.

### D-087 | 2026-11-21 | P4/P5 | Where the sealed-ladder information runs execute
- **Kaggle CPU (four jobs):** configs `p4_info_sealed_v1_a1` (R0 and the three lens-model rungs), `a2` (the three pyHalo rungs), `b` (PSF, noise and instrument rungs) and `d` (the two line-of-sight rungs). Each has its own folder `kaggle/jobs/p4_info_sealed_v1_<x>/` (bundle mode, extras `[sim,halo]`, one pinned commit and one set of pinned package versions shared by all four, same `prereg-v1` checks as the training launchers) and a shared job body `kaggle/jobs/p4_info_sealed/job.py`. Resume: finished blocks are checkpoints; a previous session's output, attached as a zipped dataset, is copied in first and reused only if its stamp (config, code fingerprint, package versions) matches. Tested in `tests/test_info_sealed_jobs.py`.
- **Mac (two runs):** `c` and `e` use the real-galaxy (COSMOS) source images, which live in the Mac's data cache and are not in the Kaggle source dataset. They run locally with at most 4 workers under `caffeinate -i`.
- **Why split:** the information runs are CPU-only (finite-difference derivatives of the simulator, no network training), and Kaggle CPU sessions run in parallel with the Mac. Kaggle's CPU image reproduced the training images exactly (D-080), so values from both places describe the same images; every results file records where and with which versions it was computed.
- **Order:** none of these may start before the `prereg-v1` tag (the script refuses, D-084/D-085; the launchers refuse too).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Four of the sealed-ladder information runs execute on Kaggle CPU, and the two that need the real COSMOS galaxy images run on the Mac, so the work proceeds in parallel. Both places describe the same images, because Kaggle's CPU image reproduced the training images exactly, and every results file records where and with which versions it was computed. None may start before the pre-registration tag; both the script and the launchers refuse.

### D-088 | 2026-11-21 | P4 | Fixes for the check of D-085
- **Check:** `docs/audits/P4_D085_check_2026-11-21.md` (independent reviewer, commit `95bc47c`): the three FAILs of the re-check (rows 5, 15, 18) are fixed correctly; no high or medium defect; nothing blocks the tag. Seven low items, all fixed before the tag:
  - **L-1:** S5's baseline for fix 4 is named exactly: the ResNet-18-pretrained ensemble of seeds 0-2 (fix 4 has 3 seeds); fixes 1, 3 and 5 use the 5-seed ensemble of the same architecture and seeds.
  - **L-2:** §4 labels a prior-aware or flat-prior value approximate where `prior_nonlinearity_max` > 1, the same cut as S3 (was "large").
  - **L-3:** S3 says an image whose `prior_nonlinearity_max` is undefined counts as non-linear and is excluded (reported in the excluded share).
  - **L-4:** each training chunk's `trained_on` also records the timm version (the ViT models come from timm).
  - **L-5:** descriptive AUCs of P-6 (pooled and per class) that are undefined (a class with no errors) are written as `null`, so the results file can be written; tested with `write_results`.
  - **L-6, L-7:** the tag guard moved into the package (`lenser.registry.require_prereg_tag_for_sealed`); `scripts/p3_oracle_snr.py` now uses it too; the pairing prefix is matched in any case; a config without `pairs_with` or with a non-numeric seed gets the guard's own message. Tested, plus a test that every final-training launcher checks that its pinned commit descends from `prereg-v1`.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A check of D-085 confirmed its fixes and found only low items, all fixed before the tag: exact naming of the comparison baselines for the fixes, one consistent non-linearity cut-off, recording the timm version for each training chunk, writing undefined descriptive values as null, and moving the tag guard into the package so every script uses the same one. Small precision fixes like these remove room for interpretation after the results arrive.

### D-089 | 2026-11-21 | P4 | Locking the plan: tag `prereg-v1`
- **What:** the draft banner of `docs/preregistration.md` is removed and the tag `prereg-v1` is created on the first commit after that on which the full suite and the fresh-clone test both pass (D-090), then pushed. The tag is never moved (rule 3).
- **Srijeet's explicit yes (§10 step 4):** given in chat on 2026-11-21 as a standing delegation: "take all the decisions by yourself. Take the best decisions ... don't wait for my decisions ... continue with the work professionally." Creating the tag is the step that delegation was about (the tag was the open decision at the time).
- **Why now (the evidence that the plan is complete):** every sealed set's `SEAL.json` is committed (21 of 21); two copies of every sealed set are verified file by file against the seals (`results/p4/sealed_copies_v1.json`, `results/p4/sealed_copies_v2.json`); the training hashes are recorded and the sealed sets are disjoint from them; three independent reviews (`docs/audits/P4_prep_reaudit.md`, `docs/audits/P4_pretag_recheck_2026-11-21.md`, `docs/audits/P4_D085_check_2026-11-21.md`) found no open high or medium defect, and every low item is fixed (D-084, D-085, D-088); the literature is verified online (120 entries); the full test suite and the fresh-clone test pass on the tagged commit. No frozen model exists and no model has seen any sealed set.
- **What the tag fixes:** the 19-test confirmatory family (`configs/prereg_family_v1.yaml`, Holm at 0.05, B = 10,000), the rungs, sample sizes, metrics, secondary families S1-S5, the fix settings (`configs/p6_fixes_v1.yaml`), the final-model recipe and the order of events (§10). Anything not in them is post hoc (§11).
- **Next, in order:** final training on Kaggle GPU (five sessions, D-079), information runs on the sealed lenses (D-087), freeze tag `models-frozen-v1` on a later commit, then evaluation (P5).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The plan was locked by creating and pushing the git tag `prereg-v1`, after removing the draft banner, on a commit where the full suite and the fresh-clone test pass. Srijeet's yes came as a standing delegation in chat. The tag fixes the confirmatory tests, rungs, sample sizes, metrics, fix settings, training recipe and order of events, so anything outside it is post hoc, like sealing your predictions in an envelope before the match starts.

### D-090 | 2026-11-21 | P4 | Tests skip cleanly without the simulator packages (fresh clone and CI)
- **Found:** `make clean-clone-test` (P0 gate) failed before the tag: 19 failures and 7 errors, all `ModuleNotFoundError` for lenstronomy, astropy, scipy or matplotlib, because `make setup` and GitHub CI install only the base extras (`.[dev]`) and 26 tests that need the simulator did not skip. GitHub CI had been failing for this reason since 2026-11-15; no handoff recorded it. On the Mac (all extras) every test passed. No result or sealed set is affected: the defect is in which tests run where, not in any computation.
- **Fix:** `tests/conftest.py` defines one marker, `sim_extra` (skip unless lenstronomy, astropy, scipy and matplotlib are importable), applied to those 26 tests. A base install now skips them instead of failing; the Mac, Kaggle and any install with the `sim` extra still run them.
- **Not done here (recorded):** CI does not yet install the `sim` extra, so physics tests run only on the Mac and Kaggle. Adding a CI job with `.[dev,sim]` is a follow-up; it may expose Linux-vs-Mac numeric differences in tests that compare exact pixel hashes, which should be studied, not hidden.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The fresh-clone gate test was failing because a plain install lacks the simulator packages and the tests that need them did not skip; the automatic checks on GitHub had been failing for the same reason without anyone recording it. A single test marker now skips those tests when the packages are missing, while installs with the simulator still run them. No result or sealed set was affected, because the defect was in which tests run where, not in any computation.

### D-091 | 2026-11-21 | P5 | The confirmatory evaluation script (prepared after `prereg-v1`, before any model is frozen)
- `scripts/p5_evaluate.py` computes the 19 pre-registered tests from files, after both tags. It opens every rung through `open_sealed_set` and `load_sealed_rung` (labels and lens ids of the rows come from the sealed files); checks the SHA-256 of every logits file (from `scripts/p5_predict.py`) and of every validation-logits file (from the final training run), and that each prediction file's labels and lens ids equal the sealed rung's row by row; refuses dirty results files (rule 7); assembles information values with `information_vectors`; calls `run_family` with the registered 10,000 resamples and the per-seed probabilities for the robustness rule; records every input file's hash, the temperatures and where each information value came from.
- **Choices it fixes (all implied by the pre-registration, written down here):** architecture names of the final config map to model units as resnet18 -> resnet18_scratch, resnet18_pt -> resnet18_pt, vit_tiny -> vit_tiny. The ensemble is the mean of the members' softmax probabilities; its temperature is fitted on the ensemble's own R0 validation log-probabilities (scaling after pooling, P-5); each member gets its own temperature from its own validation logits; nothing from a sealed rung is used for any temperature (tested: changing test logits never changes a temperature). A predicted class is the first maximum when two classes tie exactly (NumPy's argmax rule).
- **Tests:** `tests/test_p5_evaluate.py` (hashes, row order, validation labels, temperatures, unit mapping, dirty inputs) and the dry run (`tests/test_dry_run.py`): the script, run from files inside the tiny tagged repository, reproduces every estimate of the in-memory reference and its temperatures. The dry run also showed that an ensemble of two fully saturated toy models can produce an exact 50/50 tie; the test therefore stores raw scores (as networks' logits are), not log-probabilities clipped at 1e-12, which broke such a tie differently.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The confirmatory evaluation script was written after the tag and before any model was frozen: it computes the pre-registered tests only from files, opening every rung through the seal check, checking every input's hash and that rows line up lens by lens, and refusing dirty inputs. It also writes down choices the plan implies, such as the ensemble being the mean of its members' probabilities and temperatures being fitted on validation data only, never on a sealed rung. The dry run showed that the script reproduces the in-memory reference, and it revealed an exact-tie case that is now handled consistently.

### D-092 | 2026-11-21 | P5 | Code for two secondary metrics the plan names (smooth ECE, failure-detection AUROC)
- **Why now:** §4 of the frozen plan (D-083) names both metrics; neither had code at the tag. They are written after the tag but before any model is frozen or any prediction exists, and follow the published definitions with no free choice, so nothing was tuned to data.
- `lenser.uncertainty.failure_auroc`: AUROC of the maximum predicted probability for "correct" versus "wrong" (Mann-Whitney, ties one half; undefined with no errors or no successes).
- `lenser.uncertainty.smooth_ece` (Błasiok and Nakkiran 2023, `basiok2023`): top-label residuals smoothed by a Gaussian kernel reflected at 0 and 1; bandwidth = the fixed point sigma* = smECE(sigma*), found by bisection; a fixed point below 0.001 is reported at 0.001, as in the authors' reference code. Integrals are computed on a grid with step at most sigma/20.
- **Check against the authors' reference package (`relplot` 1.0.3, installed in a scratch environment only, never a project dependency):** equal on small samples and on samples whose confidences are spread out; where many confidences sit very close to 1, the package's default grid gives a somewhat larger value than the definition, and its value moves towards ours when its internal grid is refined. Ours agrees with adaptive quadrature of the definition (tested). We report our value; the comparison is described here, not tabulated (no numbers without a committed script, rule 1).
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** Code was added for two secondary metrics the frozen plan names: failure-detection AUROC (how well the model's confidence separates its right answers from its wrong ones) and smooth ECE (a calibration error that avoids the arbitrary bins of the usual version). Both follow published definitions with no free choice and were written before any prediction existed, so nothing was tuned to data. Our smooth ECE was compared with the authors' reference package and agrees with a direct computation of the definition; the comparison is described, not tabulated.

### D-093 | 2026-11-21 | P4/P5 | Mac information runs execute from a frozen clone
- **What happened:** run c started in the main folder at `b159d61`; code was committed in that folder while it ran (D-091), so `scripts/p3_information.py` correctly marked its result dirty (its code fingerprint at the end differed from the start). That file was not kept.
- **Fix:** long Mac runs now execute from a separate clone, `~/Desktop/Lenser_runs`, checked out at the commit the run started on (`b159d61`, which descends from `prereg-v1`), with `PYTHONPATH` pointing at the clone's `src/` (checked: `lenser` is imported from the clone) and the COSMOS folder linked in. Its code fingerprint equals the one stamped in run c's finished blocks, so the re-run reused all 24 blocks and wrote a clean result (`results/p4/info_sealed_v1_c.json`: commit `b159d61`, not dirty, 1,000 cdm and 1,000 vortex images on each of F4_cosmos_twin, F4_cosmos and R4a). Run e runs from the same clone. Coding continues in the main folder without touching these runs.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A long Mac run was correctly marked dirty because code was committed in the same folder while it ran, so that result file was not kept. Long Mac runs now execute from a separate clone fixed at the starting commit, while coding continues in the main folder. The re-run reused its finished blocks and wrote a clean result, like cooking in a separate kitchen so that nobody changes the recipe halfway through the meal.

### D-094 | 2026-11-21 | P5 | Fixes for the code QA of D-087 to D-091
- **QA:** `docs/audits/QA_2026-11-21_D087_D091.md` (independent reviewer): binding plan unchanged since the tag, tag guard holds against every route tried, Kaggle info jobs and the `sim_extra` markers correct, P0 gate passes; the temperature logic of `scripts/p5_evaluate.py` matches the plan. Defects fixed:
  - **H-1:** `information_vectors` takes `ladder_rungs` (names an information run may contain) apart from `rungs` (vectors built); the evaluation passes all ladder rungs, so the real files (which also cover rungs no test uses) are accepted. Tested with the six real configs against the real family; the same test shows that the registered configs cover every (rung, class) a test needs.
  - **H-2:** `fit_temperature` refuses non-finite logits (a NaN used to push it silently to T = 100); validation and prediction logits are checked to be finite (n, 3) arrays.
  - **M-1:** the evaluation refuses a missing (rung, class) that a test needs, requires exactly one results file per `configs/p4_info_sealed_v1_*.yaml`, each with the config as committed at `prereg-v1` and written by `scripts/p3_information.py`, and reports per rung/class/measure how many images were computed (the §4 design subset) apart from how many are non-finite.
  - **M-2:** training chunks must carry exactly the frozen weights hashes (manifest at `models-frozen-v1`) and the training config as committed at `prereg-v1`; `scripts/p5_predict.py` now records, per logits file, the frozen weights hash and the hash of the image array it predicted on; the evaluation checks both and that the predictions were computed at a commit descending from `models-frozen-v1`.
  - **L-1** image-array hash (above); **L-2** duplicate chunks or prediction keys refused; **L-3** `run_family` writes each seed's point estimate (and P-1's accuracy part); **L-5** every post-tag launcher checks that `prereg-v1` points at `a173c27`; **L-7** existing output refused, provenance and code fingerprint taken at the start; **L-9** dry-run p-value tolerance 1.5/(B+1).
  - **Not changed, recorded:** L-4: a stale block restored by `job.py` stops the run with `StaleCheckpointError` (no silent reuse; the fix is to drop that block), so D-087's "reused only if its stamp matches" means "or the run stops". L-6: config-integrity tests and the dry run need the simulator packages, so they run on the Mac and not in CI (the CI job with the `sim` extra stays the D-090 follow-up). L-8: if the allowed 3-seed cut of §2 is ever used, the seed lists must be read per model; today the script refuses.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A code QA of the recent work found the plan unchanged since the tag and the tag guard sound, and found defects that were fixed: the evaluation now accepts information files that also cover rungs no test uses, refuses NaN logits that would have silently broken the temperature fit, requires exactly one results file per committed information config, and checks that training chunks and predictions carry the frozen weights' hashes. Some items were recorded rather than changed, for example a stale restored block stops the run instead of being silently reused.

### D-095 | 2026-11-21 | P5 | Secondary families S1-S4 in code; amendment A1
- `src/lenser/secondary.py`, `scripts/p5_secondary.py`, `configs/p5_secondary_v1.yaml`, `tests/test_secondary.py`. Inputs come through `p5_evaluate.prepare` (same checks as the confirmatory run) on all 21 rungs.
- S1: two-sided paired bootstrap of the change from R0, stratified by class; two-sided p = twice the smaller tail (agrees with the percentile interval, §6); undefined resamples count against both directions. S2: top-label ECE with 15 equal-mass bins against its noise floor (2,000 label redraws, seed from the model and rung names; this also settles re-audit L9's binning point for S2). S3: P-3 with `snr_prior`; P-6 with images of `prior_nonlinearity_max` > 1 or undefined removed (count and share reported); P-1 at F3-small and F3-medium; 2,000 resamples, one family of 12. S4: C2's exact binomial test at S/N √10 and 10.
- **Amendment A1 (`docs/preregistration_amendments.md`, tag `prereg-v1-a1`):** with 2,000 resamples S1 could never pass Holm's first step for 60 two-sided tests; S1 uses 10,000. Made before any model or prediction existed.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The secondary analysis families S1 to S4 were coded, using the same checked inputs as the confirmatory run. Amendment A1 (with its own tag) raised the number of bootstrap resamples for S1, because with the original number S1 could never pass the strictest Holm step for that many tests; it was made before any model or prediction existed. A change made before seeing any data is a repair to the plan, not a way to chase results.

### D-096 | 2026-11-21 | P4 | CI also runs the physics tests
- `.github/workflows/tests.yml` has a second job, `test-physics` (Python 3.11, extras `dev,sim,halo`), next to the base jobs on 3.11 and 3.13. Its first run passed with no test changed, including the dry run of the whole confirmatory path and the tests that compare exact pixel hashes; tests that need local data (sealed images, COSMOS) or torch skip. So the simulator reproduces the same images on Linux as on the Mac, which the Kaggle render probe (D-080) had shown for Kaggle's image. Closes the follow-up of D-090 and QA L-6.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** The GitHub checks now include a job that installs the simulator packages and runs the physics tests, including the dry run and the tests that compare exact pixel hashes, and it passed with no test changed. So the simulator reproduces the same images on Linux as on the Mac, which closes the follow-up left open in D-090.

### D-097 | 2026-11-21 | P5 | Fixes for the code QA of D-092 to D-096; amendment A2
- **QA:** `docs/audits/QA_2026-11-21_D092_D096.md` (independent reviewer): no high defect; S1, S2, S4, S3's exclusion rule, smooth ECE (against the paper's definition and edge cases), the earlier guards and A1's arithmetic pass. Fixed:
  - **M-1:** amendment A2 (`docs/preregistration_amendments.md`, tag `prereg-v1-a2`): S3 and S4 stay one-sided, as the confirmatory hypotheses they repeat.
  - **M-2:** S1's accuracy family uses the exact two-sided McNemar test, as §6 prescribes for accuracy.
  - **M-3:** the per-seed output of P-1 now carries the accuracy change of each seed (the key read before did not exist); checked in the dry run.
  - **M-4:** with registered inputs, the family, ladder and final-model configs must equal their versions at `prereg-v1`, and `configs/p5_secondary_v1.yaml` its version at `prereg-v1-a1` (which fixes the resample counts).
  - **M-5:** `confirmatory.auc` assigns tied ranks without a Python loop; a test shows it gives exactly the former values. This speeds up S1's failure-detection AUROC and the bootstraps of P-3 and P-6.
  - **M-6:** `scripts/p5_secondary.py::run` is tested on synthetic inputs for all 21 rungs (family sizes 60/63/12/2) and refuses rows that differ between rungs.
  - **Low:** L-3 empty inputs in S3's P-6 and in S4 give an undefined row with p = 1; L-4 `n_boot` < 1 refused; L-5 S4 reports missing information values; L-6 row check in `run`; L-7 smooth ECE works in blocks of about 32 MB; L-8 every information run must be computed at a commit descending from `prereg-v1`; L-9 the prediction file must be written by `scripts/p5_predict.py`. L-1 and L-2 are corrections to A1's text, made in A2. L-10: the 0.001 floor was read in the reference package's source (`relplot.metrics.smECE`, `eps=0.001`) during D-092, in a scratch environment that the reviewer did not have.
- **In plain words (drafted 2026-11-21 at Srijeet's request, not his own words):** A code QA of the latest work found no high defect, and its findings were fixed: amendment A2 (with its own tag) keeps S3 and S4 one-sided like the confirmatory tests they repeat, S1's accuracy tests use the exact McNemar test as the plan prescribes, a per-seed value that had been read from a non-existent key is now written, configs are checked against their tagged versions, and the AUC ranking was sped up with identical results. The remaining low items were fixed or explained. Each fix narrows the gap between what the plan says and what the code does.

### D-098 | 2026-11-21 | P4/U11 | Explanations drafted for Srijeet; corrections; real Euclid lenses downloaded
- **Explanations:** at Srijeet's request (chat, 2026-11-21: the explanations need not come from him), every former `_to fill_` field (96 entries; D-070 never had one) now holds a plain-language explanation marked "drafted 2026-11-21 at Srijeet's request, not his own words". Each was checked to add no fact or number beyond its own entry. Srijeet should read them: he will be asked to defend these choices.
- **Correction notes (entries are not rewritten):** D-089's "five sessions, D-079" should read "four GPU sessions plus one CPU assembly job, D-081". D-019's question of whether that instruction counted as P1 approval (left open in D-026 and D-028) is settled by the later phase approvals recorded in D-028 onward; no work depends on it. Superseded statements the review listed (D-001 by D-031, D-044 by D-046, D-057/D-062 by D-063, D-066 by D-086, D-067's key note by its same-day correction, D-071/D-074 and D-078 by D-084, D-080 by D-085) stand as corrected there.
- **U11 real data (Srijeet's OK, chat 2026-11-21: "Yes, download both"):** `scripts/u11_fetch_zenodo.py` with `configs/u11_fetch_euclid_q1_v1.yaml` downloads the Euclid Q1 Strong Lensing Discovery Engine record (Zenodo 15025832, v0.0.3, licence CC-BY-4.0 on the record; ESA's non-commercial terms recorded in D-068 also apply): the lens catalogue, `lens.zip` (VIS cutouts) and five small lens-model tables, each verified against the record's MD5 and recorded with SHA-256 in `results/u11/fetch_euclid_q1_v1.json`. Nothing is unpacked by that script. The Hubble cutouts (SLACS, BELLS, BELLS GALLERY, MAST) follow with their own script. No frozen model exists, and none will see a real image before the U11 protocol is written down (amendment A3).

### D-099 | 2026-11-21 | U11 | Real lens images: HST download, and the full protocol fixed in advance (amendment A3)
- **Research:** `docs/research/P5_real_data_options_2026-11-21.md` (agent-assisted, 2026-11-21): no real observation can carry a ground-truth substructure label; the honest use of real images is label-free (symmetry consistency as a lower bound on errors, out-of-distribution scores, abstention, disagreement, controls with a known answer). It also found that the official GSoC Common Test I archive linked by ML4SCI matches our Kaggle copy by file names and sizes, with an identical SHA-256 for a random sample; this upgrades the provenance of `lumijek/deeplense` once a committed script repeats it (open item).
- **HST download (Srijeet's OK, chat 2026-11-21):** `scripts/u11_fetch_hst.py` + `configs/u11_fetch_hst_slacs_v1.yaml`: SLACS targets from VizieR J/ApJ/682/964 (Bolton et al. 2008; Harvard mirror, which needs retries) with lens status A (lenses) or X (imaged, not lenses: controls), Einstein radii from table5, 188 x 188-pixel MAST HAPcut cutouts at 0.04 arcsec (the R0 field), zips stored unchanged and hashed by member. Public data (MAST); acknowledgement required.
- **Amendment A3 (`docs/preregistration_amendments.md`, `configs/u11_protocol_v1.yaml`, tag `prereg-v1-a3`):** samples, automatic exclusions, preprocessing (lens light subtracted as primary: published model for Euclid, a scripted Sersic fit for HST; unsubtracted and percentile-clipped variants), analyses and allowed claims, all fixed before any frozen model sees a real image. BELLS is left out until a scripted coordinate source exists.
- **In plain words:** we cannot grade the models on real lenses, because nobody knows the right answers; but we can catch them contradicting themselves (a rotated lens is the same lens), see whether they say "this looks unfamiliar", and test them on pictures where the right answer is known to be "not a lens at all". Writing all of this down before looking keeps us from choosing the analysis that flatters the models.

### D-100 | 2026-11-21 | U11 | Code for the real-image protocol (A3), tested before any frozen model exists
- `src/lenser/u11.py` + `tests/test_u11.py`. Image side: HST cutouts read from the MAST zips in memory; A3's automatic exclusions; the HST lens-light model (one elliptical Sersic plus a constant, PSF FWHM 0.1 arcsec, arc annulus masked), tested on a synthetic galaxy with an arc (the light is recovered away from the annulus, the arc survives the subtraction); crop to the R0 field, resampling to the 150 x 150 grid exactly as the F7 rungs, min-max or percentile-clipped scaling. Analysis side: the eight rotation/flip views, the symmetry lower bound on errors and the confident-inconsistency share (checked against a hand-computed case, and against the true error when labels exist), energy score, a Mahalanobis scorer fitted on R0 validation features, ensemble mutual information, Cohen's kappa, AUROC.
- A smoke run of the lens-light fit on one real SLACS cutout (no model involved) converged in seconds and left a positive residual in the arc annulus; that check is not a result and is not kept.
- **Still to write (before the U11 inference):** the Euclid reader (after `lens.zip` is inventoried), the script that prepares every A3 sample into a hashed manifest, and the script that runs the frozen models on them (penultimate features included).
- **In plain words:** this is the kitchen where real telescope pictures are cut, cleaned of the bright foreground galaxy and resized to exactly the shape the models were trained on, plus the measuring tools for the label-free checks; every tool is tested on pictures where the right answer is known.

### D-101 | 2026-11-21 | U11 | Preparing the real samples (before any frozen model is used)
- `scripts/u11_prepare.py` builds every A3 sample from the recorded downloads (each archive re-hashed against its record first) into `data/u11/prepared/<sample>.npz` (gitignored) with three variants per image (primary: lens light subtracted, min-max; raw: lens light kept; clip: subtracted, percentile-clipped), plus ids, exclusion reasons and the HST lens-light fit summaries; the results file lists each file's SHA-256, which the inference step will require. `lenser.u11.euclid_from_zip` reads a lens in memory and places the published 150 x 150 VIS lens-light model on the 300 x 300 grid (tested).
- **Implementation choices A3 left open, fixed now, before any model is used:** Euclid Einstein radius = posterior median (`einstein_radius_effective_median_pdf`); grade-A discovery-engine lenses not in `lens.zip` (not modelled) are outside E1 by A3's definition and are not counted as exclusions; E0 patches have no lens light to subtract, so their three variants differ only in clipping; the HST controls (H0) get the same Sersic subtraction with the H1 median Einstein radius as the mask.
- **In plain words:** every real picture is cut, cleaned and resized once, by a script, and its fingerprint is written down; the models will later be shown exactly those files and nothing else.

### D-102 | 2026-11-21 | U11 | Inference script for the real samples (written before the models exist)
- `scripts/u11_infer.py`: after both tags, for every frozen model (located through `frozen_model_path`), the logits of all eight rotation/flip views and the penultimate features (input of the last linear layer, tested to reproduce the logits) on every prepared real sample and variant (each file re-hashed against the preparation record), on A3's comparison rungs (opened through the seal), and on the R0 validation images (re-rendered from their seeds and refused unless they reproduce the digest recorded before the tag), which the analysis uses for the frozen threshold and the Mahalanobis fit. It writes arrays only; the summaries of A3 come from a separate analysis script.
- **In plain words:** the models are shown each prepared real picture in all eight orientations, and we keep both their answers and an internal summary of what they "saw", so the later analysis can ask whether they contradict themselves and whether real pictures look unfamiliar to them.

### D-103 | 2026-11-21 | U11 | Analysis script for A3; the A3 file's syntax corrected (amendment A4)
- `scripts/u11_analyse.py` and `lenser.u11.unit_summary`: from the saved model outputs (each file re-hashed), per model unit and sample: the symmetry lower bound and confident-inconsistency share with lens-level bootstrap intervals (2,000 resamples), abstention at the unit's frozen R0-validation threshold (coverage 0.8, `confirmatory.coverage_threshold` on the ensemble's R0 validation probabilities), confident substructure calls (wrong by construction on the controls), mutual information, class shares; the same on the comparison rungs with the true error; OOD scores (max softmax, energy, Mahalanobis fitted per member on R0 validation features, averaged over members) with AUROC for every pair A3 lists; Cohen's kappa between the three units; context outputs for SDSS J0946+1006. Tested on a constructed ensemble (hand-computed values) and end to end on synthetic outputs.
- **The defect the end-to-end test found:** the A3 protocol file was tagged with YAML syntax errors (unquoted colons and brackets in free text). Corrected by quoting only, recorded as amendment A4 (tag `prereg-v1-a4`); a new test parses every config.
- **In plain words:** a test showed that the written-down real-data plan was unreadable by a computer because of punctuation; we fixed the punctuation in the open, proved the words did not change, and added a check so it cannot happen again.

### D-104 | 2026-11-21 | U11 | Which HST cutout to use when a target lies on a sky-cell edge
- 28 of the 112 SLACS zips hold several ACS F814W cutouts (one per overlapping Hubble Advanced Products sky cell, all complete) and, when there are several, one `hst_combined_skycells` cutout. Rule, fixed before any model was used: the combined cutout if present, otherwise the only cutout, otherwise the first in name order (`lenser.u11.hst_from_zip`, tested). The first preparation run stopped on this case (it refused ambiguity instead of guessing) and wrote nothing.
- Also fixed before any model was used: a blank Einstein radius in `modeling_lens_mass.csv` is unknown; that lens stays in E1 and is outside the radius-matched subset E1m.
- **In plain words:** some lenses sit where Hubble's mosaic tiles overlap, so the archive returns several copies of the same patch of sky; we always take the merged copy, by a rule written down before any result exists.

### D-105 | 2026-11-22 | P4 | Information runs a2 and d moved from Kaggle CPU to the Mac
- **What happened:** the Kaggle CPU sessions for `p4_info_sealed_v1_a2` (pyHalo rungs) and `_d` (line-of-sight rungs) reached Kaggle's 12-hour limit (status cancelled at about 05:21 IST, 22 Nov) with 14 of 30 and 7 of 20 blocks done (downloaded to `results/kaggle/p4_info_sealed_v1_{a2,d}/v1_timeout/`, gitignored). On Kaggle each would need about two more sessions.
- **Decision:** both run again in full on the Mac from the frozen clone (`~/Desktop/Lenser_runs` at `b159d61`, D-093), a2 first (it feeds the confirmatory test C2), then d (secondary only), 4 workers, `caffeinate -i`. The Kaggle blocks cannot be reused there: their stamp records Kaggle's Python and package versions, and the run refuses blocks with a different stamp (one results file, one environment). Each information run's results file records its own environment; the runs were already split between Kaggle and the Mac by design (D-087).
- **Lesson:** the planning note asked for a timing smoke test before the long runs; it was not done for a2 and d. Any future long CPU job gets a short timing run first and is split so each session fits in 12 hours.
- **In plain words:** two background calculations on Kaggle hit the 12-hour time limit halfway; the Mac does this kind of calculation much faster, so it redoes them from the start rather than stitching together pieces computed on two different computers.

### D-106 | 2026-11-22 | P4 | ResNet training done; all five ViT seeds started; a2 back on Kaggle, d on the Mac
- **ResNet sessions (s1, s2):** COMPLETE after waiting in Kaggle's GPU queue (pushed 20:53 IST on 21 Nov, started about 01:44). Kaggle's session records: about 6.2 and 6.3 hours each (training plus re-rendering the images, which reproduced the recorded hashes). Each model's training time is recorded in its chunk (`train_seconds`, device Tesla T4). Outputs downloaded to `data/cache/final_v1/` (gitignored) for the freeze.
- **ViT (s3, s4):** with about 12.5 of the 30 weekly GPU-hours used and the committed estimate close to the ResNet times actually observed, the remaining quota covers all five ViT seeds, so the plan's 3-seed cut (§2) is not used. Both pushed at about 09:25 IST and running.
- **Observation for the report (not a change):** every ResNet model's best validation epoch was among the last few of the fixed 50 (the recipe keeps the best validation epoch), so they were still improving slowly at the end; the recipe was fixed before the tag and stays as it is.
- **Information runs (correcting D-105):** the Mac was not faster for the pyHalo run a2 (about an hour per block, partly because the Mac slept, against under an hour on Kaggle), so a2 went back to Kaggle CPU as version 2, resuming its 14 finished blocks from the zipped private dataset `srijeetbanerjee/lenser-info-a2-blocks-z` (D-069). Run d (line of sight), for which the Mac was several times faster than Kaggle in run e, runs on the Mac from the frozen clone with `caffeinate -s -i` (no system sleep while on power).
- **In plain words:** the first two model families are trained and used less GPU time than feared, so the third gets all five copies; one background calculation went back to Kaggle because the Mac turned out slower at it, and the other stays on the Mac, which is faster at that kind.

### D-107 | 2026-11-22 | P5 prep | The descriptive analyses of §4 and §7 written and tested (before any frozen model exists)
- **What:** `scripts/p5_descriptive.py` with `src/lenser/descriptive.py` and `configs/p5_descriptive_v1.yaml`. It uses the same checked inputs as `p5_evaluate.py` (`prepare`), on every rung, and computes only what the tagged plan lists as descriptive: (1) selective accuracy and realised coverage at the threshold that keeps 80% of the R0 VALIDATION images (frozen with the models; closes re-audit L9), per model unit and per seed; (2) worst group on each F3 rung (class x Einstein-radius tercile, radii read from the hash-checked sealed sidecar files); (3) paired flips R0 -> each F3 severity, with how many go right->wrong and wrong->right; (4) the ideal-observer ceiling Phi(S/N/2) for "class c or no substructure" with the prior-aware S/N (its line-of-sight version where the rung has one) and the oracle S/N as a looser bound, beside the models' two-class accuracy on the same lenses, with the share of lenses where the linear approximation is flagged (`prior_nonlinearity_max` > 1); (5) the lensing-blind floor: the committed `configs/p4_lensing_blind_v1.yaml` model fitted on the 90,000 R0 training images (re-rendered block by block, digest checked against `results/p4/final_data_hashes_v1.json`), evaluated on every rung with a 2,000-resample class-stratified interval.
- **Every number in the config is copied from the tagged plan** (coverage 0.8, terciles, F3 rungs, 2,000 resamples, cut 1); `tests/test_descriptive.py` checks them against `docs/preregistration.md` and the ladder. The script refuses a lensing-blind spec that differs from its version at `prereg-v1`.
- **Small supporting changes:** `lenser.data.iter_sim_split_blocks` (same images and digest as `generate_sim_split`, a few blocks in memory at a time; tested); `lenser.evaluate.load_sealed_rung(..., meta_keys=...)` returns recorded per-image parameters from the same hash-checked files; `p5_evaluate.build_probabilities` also keeps the R0 validation probabilities (needed for the frozen threshold). The confirmatory numbers are unchanged (the dry run still reproduces them) and the descriptive path is now part of the dry run.
- **Choices made here, all descriptive:** the two-class model accuracy is computed on the class-c lenses that have an information value together with the no-substructure lenses of the same indices (equal numbers, equal priors), and, for reference, on all images of both classes. The ceiling is the mean over lenses of Phi(S/N/2). The threshold uses the raw (not temperature-scaled) ensemble probabilities, as frozen with the models.
- **In plain words (drafted 2026-11-22 at Srijeet's request, not his own words):** besides the formal tests, the plan promised some plain descriptions: how accurate a model is when it only answers confident cases, which kind of lens it fails worst on, how often its answer flips when the lens population changes, how close it gets to the best accuracy physics allows, and how well a "cheating" classifier that sees only simple brightness statistics would do. This script computes exactly those, with every setting copied from the plan written before the results.

### D-108 | 2026-11-22 | P5 prep | Independent code QA of D-107: one high, four medium items fixed before any run
- **Audit:** `docs/audits/QA_2026-11-22_D107.md` (independent reviewer; it re-ran the tests and checked the plan text).
- **H1 fixed:** on the line-of-sight rungs (F6 x2, R4b) the ceiling used the plug-in `snr_prior_los`, which §4 (D-057) names only as the optimistic end of the bracket. It now uses the t*-inflated headline `snr_prior_los_infl` (the confirmatory code already did), and images without a finite t* are counted as flagged (`n_flagged`), not reported.
- **M1 fixed:** an undefined `prior_nonlinearity_max` now counts as non-linear, as §5 S3 defines it; the number undefined is reported. **M2 fixed:** the rungs with a line of sight are read from the ladder (`pyhalo_los_normalization` > 0), and the run refuses if line-of-sight values are missing on any of them or present on any other rung. **M3 fixed:** `configs/p5_descriptive_v1.yaml` must equal its version at `models-frozen-v1` (the tag goes on a later commit, before any evaluation), so its choices are frozen with the models. **M4 fixed:** new tests for the line-of-sight branch, undefined values, a class without information values, a model that never predicts a class, the ladder notes and the training-digest refusal; the dry run now covers the non-linearity branch and writes the results the way `write_results` does.
- **Low items:** L2 (the oracle ceiling is now computed on the same lenses), L3 (each rung's ceiling is labelled: real-galaxy rungs "minimal nuisance set", i.e. optimistic; instrument rungs "instrument grid", i.e. upper bound), L4 (the training config and hashes are read at `prereg-v1`, and the spec's `train` entry is checked), L6 (image statistics in chunks of 1,000), L8 (wording) fixed. L1 recorded: the Einstein-radius terciles pool the three classes (the plan's wording "the rung's own recorded Einstein radii"; every class draws its lens from the same population); per-class counts are reported. L5 and L7 noted: the full run takes about 25 minutes on the Mac (over rule 9's ~5 minutes, like `p5_predict.py`); it runs after the freeze, with at most 4 workers and nothing else heavy running.
- **In plain words (drafted 2026-11-22 at Srijeet's request, not his own words):** a second reviewer read the new script against the plan and found that, for lenses with extra haloes along the line of sight, it used the optimistic version of the physics limit instead of the plan's main version. That is fixed, along with four smaller gaps, before the script has ever touched a real result.

### D-109 | 2026-11-22 | P4 | The 15 final models frozen (`models/FROZEN_MANIFEST.json`, tag `models-frozen-v1`)
- **What:** the assembly session `lenser-p4-final-v1-assemble` (Kaggle CPU, pinned `a173c27`, the `prereg-v1` commit) re-rendered the 90,000 training and 9,000 validation images, reproduced the recorded digest (`results/p4/final_data_hashes_v1.json`), restored the 15 chunks of the four GPU sessions and wrote `results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json` (clean tree, committed). `scripts/p4_freeze_models.py` checked every weights file against the SHA-256 the training run recorded and wrote the manifest; the tag `models-frozen-v1` sits on the manifest commit, strictly after `prereg-v1` (pre-registration §10 step 5).
- **Recorded, not changed:** best validation epochs were 46-49 of 50 for the ResNets and 39-41 for the ViTs (the recipe keeps the best validation epoch; fixed before the tag). Weights live in `models/p4_final_v1/models/` (gitignored); a copy stays in `results/kaggle/p4_final_v1/v1/` and in the Kaggle kernel outputs.
- **No shifted evaluation has run.** Next: `scripts/p5_predict.py` (opens each sealed rung through `open_sealed_set`, loads each model through `frozen_model_path`).
- **In plain words (drafted 2026-11-22 at Srijeet's request, not his own words):** all fifteen trained models are now locked: their fingerprints are written in a committed file and a permanent git tag marks that moment, which comes after the plan was locked. From now on any model the evaluation loads must match these fingerprints exactly, so nobody can quietly retrain or swap a model after seeing results.

### D-110 | 2026-11-22 | P5 | Information run a2: second timeout, resumed as version 3
- **What happened:** a2 version 2 (Kaggle CPU) hit the 12-hour limit after 8 more blocks (22 of 30 done). Its F5_pyhalo_0.1 blocks take about 2 hours each on Kaggle (more subhaloes per image), against about 1 hour for F5_pyhalo_0.05.
- **Resumed (D-069 rule):** the 22 finished blocks (one stamp, checked) were uploaded as a new version of the private zipped dataset `srijeetbanerjee/lenser-info-a2-blocks-z`, and version 3 was pushed with the same pinned commit `a173c27` and pins (23:30 IST). About 5 blocks fit in one session, so a version 4 will be needed for the last 2-3 blocks; a2 is expected around 18:00 IST on 23 Nov.
- **Why not elsewhere:** Mac blocks carry a different environment stamp and cannot be mixed with Kaggle blocks (D-105), and the job has no option to split a variant across kernels; changing the code would change the stamp. Every confirmatory, secondary and descriptive script requires all six registered information runs, so the P5 tests wait for a2; U11 (real images) does not need them and runs after run d.
- **In plain words (drafted 2026-11-22 at Srijeet's request, not his own words):** one background physics calculation ran out of Kaggle's 12-hour session again, because its last part is twice as slow. Its finished pieces were saved and re-attached, and it continues from where it stopped; it needs about one more session after this one, so the main tests move to the evening of 23 November.

### D-111 | 2026-11-23 | P5 (U11) | Undefined values in the U11 analysis are stored as None and listed
- **What happened:** `scripts/u11_analyse.py` (run 04:35-05:25 IST on the committed `results/u11/infer_v1.json`) stopped at writing its results: a value was NaN, which the results writer refuses (`allow_nan=False`). A scratch check on the committed inference outputs showed the cause: Cohen's kappa between two model units is 0/0 when both give the same class to every image, which happens on some real samples and comparison rungs. Nothing was written.
- **Fix (reporting only, no number changes):** before writing, every non-finite value becomes None and its path is listed in `results.undefined`, as elsewhere in P5 (undefined is None, `lenser.descriptive._defined`). The test `test_analysis_script_end_to_end_on_synthetic_outputs` now includes a sample where every model gives one class and checks both. The analysis is exploratory (A3); it is re-run from this commit.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the real-image summary crashed on a division by zero: an agreement score between models is undefined when every model gives the same answer to every image. Such values are now saved as "undefined" with a list of where they occur, instead of crashing; no other number is affected.

### D-112 | 2026-11-23 | P5 (U11) | Audit of the freeze, P5 predictions and U11: no high item; U11 analysis completed as version 2
- **Audit:** `docs/audits/P5_freeze_predict_U11_audit.md` (independent reviewer: repo path, goal and checklist only). It re-hashed the 15 frozen models against the manifest at `models-frozen-v1`, the 315 P5 logits files, the sealed rungs (`open_sealed_set` on all 21) and the U11 inputs; recomputed 300 logits on CPU; re-ran `scripts/u11_analyse.py` and matched every number of `analysis_v1.json`. Tag order, clean provenance and train/test disjointness all PASS. Three FAILs, all in the U11 analysis or the handoff, and two UNCLEAR items, are answered here.
- **M-1 fixed (A3 coverage):** amendment A3 asks for the summaries "for each model unit and each member", for the E1m sub-sample, and abstention "beside the same share on every rung". Version 1 had only the units, no E1m and the six comparison rungs. `scripts/u11_analyse.py` now adds the per-member summaries (each member at its own frozen R0-validation threshold, coverage 0.8), E1m (rows of E1 whose ids are in the preparation record's `E1m_ids`, with the same OOD comparisons as E1), and abstention at each unit's frozen threshold on all 21 sealed rungs from the hash-checked P5 logits (`--predict results/p5/predict_v1.json`, unrotated images). Written as `results/u11/analysis_v2.json`; `analysis_v1.json` stays as the first, incomplete run and is superseded.
- **M-2 fixed:** the analysis records the path and SHA-256 of the inference file, the preparation record and the P5 predictions it read (`results.inputs`).
- **L-2, L-3, L-6 fixed:** `lenser.u11.cohen_kappa` returns None only when kappa is 0/0, and any other non-finite value now stops the run (instead of D-111's blanket conversion); `bootstrap_mean` reports how many non-finite values it dropped; `results.undefined` holds key lists; each kappa is stored with the raw agreement beside it (kappa can be near 0 when agreement is high but one class dominates: it must not be described as chance-level agreement).
- **L-1:** the handoff is rewritten in this session. **L-4 recorded:** U11 computes each unit's threshold from its own MPS re-computation of the R0-validation logits; the reviewer found these agree with the Kaggle validation logits to about 2e-8, so the two "frozen thresholds" differ only at that level. **L-5 recorded:** U11 records absolute file paths, so its re-run needs this Mac's layout. **L-7 recorded:** no separate end-of-P4 audit was run before P5 step 1; this audit covers the freeze after the fact.
- **UNCLEAR #9:** the weights were downloaded from the assembly kernel's output (`results/kaggle/p4_final_v1/v1/`), so a copy is there; the reviewer could not check Kaggle offline. **UNCLEAR #25:** the 04:35-05:25 window in D-111 comes from the chain log (`logs/u11_chain_v1.log`, inference done 04:35) and the watcher that saw the process end at 05:25; the re-run took about 7 minutes, so most of that window was probably not the analysis; the log of the failed run kept only the traceback.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** an independent check found the frozen models, the sealed test sets and the predictions exactly as recorded, and reproduced every real-image number. It also found that the real-image summary left out three things the plan had promised (each single model, a subgroup of Euclid lenses with ring sizes like the training ones, and "answer only when confident" on every test set) and did not record which input file it read. Those are added in a second version; the first file stays, labelled as incomplete.

### D-113 | 2026-11-23 | P5 (U11) | Re-check of D-112: fixes hold; the last three low items closed in version 3
- **Re-check:** `docs/audits/P5_freeze_predict_U11_recheck.md` (same independent reviewer). M-1, M-2, L-2, L-3, L-6 confirmed fixed; every v1 number is unchanged in v2; a full re-run reproduced all numbers of `analysis_v2.json`. No high or medium item.
- **FAIL #14 / L-2 fixed:** D-112 said E1m gets "the same OOD comparisons as E1", but the lens-vs-control pair was missing. E0m (the E0 control patches of the E1m lenses: E0 uses the lens ids) is added, with the pair E1m vs E0m.
- **L-1 fixed:** A3 puts every analysis under "each model unit and each member"; the OOD scores, their AUROCs and the every-rung abstention are now also per member (`members_ood`, `members_ood_auroc`, `members_abstention_all_rungs`). Per-member mutual information is 0 by construction (one member cannot disagree with itself) and is reported as such, not as a finding.
- **L-3 (correction of D-111):** the failed run did not take 04:35-05:25 IST. The chain log was last written at 04:42 IST, so it ran about 7 minutes and stopped at the write; 05:25 is only when the watcher next looked. The log is gitignored; this timing is not used anywhere.
- Written as `results/u11/analysis_v3.json` (v1 and v2 stay; v3 supersedes them).
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the second check confirmed the repairs and found three small gaps: the subgroup of Euclid lenses lacked its "lens versus empty sky" comparison, and two summaries were given only for each model family, not for each single model. Both are added; a wrong time in an earlier note is corrected.

### D-114 | 2026-11-23 | P5 | Information run a2: version 3 timed out at 28 of 30 blocks; version 4 runs the last two
- Version 3 restored the 22 blocks, then computed 6 F5_pyhalo_0.1 blocks (about 1.9 hours each, from its log) before the 12-hour limit (11:32 IST). All 28 blocks carry one stamp (checked). They were uploaded as a new version of `srijeetbanerjee/lenser-info-a2-blocks-z` (zip keeping the folder, D-069), and version 4 was pushed at 11:34 IST with the same pinned commit `a173c27`. Expected about 15:40 IST; then the 19 tests (D-110).
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the slow physics run used up another Kaggle session but got through six more of its pieces; only two are left, so this last session should finish this afternoon.

### D-115 | 2026-11-23 | P5 | Results of the 19 tests, the P5 audit, and how they may be read
- **Run (all clean, committed):** `results/p5/confirmatory_v1.json` (scripts/p5_evaluate.py), `secondary_v1.json`, `descriptive_v1.json`, computed at `b85b616` from the registered inputs after both tags. Supported after Holm and robust (5 of 5 seeds): C2, and P-1, P-3, P-4, P-5, P-6 for all three model units; P-2 not supported for any unit (the effect has the opposite sign). Numbers only from those files.
- **Audit:** `docs/audits/P5_audit.md` (independent reviewer). Every estimate, per-seed estimate, p-value and Holm step reproduces; seals, leakage, temperature fit and plan-vs-code all PASS; equal Holm values are the bootstrap floor (p = 1/10,001 times the Holm multiplier) and C2's exact binomial p underflows to 0 (to be printed as "< 1e-300", L1). Two readings FAIL and three high findings, answered here.
- **Rules for reading the results (binding for the paper):**
  1. **P-6 (H1):** the pooled advantage of the prior-aware S/N over confidence comes from differences BETWEEN the two classes (the networks fail mostly on the vortex class, whose S/N is lower). Within the cdm class confidence ranks errors better than the S/N; within the vortex class neither does better than chance. A score that knows only the true class beats both. P-6 is reported as "supported as registered (pooled over cdm and vortex)" and always with the per-class AUCs and the class-only AUC beside it (`results/p5/posthoc_v1.json`, post hoc). It must not be described as "physics knows better than the model which images it gets wrong" image by image.
  2. **P-4 (H2):** supported as defined, but the predicted-cdm set on F5 consists of unchanged vortex images, not cdm images. The real behaviour on F5 is that all three ensembles call every true cdm lens "no substructure" with near-certain confidence (composition in `posthoc_v1.json`). The plan's gloss for P-4 is not used.
  3. **Lensing-blind floor (H3):** a logistic model on brightness statistics only (fitted on R0 training statistics) is far above chance on R0, and it fails in the same places as the networks (`descriptive_v1.json`). Every network accuracy is reported beside it; R0 accuracy is not evidence that the networks detect substructure.
  4. **P-3 (M1):** the refit S/N tracks which (rung, class) groups fail, not which single images fail (group split in `posthoc_v1.json`).
  5. **P-5 (M2)** is close to implied by P-1 (in-distribution temperatures are near 1); **C2 (M3)** concerns the refit yardstick only: on the same F5 images the prior-aware and oracle S/N are high (`posthoc_v1.json`, `c2_context`); **P-2 (M4)** is a failed prediction and is reported as such, with no reversed claim.
- **Post hoc, labelled:** `scripts/p5_posthoc.py` (tests: `tests/test_p5_posthoc.py`) computes those decompositions from the same checked inputs; nothing in it is a test of the plan. Information run a2 finished after the predictions existed; it is model-free, ran the tagged config at the tag commit and reproduces (audit L5); the paper's timeline will say so.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the planned tests ran and almost all came out as predicted, and an independent check reproduced every number. But the check also showed that two of the "wins" mean less than their names suggest: the physics-versus-confidence result holds only when the two kinds of dark matter are pooled, and inside each kind the model's own confidence is as good or better; and a very simple classifier that only looks at brightness already gets most R0 images right, so the networks' high accuracy does not show they see dark matter. The clearest, honest findings are different and stronger in a way: under a realistic population of dark-matter clumps the networks call every lens "no clumps" with near-total confidence, although the physics says the signal is there for an observer who knows the lens population; and they collapse with full confidence when the lens population changes.

### D-116 | 2026-11-23 | P5 | Re-check of the post-hoc work; corrections to D-115's wording
- **Re-check:** `docs/audits/P5_recheck.md` (same independent reviewer): `scripts/p5_posthoc.py` computes what it says from the same checked inputs and sealed order as the confirmatory run; `results/p5/posthoc_v1.json` is clean and reproduces exactly; C016 and C018 move to PASS (post hoc). D-115's binding reading rules 1-5 PASS.
- **Corrections (D-115 stays as written; these override it):**
  1. D-115's plain-words sentence "inside each kind the model's own confidence is as good or better" is wrong for the vortex class: there the ensembles' confidence ranks their own errors WORSE than chance (it is most confident on the images it gets wrong), and the S/N does not beat chance either. This is the most direct answer to the paper's title question and is stated in C016.
  2. "Collapse with full confidence" overstates: on F3-large the networks' confidence is high, not total. Use "high confidence".
  3. C017 is reworded: the lensing-blind floor is at or near the networks' accuracy on most shifted rungs, not on every one; on F2 noise x2 the networks keep more.
  4. C015: C2 involves no model, so the robustness rule does not apply to it. C018: the prior-aware S/N is the approximate linear-Gaussian estimate (some images are flagged non-linear).
  5. The group-accuracy AUC for P-3 is an upper bound for any score that knows only the (rung, class) group (it is built from the same correctness), stated in the script's docstring.
- **Code:** `scripts/p5_posthoc.py` now marks its output dirty if the code changes during the run (as `p5_evaluate.py` does), and `tests/test_p5_posthoc.py` runs `run()` end to end on a toy store, including the sealed-order refusal. No number changes.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the second check confirmed the extra analyses and caught three sentences that said slightly more than the data: for the vortex class the model's confidence is not "as good" at spotting its mistakes, it is worse than guessing, which is the clearest yes-answer to our title question; "full confidence" should be "high confidence"; and the brightness-only classifier keeps up with the networks on most, not all, shifted sets.

### D-117 | 2026-11-23 | P6 | P5 approved; P6 plan; amendment A5
- **Srijeet approved P5 and the start of P6** on 2026-11-23 ("Approve, start P6").
- **P6 is fully registered** (§8 fixes 1-5, `configs/p6_fixes_v1.yaml`, `configs/p4_fix_data_v1.yaml` with leakage-checked hashes; S5 in §5). Order of work:
  1. Fixes 1 (temperature on R0 validation) and 2 (deep ensemble) from the frozen P5 outputs: Mac, no GPU.
  2. Fix 5 (condition-aware temperature): render the registered `val_shift` images (7 conditions x 3,000 per class), run the 15 frozen models on them, fit (a, b, c); Mac, no GPU; applied only to the 17 R0-grid rungs.
  3. Fixes 3 (realism augmentation, ResNet-18-pretrained, 5 seeds) and 4 (DANN, 3 seeds): Kaggle GPU, after a scripted GPU-hour estimate and Srijeet's yes (rule 9); then `fixes-frozen-v1` (A5) before they see any sealed set.
  4. S5 for each fix (Holm per fix, two-sided, 10,000 resamples per A5); P6 audit.
- **Amendment A5 (tag `prereg-v1-a5`):** S5 had A1's defect (families of 126 and 102 two-sided tests cannot reject with 2,000 resamples); raised to 10,000. And the procedure for freezing the fix-3/4 models (manifest + tag before any sealed evaluation). Written after P5's results were known; A5 states exactly what existed and why neither change can favour an outcome.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** P6 tests the five repairs the plan named in advance. Two can be computed at once from the saved model outputs, one needs a few more simulated images, and two need new GPU training. Before starting, the plan's fix family turned out to have the same counting problem as an earlier family (too few resamples to ever pass the multiple-testing bar), so that is corrected openly, and the plan now says the new repaired models must also be locked before they see any test image.

### D-118 | 2026-11-23 | P6 | S5 code for fixes 1 and 2; faster equal-mass ECE with identical values
- `scripts/p6_s5.py` computes S5 from the frozen P5 outputs for fix 1 (each ensemble scaled after pooling with its R0-validation temperature, the temperatures P-5 used, vs the uncorrected ensemble) and fix 2 (the 5-seed ensemble vs the mean of its members' values), on all 21 rungs, NLL and top-label ECE (15 equal-mass bins), two-sided paired bootstrap stratified by true class, 10,000 resamples (A5), Holm within each fix. It refuses `configs/p6_s5_v1.yaml` unless it equals its version at `prereg-v1-a5`, and `configs/p6_fixes_v1.yaml` unless it equals its version at `prereg-v1`. Library: `lenser.secondary.two_sided_change_vs_members`, `s5_metrics`, `s5_family`; tests `tests/test_p6_s5.py`.
- **Speed:** `lenser.uncertainty._bins_equal_mass` assigned tie ranks in a Python loop; on bootstrap resamples (thousands of tie groups) ECE took about 5 ms per call, so fix 2's family alone would have run for hours. The ranks are now assigned with the same arithmetic without the loop (as `lenser.confirmatory.auc` already does). Values are identical: a new test compares the bins with the former loop on data with heavy ties, and 40 randomised ECE values were byte-identical before and after. P5's S2 results are unaffected.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the code for the first two repairs is ready: rescaling each model's confidence with one number fitted on clean practice images, and averaging five copies of each model. A slow step in the calibration measure was made about seven times faster without changing a single computed value, which a test now guarantees.

### D-119 | 2026-11-23 | P6 | GPU approval for fixes 3 and 4; GPU-hour estimate; fix data rendered on the Mac
- **Results of fixes 1 and 2 exist** (`results/p6/s5_fix1_fix2_v1.json`, clean, from 208091c). They are read in the P6 audit, not here.
- **Srijeet approved the GPU work** for fixes 3 and 4 on 2026-11-23, in his words: "Okay, go ahead, use the GPU and keep continuing." That is the rule 9 approval for the estimate below (about 14 GPU-hours in total in the scripted preview; the committed run of `scripts/p6_gpu_estimate.py` is the number of record).
- **Estimate:** `scripts/p6_gpu_estimate.py` reads only committed measurements (the T4 seconds per resnet18_pt chunk of the final run, its render time per image, and the R4a/R0 render-cost ratio from `ladder_cost_v1.json`). One stated assumption, not measured: a DANN step costs 2 times a normal step (source and target batches both pass through the backbone).
- **The DANN target and the `val_shift` images are rendered once on the Mac** by `scripts/p6_fix_data.py`. Why: the DANN target uses real galaxies on the Euclid grid, which renders much more slowly than R0, so rendering it inside a 12-hour GPU session would waste GPU time. The script refuses any set whose content hashes differ from those recorded before the tag (`results/p4/fix_data_hashes_v1.json`). It also runs the registered leakage check `dann_galaxies_vs_sealed_galaxies`: every sealed set is opened through `lenser.seal.open_sealed_set` and its real-galaxy ids are compared with the target's by `lenser.hashing.assert_disjoint`. The DANN target file is uploaded to Kaggle as a private dataset, and the GPU job re-checks its hashes before training.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** Srijeet said yes to using about 14 hours of free Kaggle GPU for the two repairs that need new training. To save GPU time, the slow-to-draw realistic images are drawn once on the Mac, and they are checked to be exactly the images registered in advance. A further check confirms that none of their real galaxies appears in any sealed test set.

### D-120 | 2026-11-23 | P6 | The GPU jobs of fixes 3 and 4
- **Fix 3** (`configs/p6_fix3_aug_v1.yaml`, `kaggle/jobs/p6_fix3_aug_v1/`, tests `tests/test_p6_fix3.py`): the standard training job (`lenser.baselines.run_job`) with three optional `sim` keys added to `prepare_sim`:
  1. `registry_name` (the splits are the registered `p4_final_v1` splits 0 and 1);
  2. `conditions` (the registered draw rule, per image);
  3. `expected_hash_names` (train -> aug_train, val -> aug_val in `results/p4/fix_data_hashes_v1.json`).

  Model, seeds and recipe are the registered ones; a test ties each value to the tagged configs. New in `prepare_sim` for every run: when the record lists hashes, the first 2 images per class of each split are rendered and compared before the full render, so a package-version mismatch stops a GPU session in seconds. The train/val content-hash check is the registered leakage check `aug_train_vs_aug_val`. On the Mac the augmented first images reproduce the record (test).
- **Fix 4** (`lenser.dann`, `configs/p6_fix4_dann_v1.yaml`, `kaggle/jobs/p6_fix4_dann_v1/`, tests `tests/test_dann.py`): every registered setting of `p6_fixes_v1.yaml` `dann` is implemented as written; the module docstring lists them. Choices the registration did not spell out, fixed here before any training:
  1. Target images are standardised with the source training mean and std. These are the numbers stored with the model and used at test time; per-domain standardisation would be a different fix.
  2. "Epochs with p >= 0.5" means epochs that end at p >= 0.5 (with 50 epochs, the last 26).
  3. The target order uses its own random stream (seed, 1).
  4. The target is selected by position (per-class indices 0-9,999 for training, 10,000-10,999 for the diagnostic). Its labels are never read; a test checks that no target label is stored with the outputs.
  5. Per epoch the job records, label-free on the diagnostic images: the share of each predicted class, the mean confidence, and how well the domain head separates them from the source validation images.
  6. The kept domain head is saved in the model file, for transparency; evaluation uses only the classifier.

  The job checks the target file against the committed render record (file SHA-256) and the recorded hashes. It runs the registered leakage check `dann_target_vs_val` as content hashes of source train, source val, target training and target diagnostic images, all disjoint. A tiny end-to-end test runs the job and checks that a shared image stops it.
- **Code review before launch** (`docs/audits/P6_gpu_code_review.md`): no blockers. Two should-fix items are fixed:
  1. A chunk now starts only if it can finish inside the session budget (`lenser.baselines.time_left_for_chunk`).
  2. The launcher test checks that fix 4's pinned commit holds the render record.

  The useful nits are fixed too. One is stated here: when fewer than 128 target images are left in a pass, they are dropped and the order is reshuffled (48 per pass of 30,000, a different 48 each time). The DANN chunks are named `dann_resnet18_pt__s<seed>`.
- **Galaxy check (fix to D-119's script):** the sealed rungs share one test-galaxy pool with each other by design, so the target's galaxies are compared with the union of the sealed rungs' galaxies, not each pair of sets. The first render run stopped on exactly that pairwise comparison, before writing anything; its saved blocks are reused.
- **Launchers** (`kaggle/jobs/p6_fix3_aug_v1_s1`, `p6_fix4_dann_v1_s1`): one GPU session each, the bundle mode of D-029, the package pins of the final training, and a refusal unless the pinned commit descends from `prereg-v1` (test `tests/test_p6_jobs.py`). Fix 4's pinned commit must also hold the committed render record of the target.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the two repairs that need new training are ready to run on Kaggle. Repair 3 retrains the pretrained ResNet on the same practice images, now drawn with random blur and noise. Repair 4 retrains it while a second small network tries to tell clean simulations from realistic images, and the main network is pushed to make them look alike. It never sees the answers for the realistic images. Both jobs refuse to start if their images are not exactly the ones registered in advance, or if any image is shared with the sets they are checked against.

### D-121 | 2026-11-23 | P6 | Fix data rendered and checked; fix 5 code
- **Render record** `results/p6/fix_data_render_v1.json` (clean, from 356c378): the DANN target (33,000 images) and the seven `val_shift` sets (9,000 each) reproduce, image by image, the hashes recorded before the tag. The target's real galaxies are disjoint from every sealed rung's galaxies (`dann_galaxies_vs_sealed_galaxies`, counts in the record).
- **Fix 5** (`scripts/p6_fix5.py`, tests `tests/test_p6_fix5.py`), as registered in `configs/p6_fixes_v1.yaml` `condition_temperature`:
  1. `predict` runs the 15 frozen models (loaded only through `lenser.seal.frozen_model_path` after `require_frozen_models`) on the 7 `val_shift` sets. Each set is checked first against the render record and the recorded hashes.
  2. `fit` fits (a, b, c) of log T = a + b ln(psf/0.087) + c ln(sigma/0.01) per model and per 5-seed ensemble, with each condition weighted equally, by L-BFGS-B from (0, 0, 0), gtol 1e-8, at most 500 iterations. The ensemble is fitted on the log of its pooled probabilities, as fix 1. The gradient is analytic and tested against finite differences. On simulated data with a known answer, the fit recovers it.
  3. Leave-one-condition-out check on the ensembles, as registered.
  4. The conditions' (psf, sigma) are read through the same settings code that rendered them, and a rung's through `lenser.ladder.rung`. Instrument rungs are refused: they are outside the form's domain, which is the registered `not_applicable`.
- **S5 for fix 5** (`scripts/p6_s5.py --fix5 <fit>`): the uncorrected ensemble against the ensemble rescaled at the rung's own (psf, sigma), on the 17 registered rungs. A dirty fit file is refused.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the extra images for repairs 4 and 5 are drawn and are exactly the ones registered in advance. Repair 5's code is ready. It learns how much to soften each model's confidence from how blurry and noisy the image is, using practice images at the known blur and noise levels and never a test image.

### D-122 | 2026-11-23 | P6 | Fix 5 results and how they must be read
- **Files** (all clean):
  - `results/p6/val_shift_predict_v1.json`: the 15 frozen models on the 7 `val_shift` sets.
  - `results/p6/fix5_fit_v1.json`: (a, b, c) per model and per ensemble, with the leave-one-condition-out check.
  - `results/p6/s5_fix5_v1.json`: S5, the pre-registered family, 102 tests, Holm.

  A naming bug in the fit step (model file names vs the P5 analysis units) was found and fixed, with a test, before the fit ran.
- **Reading rules (binding for the paper, written after seeing the results, so labelled as such):**
  1. On the fit data, under the strongest blur and noise the fitted temperatures are so large that the ensembles' predictions become close to uniform. The NLL moves from far worse than guessing to about the NLL of a uniform guess over 3 classes. Read this as "the correction makes the models admit they cannot tell", not as "the models see more".
  2. On the sealed rungs, S5 shows the rule improves the ensembles where the shift is in the observing conditions it models (F1, F2: label `fitted_at_the_rungs_own_condition`). It makes them significantly worse on every rung whose shift is not in those conditions (F3-F6, observed at R0's PSF and noise), and also on R0 for some units (counts and estimates per row in `s5_fix5_v1.json`).
  3. The reason is visible in the fit: at R0's conditions the fitted temperature is exp(a), which is below 1 for the three ensembles, so the rule sharpens confidence wherever psf and sigma equal R0's. The fit trades clean-condition calibration for the large F1/F2 gains (equal weight per condition, six of seven conditions shifted).
  4. Consequence for the paper: a correction keyed to known observing conditions can only help against shifts in those conditions. Against the physically important shifts (lens population, real galaxies, a realistic subhalo population, line of sight) it can make overconfidence worse. This is reported with the same weight as the gains. No claim that fix 5 "fixes calibration under shift" may be made.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** repair 5 makes the models humble exactly when the telescope image is blurry or noisy, which they cannot handle, and there it works very well. But it learned to make them a bit more sure of themselves on sharp, clean-looking images. So when the problem is something else, such as differently shaped lenses or realistic dark matter, they become even more overconfident than before. A fix that only knows about blur and noise cannot protect against problems that have nothing to do with blur and noise.

### D-123 | 2026-11-23 | P6 | Kaggle GPU quota is short; fix 4 first, fix 3 after the weekly reset
- **Fact (reported by Srijeet at about 22:05 IST):** 6 h 30 min of Kaggle GPU quota is left this week. The scripted estimate (`results/p6/gpu_estimate_v1.json`) needs about 7.5 h for fix 4 (3 seeds) and about 6.3 h for fix 3 (5 seeds), so both cannot finish this week.
- **Decision:** fix 4 (DANN), which was already running, keeps the remaining quota. Fix 3's queued session is cancelled, because two sessions at once would spend the quota twice as fast and could leave both runs short of a finished seed. Each seed is saved as a resumable chunk when it finishes. If the quota ends during the last seed, the next session restores the finished seeds (same stamp: same commit, config and data) and trains only what is missing. Fix 3 runs in one session after the weekly reset, from the same pinned commit. Nothing about either fix changes; only the timing does.
- **Consequence:** P6 finishes after the reset. Fixes 1, 2 and 5 are complete in the meantime, and the freeze (`fixes-frozen-v1`, A5) waits until every fix-3/4 model exists.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the free GPU time for this week is almost used up, enough for most of one of the two retraining repairs but not both. The DANN repair keeps running and saves each finished model. The other repair waits for next week's free hours. The plan and settings do not change, only the dates.

### D-124 | 2026-11-23 | P6 | Freezing and evaluating the fix-3/4 models (A5); the baseline of fixes 3 and 4
- **Freeze (A5):** `scripts/p6_freeze_fixes.py` writes `models/FIXES_MANIFEST.json` only from clean results of the two registered job configs, with every registered seed present and every weights file matching the hash its training run recorded. The manifest is written once and never replaced. After it is committed, the tag `fixes-frozen-v1` goes on a later commit. `.gitignore` now admits that manifest file; a test showed it could not be committed before.
- **Loader:** `lenser.seal.require_fix_models`, `open_sealed_set_for_fixes` and `fix_model_path`. They refuse unless:
  - all checks of the 15 final models hold;
  - `fixes-frozen-v1` sits on a commit strictly after `models-frozen-v1` and is an ancestor of HEAD;
  - every fix model on disk matches the manifest read from that tag.

  Tests are in `tests/test_seal.py`.
- **Predictions:** `scripts/p6_predict_fixes.py` (as `p5_predict.py`, through those checks only).
- **The baseline of fixes 3 and 4 (an open detail of the registration, fixed here before any fix-3/4 model exists):** `configs/p6_s5_v1.yaml` says "uncorrected_ensemble" and lists the fix's seeds. The comparison is the ensemble of the fix's models against the ensemble of the ORIGINAL frozen resnet18_pt models with the SAME seeds. For fix 3 that is all 5 seeds, the P5 ensemble itself. For fix 4 it is seeds 0-2, a 3-member ensemble. Why: comparing a 3-model DANN ensemble with a 5-model original would mix the effect of ensemble size (fix 2) into fix 4. Code: `scripts/p6_s5.py` (`fix_ensembles`, `pairs_for`); test `tests/test_p6_s5.py`.
- **In plain words (drafted 2026-11-23 at Srijeet's request, not his own words):** the newly trained repaired models will be locked the same way as the original 15, before they see any test, and can only be opened by a check that they were not changed afterwards. Each repaired group is compared with the original model trained from the same starting seeds and in the same number, so the comparison measures the repair and not just "more models".

### D-125 | 2026-11-24 | P6 | Fix 4 trained; where fix 3 can be trained
- **Fix 4 is complete.** All 3 seeds trained in one Kaggle T4 session from the pinned commit 8e7a8db (`results/kaggle/p6_fix4_dann_v1/v1/results.json`, clean). The job checked the source images against the recorded hashes, the target file against the render record, and the `dann_target_vs_val` leakage check. Weights were copied to `models/p6_fix4/models/` (gitignored) and match the hashes the run recorded. The label-free diagnostic per epoch shows the intended DANN behaviour: the domain head starts out separating source from target almost perfectly and ends near chance. The models are not frozen yet: A5 freezes fixes 3 and 4 together in one manifest and one tag.
- **Fix 3 has no GPU yet:** Srijeet reports 0 h of Kaggle GPU quota left this week. The options were compared on what would make fix 3 identical in every respect to how fix 4 and the 15 final models were trained:
  1. **Kaggle after the weekly reset:** the same GPU type (T4), the same image, the same reviewed launcher and pinned commit, the same package pins, and no code change.
  2. **Free Colab T4:** the same GPU type, but about 12.7 GB of RAM. The job's peak memory exceeds that: 90,000 images in float16 plus a full float32 copy to compute the input mean and std. It would need a code change, a new review and a new pinned commit. Free GPU time is also not guaranteed, so a 6-hour run can need several sessions over days.
  3. **The Mac (Apple M5, 16 GB) on MPS:** a timing probe (not a committed result) showed a training step several times slower than the T4, so 5 seeds would take more than a day on a fanless laptop. Mixed precision is off on MPS, so the training would not be the registered recipe as it ran for every other model.
- **Decision:** fix 3 runs on Kaggle as soon as the quota resets, from the same pinned commit (kernel `kaggle/jobs/p6_fix3_aug_v1_s1`, unchanged). Option 2 stays open if the reset is more than a few days away and Srijeet prefers speed. Meanwhile all non-GPU work goes ahead.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the domain-adaptation repair finished training, and its own check shows it learned to make clean and realistic images look alike to the network. The last repair needs about 6 more hours of the same kind of graphics card. The fairest and safest way is to use Kaggle again when the free hours come back, so that every model in the study was trained the same way. Colab's free machine has too little memory for this job without changing reviewed code, and the laptop would take more than a day and train slightly differently.

### D-126 | 2026-11-24 | P6 | Partial P6 audit; corrections to D-122 and D-125
- **Audit:** `docs/audits/P6_audit_partial.md` (independent reviewer, own code). No FAIL.
  - Every S5 point estimate of fixes 1, 2 and 5 reproduces, re-bootstrapped p-values agree within Monte Carlo error, and no Holm decision changes.
  - Fix 1's temperatures are the R0-validation ones. Fix 5's (a, b, c) reproduce from `val_shift` only, and the instrument rungs are excluded.
  - All inputs re-hash. All 21 seals equal their `prereg-v1` copies. The fix data share no image with any sealed set and no DANN galaxy with any sealed rung.
  - Fix 4 follows its registration, never reads target labels, and no fix model has seen a sealed set.
  - Order: A5 and the S5 config came before every S5 result.
- **Corrections (D-122 and D-125 stay as written; these override them):**
  1. **D-122 rule 2:** fix 5 makes the ensembles' NLL significantly worse on every F3-F6 rung. ECE gets worse on most of those rows, not on all of them: on the F5 rungs the scratch ResNet's ECE is significantly better, and some rows show no detected change (rows in `s5_fix5_v1.json`). Rule 4's conclusion stands, stated as NLL-based: a correction keyed to known observing conditions can make the ensembles' probabilistic predictions worse on shifts outside those conditions.
  2. **D-125, DANN diagnostic:** "the domain head ends near chance" is too strong. At the kept epoch the head's separation of source and target is close to chance for two seeds and still clearly above chance for one (per-epoch values in `results/kaggle/p6_fix4_dann_v1/v1/results.json`). Read it as "domain separation falls a long way during training", not "the domains become indistinguishable".
  3. **D-122, the naming bug:** git order shows it. Commit efd180c (the fix) comes before e26ab5e (the first fit results), and no fit file exists before it.
  4. **D-125, Colab memory and Mac speed:** these were reasons for choosing a route, from a timing probe and the known memory size. They are not committed results and must not be cited as findings.
  5. **D-124:** the same-seed baseline is already what the plan's §5 says. D-124 made it explicit; it was not an open detail.
- **Clipping (audit note):** fix 1 takes logs of pooled probabilities clipped at 1e-12, fix 5 at 1e-300 (`scripts/p6_fix5.py`). The fit and the application of fix 5 use the same clipping, so fix 5 is internally consistent. An exploratory refit with fix 1's clipping (not a committed result) changed the fitted coefficients only slightly and left the temperature at R0 conditions below 1 for all three ensembles. If the paper discusses this, the final P6 audit adds a committed sensitivity script.
- **Srijeet's decision (2026-11-24):** "Okay, we will wait for the Kaggle weekly reset, no issue." Fix 3 runs on Kaggle after the reset, as D-125 recommended.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the independent checker recomputed every finished result of the repairs and found no error. It caught three sentences that said a little more than the data: repair 5 hurts the main score on every non-blur, non-noise test but not every secondary score; the DANN check shows the network got much worse at telling the two kinds of image apart, not that it became unable to; and two practical reasons for the GPU choice are not measured results. These are now corrected.

### D-127 | 2026-11-24 | P6 | Research on the fixes; stage-1 reading repairs; a second, registered stage
- **Srijeet's request (2026-11-24):** "do proper research and whatever exists and how we can improve ... find if there are any fixes can be done. Do major fixes if needed ... do the major tasks on the Kaggle GPU."
- **Research:** three independent agents, summarised in `docs/research/P6_stage2_research.md`. Every paper there is a lead, not a citation, until it passes the scripted literature route (rule 5).
- **Principle (binding):** a registered fix that came out badly is a finding, not a flaw. No stage-1 fix, metric or test is changed after its results. Changing them would be the major flaw (rule 2). Improvements are tested in a separate stage with its own pre-registration.
- **Stage 1, reading repairs (post hoc, labelled; before any of C019-C021 is used):** a committed script `scripts/p6_posthoc.py` will compute, from the existing logits only, the items of §2 of the research note:
  1. Brier score and the uniform-predictor reference beside every fix;
  2. a collapse table (per-member predicted shares and confidence);
  3. NLL clip sensitivity;
  4. fix 1 in both orders (pool then scale, registered; scale then pool);
  5. a seed-level bootstrap beside the image bootstrap;
  6. fix 4's domain separation as |AUC - 0.5|;
  7. a feature-space check of the pyHalo rung;
  8. an instrument-rung pixel/flux diagnostic.

  C019-C021 are set to UNCLEAR until then. Their current wording does not show, for example, that C020's NLL part is guaranteed by convexity, or that C019's pattern is the sign of T - 1 on collapsed rungs.
- **Stage 2 (decided; plan to be written and tagged `prereg-v2` before any stage-2 evaluation):**
  - **Design:** methods designed on training and validation data only. They are evaluated once on a FRESH sealed ladder with new seeds and new held-out real galaxies, whose seals are committed before the tag. The v1 sealed sets become a declared development set.
  - **Candidates:**
    - post hoc, CPU: feature-space abstention, last-layer Laplace, a guarded condition temperature, pool-vs-member calibration, test-time batch-norm statistics (ResNets only);
    - training, GPU: a domain-randomised simulator with whole shift families held out, its 5-seed ensemble, shortcut control, in-domain ceilings, and a pyHalo-trained separability check.
  - **Metrics:** Brier and NLL with a stated clip and the uniform reference, a seed-level bootstrap, and risk-coverage curves.
- **Scope:** stage 2 answers the same question ("can they be made to know when they are wrong?"), so it belongs to this paper; it runs before P7. Stage-1 fix 3 still runs as registered after the GPU reset.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the research confirms our repairs failed in the ways the wider field would predict, which makes them believable findings. It also showed that a few of our statements need fairer measures before they go in a paper. Some "wins" are guaranteed by maths, and on fully collapsed tests one score cannot move at all. Those fixes come first. Then a second, separately locked stage tests better repairs on brand-new test images. Any good result there will be real and not tuned to tests we have already seen.

### D-128 | 2026-11-24 | P6 | Post-hoc re-reading of fixes 1, 2 and 5 (D-127 item 1)
- **File:** `results/p6/posthoc_v1.json` (clean, from eb049fd, `scripts/p6_posthoc.py`). It is post hoc: none of it is a registered test.
- **What it shows (wording in C019-C022, all awaiting the final P6 audit):**
  1. **The headline:** on all but one or two of the twenty shifted rungs, every uncorrected ensemble's Brier score is at or above a uniform guess. On the collapsed rungs it sits near the value of one confident answer for every image. Read: under almost every shift, the models' probabilities are worse than saying "I don't know".
  2. **Fix 1:**
     - In the registered order (pool, then scale), the NLL changes are large on shifted rungs but Brier barely moves, because the NLL is carried by images near the probability floor.
     - The other order (scale each member, then pool) lowers NLL on every shifted rung for all three units. So the scratch ResNet's backfire is a consequence of the registered order, which pools under-confident members on R0.
     - The seed-and-image bootstrap agrees in direction with the image-only S5.
  3. **Fix 2:** the ensemble beats its members in both NLL and Brier on every rung, as convexity guarantees. The gain is zero where all members collapse to the same answer.
  4. **Fix 5:**
     - The Brier gains on F1/F2 come from moving towards the uniform guess.
     - In Brier, the F3, F4 and F6 losses are small but their seed-and-image intervals exclude zero, and F5 is unchanged or nearly so.
     - In exact NLL the F3-F6 losses are large.
- **Binding for the paper:** report Brier and exact NLL beside the registered S5 metrics, with the uniform reference. State that fix 2's direction and fix 1's direction on collapsed rungs are mathematically determined. Report fix 1 in both orders, the registered one first. ECE rows on collapsed rungs are ceiling effects and must not be read as "no change". Still to do from D-127 (they need new forward passes through the seal API): the feature-space check of the pyHalo rung, the instrument-rung pixel/flux diagnostic, and fix 4's |AUC - 0.5|.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** measured fairly, the models' probabilities on almost every changed test are worse than a model that always answers "one third each". So they are not just sometimes wrong; their confidence is actively misleading. The confidence-rescaling repair looks better or worse mostly because of how a handful of hopeless images are scored. Averaging five models always helps a little, as maths guarantees. The blur-and-noise repair mainly teaches the models to say "I don't know" on blurry images.

### D-129 | 2026-11-24 | P6 | Feature-space and pixel diagnostics on the v1 ladder (post hoc)
- `scripts/p6_features.py` (tests `tests/test_p6_features.py`) implements D-127 items 7 and 8. For each frozen model:
  - penultimate features, with class Gaussians and a background Gaussian fitted on the final R0 validation split (re-rendered and checked against the recorded hashes);
  - per sealed rung, opened through the seal API: how well the relative Mahalanobis score tells the rung from R0, how well it and the softmax confidence rank the model's own errors, and where each true class falls among the feature-space class means;
  - pixel statistics of the images as the models see them.
- **Purpose:**
  1. Answer whether realistic-CDM images sit in the no-substructure feature cluster. If they do, no post-hoc method can flag them.
  2. Look for a pixel or flux mismatch on the instrument rungs, whose S/N is high but where the networks collapse.
  3. Give stage 2 a development baseline for feature-space abstention.

  The v1 sealed sets serve here as stage 2's declared development set (D-127). Nothing here is a registered test, and no result here will be used to choose a stage-2 method without being stated as such.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** this looks inside the networks to see whether realistic dark-matter images look, to them, just like clean images without dark matter, and whether the telescope-style images are odd at the pixel level. That tells us which repairs could work at all.

### D-130 | 2026-11-24 | P6 | Reading of the feature and pixel diagnostics (post hoc, development set for stage 2)
- **File:** `results/p6/features_v1.json` (clean, from 79fa460); per-image scores in `data/cache/p6_features/` (gitignored, hashes in the file). Post hoc; v1 sealed sets used as stage 2's declared development set (D-127).
- **Findings (to be worded as claims only after the final P6 audit):**
  1. **The realistic-subhalo (F5) and line-of-sight (F6) rungs:** for every model, the true cdm images lie nearest to the no_sub class mean in feature space. To the networks they look like smooth lenses, which explains the collapse of D-115 rule 5 (C018). For both ResNet units, the relative Mahalanobis score ranks the models' errors on these rungs far better than the softmax confidence does, which ranks them worse than chance. The images sit near the no_sub cluster but are less familiar than R0 images. For vit_tiny this feature signal is weak.
  2. **Shift detection:** the relative Mahalanobis score separates most rungs' images from R0's well (shift AUROC per model and rung in the file). On F5/F6 it is low, partly because only the cdm third of those rungs differs from R0.
  3. **Instrument rungs:** after the per-image min-max scaling the models use, F7/R4 images have a darker background and brighter extremes than R0 images (pixel medians and 99th percentiles in the file). The instrument rungs' higher S/N changes the images' contrast as the models see it. This is a candidate explanation for the collapse there (high S/N, yet confidently wrong): a preprocessing mismatch, not harder physics. A stage-2 control rung tests it.
- **Consequences for the stage-2 draft (`docs/preregistration_v2_draft.md`; §8 must list them as choices informed by development results):**
  - M1 (feature-gated abstention) is the most promising post-hoc method, especially for the ResNets.
  - The control rungs (R0 resampled through the Euclid grid; an instrument rung with R0-matched S/N or contrast) stay.
  - M5's domain randomisation should include the contrast/S/N axis, i.e. draw the source brightness.
  - K2 (pyHalo separability) stays essential.
- **Not yet done:** fix 4's domain separation as |AUC - 0.5| (D-127 item 6), which needs the unfrozen fix-4 models on non-sealed data only.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** looking inside the networks shows that realistic dark-matter images look to them like images without dark matter, so their own confidence can never warn about them. A simple "how unfamiliar is this image?" measure on the network's internal features does pick them out, at least for the ResNets. That makes "abstain when unfamiliar" a strong candidate repair for stage 2. The telescope-style images fail for a different, more mundane reason: after the standard brightness scaling they look much more contrasty than the training images.

### D-131 | 2026-11-24 | P6 | Fix 4 domain-separation probe (post hoc, non-sealed data)
- `scripts/p6_dann_probe.py` (D-127 item 6) runs on the final R0 validation split and the DANN target's held-out diagnostic images only; no sealed set and no target label is read. The fix-4 models are checked against the hashes their run recorded; they are not yet frozen, which A5 allows because no sealed set is involved. It reports:
  - for each DANN seed, the domain head's AUROC and |AUC - 0.5|;
  - for each DANN seed and, for comparison, each original frozen resnet18_pt with the same seed, the 5-fold cross-validated AUROC of a fresh logistic probe on the penultimate features.

  Together these show how much DANN reduced the domain information in the features, compared with no adaptation.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** this checks fairly whether the domain-adaptation repair really made clean and realistic images look alike inside the network. A fresh simple detector tries to tell them apart, in both the repaired and the original networks.

### D-132 | 2026-11-24 | P6 | Reading of the DANN probe (post hoc)
- **File:** `results/p6/dann_probe_v1.json` (clean, from ee6fa56).
- **Reading:** the kept domain head of every DANN seed is close to chance at telling the target from the source. But a fresh linear probe on the same penultimate features separates them essentially perfectly, as it does for the original, unadapted models with the same seeds. DANN fooled its own adversary without removing the domain information from the features. Fix 4's adaptation is therefore expected to be weak. Its sealed evaluation (after `fixes-frozen-v1`) still runs exactly as registered. The paper states this probe result beside it, labelled post hoc. Correction to D-125's diagnostic wording, beyond D-126: "domain separation falls" holds only for the domain head, not for the features.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the repair's own built-in checker can no longer tell clean from realistic images. But a new, simple checker tells them apart perfectly, just as it can in the unrepaired networks. The repair hid the difference from one particular checker instead of removing it.

### D-133 | 2026-11-24 | P6 | Independent review of the stage-2 draft; draft v0.2
- **Review of draft v0.1** (independent reviewer, report in this session; its main points are recorded here). The design is sound: a declared development set, a fresh sealed ladder, and an honest list of development-informed choices. But it was not taggable:
  1. M3's formula was wrong: softplus(0) = ln 2, so it would have set T = 4 T_val at R0.
  2. The bar "Brier below 2/3" is nearly trivial on F5/F6, where only one class changes, and on collapsed rungs.
  3. About a dozen settings were open, each a forking path.
  4. "Without hurting R0" needs a non-inferiority margin.
  5. Multiplicity across methods was ignored.
  6. A 5-seed bootstrap gives few distinct multisets and biased ensembles.
  7. The abstention comparison at "the same coverage" was ambiguous.
  8. Contrast randomisation makes F7/R4a contrast-covered for M5, and "contrast alone" cannot be attributed.
  9. No power analysis, no novel shift, no order of events for the stage-2 models.
- **Draft v0.2** (`docs/preregistration_v2_draft.md`) takes up every must-fix and most should-fixes:
  - **Corrected M3:** a max(0, ln) guard, per member, reported descriptively because it has no unseen-shift evidence.
  - **Metrics:** worst-class Brier is primary, with a "fixes" bar of 0.60 (Brier skill 0.10) and a "helps" bar of significance plus a 4-of-5 seed rule; an R0 non-inferiority rule; per-family verdicts with fixed outcome labels; a head-to-head M5 vs the best post-hoc method chosen on the development set.
  - **Statistics:** M1 is judged by AUGRC against softmax, entropy and mutual information; Holm at 0.05/3 per method group with B = 20,000; galaxy-clustered resampling on F4/R4.
  - **Settings fixed:** every setting of M1, M2, M5, K1 and K2; K2's three-way reading.
  - **Data and checks:** a novel family N (lumpy source; combined blur and noise); defined control rungs C1 (resampling) and C2 (contrast); M5's source-amplitude range defined by the contrast it produces.
  - **Order and budget:** the order of events with `models-frozen-v2`; a power file and development results before the tag; a GPU cut rule.
- **Still open before the tag:** the stage-2 code (M1, M2, M4 and M3 implementations; extended conditions for the source amplitude; the v2 seal API; power and design scripts), the registry entries, the renders and their hashes, and a second review of the final draft.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** a tough reviewer found real holes in the first draft of the stage-2 plan: one wrong formula, a pass mark that was too easy, and many settings that could have been tuned later. All of these are now pinned down before anything runs, so whatever stage 2 finds will be hard to argue with.

### D-134 | 2026-11-24 | P6 | Stage-2 code, part 1: per-image source brightness; the stage-2 library
- **`lenser.sim.deeplense_like.CONDITION_KEYS`** gains `source_amp`, appended last. A rule without it draws no extra random numbers, so stage-1 fix 3's registered draws are unchanged: its recorded augmented hashes still reproduce in `tests/test_p6_fix3.py`, and the new test is in `tests/test_fix_data.py`. The fix-3 job is in any case pinned to 8e7a8db.
- **`lenser.stage2`** (tests `tests/test_stage2.py`):
  - worst-class Brier;
  - M4 (calibrate then pool);
  - M3's corrected guarded temperature and its fit;
  - M1's relative Mahalanobis, rank averaging over members, the coverage threshold and selective risk;
  - M2, an in-repo last-layer Laplace: full GGN, isotropic prior, probit predictive, prior chosen on a grid by validation NLL. It is tested against a finite-difference Hessian of the cross-entropy and against the MAP limit, so no new dependency is needed.
- **A property to state in the plan:** the relative Mahalanobis score flags points that are unfamiliar to every class but typical of the data overall, such as images "between" classes. A point far out in every direction is far from the background too, and the subtraction cancels much of its score. This is the score's design (Ren et al., a lead), and the development results (D-130) show it flags the realistic-CDM errors for the ResNets. The plain class Mahalanobis distance is added to the plan as a descriptive comparator, with no test.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the simulator can now vary the source galaxy's brightness per image, without changing any image the earlier repair was registered with. The four no-retraining repairs and the main stage-2 score are written and checked against answers known in advance.

### D-135 | 2026-11-24 | P6 | Stage-2 code, part 2: data splits, the v2 ladder config, control rungs, design script
- **Registry** (`configs/split_registry.yaml`, appended; validated by `check_registry`): stage-2 base seed 20261301, with
  - M5 train/val (splits 0, 1);
  - the fresh val_shift (3);
  - the design split (5);
  - K1 train/val per family (10-14, 20-24);
  - K2 train/val/test (15, 25, 26);
  - the v2 ladder (4; R0 a plain test split, every other rung a pairing of it);
  - its timing split (6).

  Registered before any stage-2 image exists.
- **`configs/p6_ladder_v2.yaml`:**
  - the 21 v1 rung definitions unchanged, except that the real galaxies come from COSMOS bucket 8;
  - the novel family N1 (lumpy source, `source_knots: 4`) and N2 (psf 0.3", rms 0.03);
  - the control rung C1 (resampling only);
  - C2, added only after its noise rms is computed by the design script.
- **Control rungs** (`lenser.ladder`, optional key `control`; tests `tests/test_ladder_controls.py`). Applied on the R0 grid:
  - `resample_via_pix_scale` resamples each image onto a grid of that pixel scale and back, isolating the resampling step of the instrument rungs. This is simpler than the draft's "R0 rendered on the Euclid grid", which would also change the per-pixel flux and noise; the draft is updated.
  - `extra_noise_rms` adds Gaussian noise from the image's own new `control_noise` stream, appended to the stream list, so no existing stream changes.

  Without the key the v1 path is unchanged. Re-rendered v1 images of R0, F7_euclid_vis and R4a reproduce their sealed hashes.
- **`scripts/p6_stage2_design.py`:** on design split 5 only, it computes:
  - M5's upper source amplitude `a_hi`: where the contrast statistic is half its F7_hst_f160w value;
  - C2's extra noise rms: where F7_euclid_vis's contrast statistic equals R0's.

  Both are found by bisection. The draft defined `a_hi` from the v1 development pixel statistics. It is now computed on design images rendered the same way, which keeps it self-contained; the draft is updated.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the fresh test sets and training sets are now booked under a new random seed, so they cannot overlap anything used before. The two control tests are simple image operations that separate "the image was resampled" from "the image looks more contrasty". A small design script fixes their settings on practice images, never on test images.

### D-136 | 2026-11-24 | P6 | Stage-2 design numbers and the machine-form config
- **`results/p6/stage2_design_v1.json`** (clean, design split 5 only). The first run's C2 bracket was too narrow, because the images are in counts and F7 images peak near 10^3-10^4; the bracket was fixed and committed before the recorded run. It gives:
  - M5's upper source amplitude `a_hi`;
  - C2's extra noise rms.

  Both are now in the configs, and tests check that they equal the file.
- **`configs/p6_stage2_v1.yaml`:** every setting of the plan in machine form:
  - the data of M5, val_shift, K1 and K2, with their registered splits;
  - the settings of M1-M4;
  - metrics, statistics and families;
  - the verdict thresholds and the GPU cut rule.

  `tests/test_stage2_config.py` ties it to the design results, the registry, the v2 ladder, the stage-1 conditions and the plan's numbers. It also checks that every Holm family can reject with 20,000 resamples, and that bucket 8 is used only by the v2 test rungs.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** every number the stage-2 plan needs is now written in one checked file, so nothing can be adjusted quietly later.

### D-137 | 2026-11-24 | P6 | Stage-2 data script; where each set is rendered
- `scripts/p6_stage2_data.py` (tests `tests/test_p6_stage2_data.py`) renders any registered stage-2 set and records every image's content hash. That record is committed before `prereg-v2`, and is what the GPU jobs check against.
  - **M5 sets** go through `lenser.data` with per-image conditions: the same path the GPU job re-renders through, tested equal to `generate_sim_split`. `iter_sim_split_blocks` gains an optional `conditions` argument (unchanged without it).
  - **The other sets** go through the ladder's render path.
  - **Hash-only runs** keep no images in memory or on disk.
- **Where:**
  - On the Mac, hash only: M5 train/val and K1 F1/F2/F3 train/val. They are cheap, and the GPU job re-renders them.
  - On the Mac, stored: the fresh val_shift (7 conditions), which M3 and M2's checks use locally.
  - Kaggle CPU sessions (no GPU quota), stored, attached to the GPU jobs: K1 F4 and R4a (real galaxies) and K2 (realistic CDM), which are slow to render.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** before any stage-2 training, a fingerprint of every training and validation image is written down and committed, so it can later be proven which images each model learned from. Cheap images are drawn on the Mac, slow ones on Kaggle's free CPU machines.

### D-138 | 2026-11-24 | P6 | Stage-2 code, part 3: seal checks, the methods script, Kaggle CPU render jobs
- **Hash records committed** (clean, from 7d6df90):
  - `results/p6/stage2_data_mac_hashes_v1.json`: M5 train/val and K1 F1/F2/F3 train/val, hash only;
  - `results/p6/stage2_data_val_shift_v1.json`: the fresh val_shift, stored locally.

  Every set is distinct within itself and from the others.
- **`lenser.seal`:** `require_stage2`, `open_sealed_set_stage2` and `stage2_model_path`. No v2 set opens unless:
  - the stage-1 chain holds;
  - `prereg-v2` sits strictly after `models-frozen-v1`;
  - `models-frozen-v2` sits strictly after `prereg-v2`, and both are ancestors of HEAD;
  - every model of both manifests is on disk as recorded;
  - the set's SEAL.json matches its copy at `prereg-v2`.

  So even the post-hoc methods on stage-1 models wait until every stage-2 model is frozen (plan §6). `.gitignore` admits `models/FROZEN_MANIFEST_v2.json`. Tests are in `tests/test_seal.py`.
- **`scripts/p6_stage2_methods.py`:** M0, M1, M2 and M4 with the config's settings, from the frozen models' features and logits:
  - M1's Gaussians and M2's curvature on the final R0 training split;
  - references, priors and member temperatures on R0 validation;
  - M1's threshold at the 80% quantile of the ENSEMBLE score (mean of member ranks) on R0 validation.

  `--stage dev` runs on the v1 development ladder through the stage-1 seal checks; `--stage confirm` runs on v2 through the stage-2 checks. Tests are in `tests/test_p6_stage2_methods.py`.
- **Kaggle CPU jobs** (no GPU quota):
  - `kaggle/jobs/p6_stage2_render` with launchers `_k1` (K1 F4 and R4a, real galaxies) and `_k2` (realistic CDM): stored sets plus their hash records;
  - `kaggle/jobs/p6_ladder_v2_rungs` with launchers `p6_ladder_v2_gen_a` (cheap rungs) and `_gen_b` (pyHalo rungs): the v2 ladder, generated and sealed as v1 was.

  Tests check the guards and that every rung and every slow set is covered exactly once.
- **In plain words (drafted 2026-11-24 at Srijeet's request, not his own words):** the lock for the fresh test sets is built. No method, old or new, can open them until both the new plan and all new models are locked. The slow images are handed to Kaggle's free CPU machines, and the script that measures the no-retraining repairs is ready for a dry run on the old test sets.

### D-139 | 2026-11-28 | P6 | Kaggle GPU quota reset; fix 3 launched; COSMOS on Kaggle for the K1 render
- **Srijeet (2026-11-28):** "Now my Kaggle GPU limit has been reset. Now continue with the work as we were doing." Stage-1 fix 3 was pushed at once, unchanged: kernel `lenser-p6-fix3-aug-v1-s1`, pinned 8e7a8db as registered (D-120, D-125).
- **The K1 render failed** because the COSMOS catalogue was only on the Mac. The 23.5 sample is now the private Kaggle dataset `srijeetbanerjee/lenser-cosmos-23-5` (CC-BY-4.0, recorded in `docs/data_cards.md`). `kaggle/jobs/p6_stage2_render/job.py` links it where the simulator expects it, after checking every file against `data/manifests/cosmos_23.5.sha256` (test in `tests/test_p6_stage2_methods.py`).
- **The v2 ladder's real-galaxy rungs** were rendered and sealed on the Mac, as in v1: F4_cosmos_twin, F4_cosmos and R4a are committed (1fdedec); R4b resumes.
- **`AGENTS.md`** (untracked, dated 27 Nov) is a copy of the working rules for another assistant tool. It was not made in this session and is left untouched and uncommitted.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** with the free GPU hours back, the last registered stage-1 repair started training straight away, exactly as locked. The real-galaxy catalogue is now on Kaggle too, checked file by file, so the remaining slow images can be drawn there.

### D-140 | 2026-11-28 | P6 | Stage-2 GPU jobs; slow renders on the Mac; a frozen run clone
- **Kaggle CPU is too slow for the slow sets.** K2 (realistic CDM) ran into the 12-hour session limit, and it had saved its partial blocks in a folder Kaggle discards, so nothing was kept. On these renders Kaggle's 4 virtual CPUs are several times slower than the Mac's cores.
- **Decision:** K2 and the K1 real-galaxy sets (F4, R4a) are rendered and stored on the Mac, then uploaded as private datasets for the GPU jobs. The K1 Kaggle CPU kernel (v2) may finish or time out; it is not used. The Mac queue runs from the frozen clone `~/Desktop/Lenser_runs` (D-093) at 1586efd. The clone's v1 sealed data are hard links of the main copies, its tracked SEAL.json files are real files, and all 21 v1 seals verify inside it. Coding therefore continues in the main folder without touching the runs. The queue order is K2, then K1-real, then the §9 dev run.
- **The v2 ladder:** R4b resumed and sealed on the Mac (clean); all 4 real-galaxy rungs are committed. The cheap rungs come from the gen_a and gen_b outputs, which are being downloaded.
- **GPU training code** (tests `tests/test_stage2_jobs.py`):
  - `lenser.baselines.prepare_npz` trains from a stored set only if the file's SHA-256 and every image hash equal its committed record, the record is clean, and the splits are disjoint. `_recorded_splits` also reads stage-2 records (key `sets`).
  - Configs: `configs/p6_m5_v1.yaml` (re-rendered, conditions as the plan), `p6_k1_F1/F2/F3_v1.yaml` (re-rendered), `p6_k1_F4/R4a_v1.yaml` and `p6_k2_v1.yaml` (stored sets). All use the final resnet18_pt recipe, with the plan's seeds.
  - Jobs `kaggle/jobs/p6_m5_v1`, `p6_k1_v1` (all five K1 families in one session) and `p6_k2_v1`, with launchers `_s1` that refuse unless `prereg-v2` exists and the pinned commit descends from it.
  - The first re-rendered images of M5 and of K1 F1/F2/F3 reproduce the Mac-recorded hashes (test).
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** Kaggle's free CPUs turned out too slow for the realistic dark-matter images, so the Mac draws them in a separate frozen copy of the project. The training jobs for stage 2 are written and checked, and they physically refuse to start before the stage-2 plan is locked.

### D-141 | 2026-11-28 | P6 | Stage-2 statistics code; the methods script stores galaxy ids and handles M5/M6
- **`lenser.stage2_stats`** (tests `tests/test_stage2_stats.py`):
  - paired bootstrap over images, stratified by true class, with optional resampling of whole source-galaxy clusters (built once per test);
  - the two-sided doubled-tail p-value of stage 1;
  - Holm;
  - worst-class-Brier and AUGRC changes;
  - the 4-of-5 seed rule;
  - the per-row label (fixes / helps / harms / no detectable effect), the per-family majority rule and R0 non-inferiority.
- **`scripts/p6_stage2_stats.py`** (end-to-end toy test `tests/test_p6_stage2_stats.py`) runs the registered families (M1, M2, M4; with M5: M5, M6) on every shifted rung present, the control family on v2, R0 non-inferiority and the verdicts. `--n-boot` is allowed only for development runs; the confirm run refuses it.
  - Two details fixed here, before any stage-2 result: the "fixes" bound is one-sided at the family-wide level alpha/m (conservative). M1 and M6, which do not change probabilities, are judged on AUGRC and on the plan's selective-risk criterion, and have no R0 Brier test.
  - Timing check: 20,000 resamples take about 5 s per Brier test, about 20 s with galaxy clusters and about 45 s per AUGRC test, so the whole analysis runs in about an hour on the Mac.
- **`scripts/p6_stage2_methods.py`**: stores each image's source-galaxy id on the real-galaxy rungs (for the clustered bootstrap). `--models m5` (confirm stage only) gives M5's probabilities and M6's scores, with Gaussians on M5's own training split. Both splits are re-rendered and hash-checked; a test checks that a mismatched split is refused. The §9 dev run will use this version (the earlier queue was stopped before reaching it; the K2 render continued untouched).
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** the code that will decide whether each stage-2 repair "fixes", "helps", "harms" or "does nothing" is written and tested before any stage-2 result exists, so the yardstick cannot be bent afterwards.

### D-142 | 2026-11-28 | P6 | v2 ladder status; the stage-2 leakage check
- **v2 ladder:** 22 of 25 rungs are generated, sealed and committed, and every seal verifies. 18 come from Kaggle CPU (0897d0f) and 4 real-galaxy rungs from the Mac. gen_b ran out of its 12-hour session after F5_pyhalo_0.025 and 0.05. F5_pyhalo_0.1, F6_los_0.5 and F6_los_1 are rendered on the Mac in the frozen clone; partial Kaggle blocks are not mixed in, because their stamps record another environment.
- **`scripts/p6_stage2_leakage.py`:** before the tag, content hashes of every stage-1 and stage-2 set must be pairwise disjoint between groups. The groups:
  - the final train and val splits, merged with fix 3's augmented re-renders of the same lenses (identical images there are by design);
  - the fix data;
  - the v1 ladder;
  - M5 train and val, the fresh val_shift, K1 per family and split, K2 train, val and test;
  - the v2 ladder.

  Real-galaxy ids must keep the v2 test pool (bucket 8) away from every training or validation set and from the v1 test pool, and keep the v1 test pool away from every training set. It reads the committed records and the verified sealed sidecars. It runs once the K2 and K1-real records exist.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** 22 of the 25 fresh test sets are drawn and sealed; the last three, all with realistic dark matter, are being drawn on the Mac. A final check will prove that no stage-2 image or real galaxy was used anywhere else before the plan is locked.

### D-143 | 2026-11-28 | P6 | Stage-2 checks K1 and K2: analysis code
- `scripts/p6_stage2_checks.py` (tests in `tests/test_p6_stage2_stats.py`) runs only after `models-frozen-v2`, through `require_stage2`, `stage2_model_path` and `open_sealed_set_stage2`.
  - **K2:** the 3 K2 models on the registered fresh K2 test split (stored; file and image hashes checked against the committed record). It reports the AUROC of pooled p(cdm) for cdm vs no_sub, with a seed-and-image bootstrap interval (20,000 resamples), read with the registered three-way rule.
  - **K1:** each family's model on that family's most severe v2 rung (worst-class Brier, Brier and accuracy), beside M0 resnet18_pt. Descriptive.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** the code that answers "could any network of this kind see realistic dark matter at all?" and "how well does a network do when it has seen the shift?" is written and tested now, before any of those networks exists.

### D-144 | 2026-11-28 | P6 | Stage-2 power analysis code
- `scripts/p6_power_v2.py` (test in `tests/test_p6_stage2_stats.py`) computes, from the development statistics (the stats script on the v1 development outputs), each registered test's minimal detectable change at 80% power and its Holm level, with Bonferroni as the worst case of Holm. It also reports the spread of the member-level changes. The output `results/p6/power_v2.json` must be committed before the tag (plan §6).
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** before locking the plan we write down how big an improvement the tests are able to see, so a "no detectable effect" can later be read correctly: either there is no effect, or it is smaller than this.

### D-145 | 2026-11-28 | P6 | The last three v2 rungs on parallel Kaggle CPU sessions
- On the Mac, the realistic-CDM renders take about 3 s per image, so the queue would run for about 13 more hours. The three unfinished v2 rungs (F5_pyhalo_0.1, F6_los_0.5, F6_los_1) therefore run on three parallel Kaggle CPU sessions instead, one rung each: `kaggle/jobs/p6_ladder_v2_gen_c`, `_d` and `_e`. They use the same job, the same pinned commit (0897d0f) and the same environment as the other Kaggle-rendered rungs.
- The ladder job writes its blocks into the kept output folder, so a session that runs out of time can be resumed by attaching its output. The Mac queue keeps K2, K1-real and the dev run.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** the last three fresh test sets are drawn on three free Kaggle machines at the same time, so the Mac only has to finish the training images and the dry run.

### D-146 | 2026-11-28 | P6 | The head-to-head and H-M5c are coded before the tag; the stage-2 freeze; fix-3 sealed evaluation waits for prereg-v2
- **Gap found while preparing the tag:** the plan (§4, §5) names two comparisons that had no code. One is the head-to-head: M5 against the better of M2 and M4 on the development set. The other is H-M5c: M5 against the stage-1 fix-3 ensemble on F7_euclid_vis and R4a. Both are now implemented and tested (`tests/test_p6_stage2_h2h.py`) BEFORE `prereg-v2`, so they are part of the locked plan, not added after results.
- **Settings:** `configs/p6_stage2_tests_v1.yaml`. It is a separate file because `configs/p6_stage2_v1.yaml` already has committed results that used it, and a config with committed results is never edited.
  - Head-to-head: the candidates and their probability arrays; resnet18_pt; an exact tie goes to M4, the simpler method; Holm at 0.05/3 (plan §4).
  - H-M5c: its two rungs; Holm at 0.05 over its 2 tests; the fix bound at 0.05/2; supported only if both rungs are labelled "fixes".
- **Code:**
  - `scripts/p6_stage2_stats.py`: every run records `head_to_head_pick` (the mean worst-class Brier of M2 and M4 on resnet18_pt over the shifted rungs, and the lower one). The DEVELOPMENT run's pick is the registered one. With M5, the confirm run requires `--pick <development statistics file>` (clean, stage dev) and `--fix3 <fix-3 methods file>`. It adds the H2H and H-M5c families and refuses M5 or fix-3 files whose label order differs from the stage-1 file's.
  - `scripts/p6_stage2_methods.py --models fix3` (confirm stage only): the five fix-3 models, loaded only through `lenser.seal.stage2_model_path`, give softmax probabilities on the H-M5c rungs of the sealed v2 ladder. The development path is unchanged; a dry run of it on 2 v1 rungs with one seed per unit ran end to end, its re-rendered images matched their recorded hashes, and its throwaway outputs were deleted.
  - `scripts/p6_freeze_v2.py` writes `models/FROZEN_MANIFEST_v2.json`. Every stage-2 run must be clean, come from its registered config, be complete, and be trained from a commit that descends from `prereg-v2`. Every weights file must carry its recorded hash. The five fix-3 models are added from `models/FIXES_MANIFEST.json` at `fixes-frozen-v1` (re-hashed). `--cut` applies the registered GPU cut rule and is recorded in the manifest.
- **Order (binding; plan §8 item 9):** fix 3 is frozen (`FIXES_MANIFEST.json`, then `fixes-frozen-v1`) as soon as it finishes. But no fix-3 or fix-4 model is shown any sealed set, v1 or v2, before `prereg-v2` exists. This keeps the promise that none of their sealed results can inform the stage-2 plan. Their v1 evaluation (`p6_predict_fixes.py`, S5) then runs as A5 registered.
- **Early leakage check:** a dry run of `scripts/p6_stage2_leakage.py` on the records that exist today (all but K2 and K1-real) passes. That is 15 groups pairwise disjoint by content hash, and the v2 test galaxies are disjoint from every training and validation set and from the v1 test galaxies. The registered run happens once all records are committed.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** two comparisons promised in the stage-2 plan were not yet in the code. They are added now, before the plan is locked, so they count as planned. The step that locks the new models is written too. Fix 3 will be locked as soon as it finishes, but it will not see any test images until the stage-2 plan is locked, so its results cannot influence that plan.

### D-147 | 2026-11-28 | P6 | Fix 3 trained; fixes 3 and 4 frozen
- `lenser-p6-fix3-aug-v1-s1` (Kaggle GPU, pinned 8e7a8db) COMPLETE at about 15:38 IST, all 5 seeds of resnet18_pt. Its results file is clean and from the registered config: `results/kaggle/p6_fix3_aug_v1/v1/results.json`. The weights are in `models/p6_fix3/models/` (gitignored).
- `scripts/p6_freeze_fixes.py` verified all 8 fix model files (5 fix-3, 3 fix-4) against the hashes their training runs recorded. It then wrote `models/FIXES_MANIFEST.json`, committed here. The tag `fixes-frozen-v1` goes on a LATER commit and is pushed at once (A5).
- As D-146 binds, no fix-3 or fix-4 model is shown any sealed set before `prereg-v2` exists. Nothing from the fix-3 run has been read beyond what the freeze checks (completeness, cleanliness, hashes).
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** the last stage-1 repair has finished training and both retrained repairs are now locked by fingerprint. They will sit untested until the stage-2 plan is locked.

### D-148 | 2026-11-28 | P6 | Second independent review of the stage-2 plan; every blocking item resolved before the tag
- **Review** (`docs/audits/P6_prereg_v2_review.md`, independent reviewer given only the repo, the goal and a checklist; no v2 image or stage-2 model was used). The order-of-events gate was sound, but 11 items blocked the tag. They are resolved as follows, all before `prereg-v2` and none informed by a v2 image:
  1. **N2 was not unseen for M5:** its psf and noise lie inside M5's (and fix 3's) randomised ranges. For M5 and M6 the unseen family N is now N1 only; N2 is reported with the covered rungs (`m5_family_rungs` in `configs/p6_stage2_tests_v1.yaml`). The plan's sentence about N2 is corrected.
  2. **AUGRC ties:** where every image of a rung ranks above every reference image (shift AUROC 1.0 on several development rungs), M1's ensemble score is constant and the stable sort would have ordered images by class. Ties are now resolved by their exact expectation over random orders (`lenser.stage2_stats.augrc_tied`), for M1, M6 and the softmax comparator. The registered score itself is unchanged, so the development run in progress stays valid; a non-saturating score goes to `docs/later.md`.
  3. **M1/M6 "fixes":** now needs a realised coverage of at least 0.10 and a one-sided bootstrap bound (family-wide level) on the selective-risk gap below -0.05, not a point estimate.
  4. **Missing decision rules, now registered and coded:** "which kind" from the head-to-head; the control-family reading (2 of 3 architectures, Holm-significant, stated direction); M0's replication of C022 (overall Brier at or above 2/3 on a strict majority of the 20 stage-1-defined rungs, on every architecture).
  5. **Promised but not implemented:** M3 and several secondary metrics are dropped (`docs/later.md`). Kept and coded as descriptive: overall Brier, worst-class Brier, exact NLL, accuracy, confident-error rate, 15-bin equal-mass ECE, member collapse.
  6. **M6:** its reference and threshold are M5's randomised validation split, stated; it inherits M5's R0 result.
  7. **Wrong copies:** `scripts/p6_freeze_v2.py` now compares each run's config with the copy at `prereg-v2`. At the confirm stage `scripts/p6_stage2_stats.py` requires the `--pick` file to be committed at `prereg-v2` with the same bytes, and the methods file to be on `configs/p6_ladder_v2.yaml`.
  8. **Plan file:** final at `docs/preregistration_v2.md`; `docs/preregistration_v2_draft.md` is now a pointer, so the never-edit config's `plan:` key still leads to it.
  9. **§8 completeness:** items 10-17 added (the 0.60 bar, the R0 margins, the relative score, M2/M5 and the covered/unseen split, the pick, N2 and M1's settings, D-135's design changes, this decision's rules).
  10. **Design split 5:** not hash-recorded (it trains and tests nothing, its images were not stored, and the registry makes it seed-disjoint); the plan now says so instead of promising a check.
  11. **Preconditions:** the last v2 rung, the leakage, development, statistics, power and GPU-projection files are committed before the tag (§6).
- **Also fixed (should-fix list):**
  - `scripts/p6_predict_fixes.py` refuses until `prereg-v2` exists, so plan §8 item 9 is enforced in code.
  - Statistics:
    - 5 members are required in each arm;
    - a cluster rung without galaxy ids is refused;
    - lens ids are compared (`--models fix3` now stores them);
    - bootstrap draws are generated one at a time (memory).
  - The GPU cut is staged (K1 first, then K2; `--cut k1|k1+k2`), and `scripts/p6_stage2_checks.py` follows the recorded level, with K2 reported "inconclusive" at 1 seed.
  - The stage-2 GPU projection comes from a script (`scripts/p6_gpu_estimate_v2.py`), not typed numbers.
  - Wording: the family sizes are 66 and 22; the R0 bound is one-sided; the Mahalanobis distances are squared; the Laplace implementation is named; M4 re-fits its temperatures; the clusters are resampled within each class; a 2-rung family needs both rungs.
  - Tests: `tests/test_p6_stage2_review.py`; updated `tests/test_p6_stage2_h2h.py`.
- **Not changed:** the K2 test set stays an unsealed file (hash-committed, never uploaded, read only behind `require_stage2`); this is stated in the plan.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** a second outside check of the stage-2 plan found weak spots before it was locked:
  - one "new" test the retrained model had actually practised on;
  - a scoring tie that would have sorted images by class instead of by the method;
  - a pass mark that was too easy;
  - several promises with no code behind them.

  Each is now either fixed and tested or openly dropped, so the locked plan says exactly what the code will do.

### D-149 | 2026-11-28 | P6 | The development run failed at its last step (NaN); fixed and re-run
- `scripts/p6_stage2_methods.py --stage dev` (Mac clone at ac4dd4b) computed every rung, then failed while writing its results file. On rungs where every image ranks above every R0-validation image, M1 answers nothing at the 80% threshold, and `lenser.stage2.selective_risk` returned NaN, which `write_results` refuses. No results file was written, and no number from the run was read.
- **Fix:** with nothing answered, the selective risk is now None (undefined), not NaN. The methods file's descriptive AUGRC values now use the tie rule of D-148 (`augrc_tied`), the same as the statistics. Tests: `tests/test_stage2.py`, and `tests/test_p6_stage2_methods.py` (a rung where every image is refused must give valid JSON).
- The registered method settings are unchanged. The development run is repeated from the commit with this fix.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** on some practice exams the abstention method refused every image, and "error rate among answered images" became 0/0. That crashed the file writer at the very end. It now records "no answer", and the run is repeated.

### D-150 | 2026-11-28 | P6 | Pre-flight of every remaining stage-2 step before the long runs
- **Why:** D-149 lost a 4-hour run at its final write. Each remaining step was therefore run end to end on real-sized data before it is run for real. All of these were scratch runs whose outputs are not results.
- **Statistics and power:** `scripts/p6_stage2_stats.py` and `scripts/p6_power_v2.py` were run on the per-member arrays that the failed development run left on disk (scratch output only). This found two more write-time failures:
  1. M1's bound was NaN when no resample answered any image. It is now None, with the number of answering resamples recorded.
  2. The run changed its config dict after the provenance had hashed it, so `write_results` would have refused the file. `run` now works on a copy.

  New test `tests/test_p6_stage2_review.py::test_stats_and_power_main_write_their_files_end_to_end` runs both entry points through the writer, on a toy set with a fully refused rung.
- **K1 and K2 GPU path:** `lenser.baselines.prepare_npz` was run on the real stored files (`k2_train/val`, `k1_F4_train/val`, `k1_R4a_train/val`). The file hashes and image hashes match the committed records. One epoch of `run_one` on 120 images trained on the Mac CPU.
- **M5 and the simulated K1 families:** already pre-checked by the job itself (2 images per class re-rendered against the recorded hashes before any rendering) and by `tests/test_stage2_jobs.py`. Stage-1 fix 3 used the same check on Kaggle and matched the Mac's hashes.
- **Development statistics at the registered B = 20,000, not 2,000.** At B = 2,000 the smallest attainable p is about 1e-3, above every Holm step for 60 tests (about 2.8e-4). So a development run at 2,000 could label nothing, and its labels would be uninformative. The head-to-head pick and the power file do not depend on this.
- **In plain words (drafted 2026-11-28 at Srijeet's request, not his own words):** before each remaining long step, a quick rehearsal was run on real-sized data. It caught two more bugs that would have crashed at the very end, and confirmed that the uploaded training files load and train correctly.

### D-151 | 2026-11-29 | P6 | Re-check of the stage-2 plan: two blocking items fixed; minimum effect for the labels; GPU approval
- **Re-check** (`docs/audits/P6_prereg_v2_recheck.md`, independent reviewer). All 11 blocking items of the first review are resolved in code and plan. The §6 preconditions pass, and the reviewer recomputed the head-to-head pick independently and got the same answer. Two new blocking items:
  1. **Plan §9 said B = 2,000** for the development statistics; they used 20,000 (D-150). Corrected.
  2. **The confirm-ladder guard checked only the stage-1 methods file.** Now `scripts/p6_stage2_stats.py` also refuses an M5 or fix-3 file that is not on `configs/p6_ladder_v2.yaml` (or not of the same stage). `scripts/p6_stage2_methods.py` refuses the confirm stage on any ladder other than v2, and the development stage on any ladder other than v1. Tests: `tests/test_p6_stage2_review.py`, `tests/test_p6_stage2_h2h.py`.
- **Minimum effect (taken from the re-check's suggestions, chosen after seeing the development statistics; plan §5, §8 item 18):** on the development set M2 and M4 passed the significance test on almost every rung, some with changes near 1e-5, because every image moves the same way. So a Holm-significant change that passes the seed rule is labelled **"negligible change"**, not helps, fixes or harms, if it is smaller than:
  - 0.01 in worst-class Brier (the R0 non-inferiority margin, a change the plan already treats as negligible);
  - for M1/M6, 10% of the comparator's AUGRC on the rung.

  Settings: `min_effect` in `configs/p6_stage2_tests_v1.yaml`. The development statistics are re-run with this rule as `results/p6/stage2_stats_dev_v2.json`, whose pick the confirm run reads. `stage2_stats_dev_v1.json` is kept; its pick is the same, because the pick depends only on means.
- **Also from the re-check:**
  - The plan states that it and the tests config win over the never-edit config's unused `m3` and `metrics.conformal` keys.
  - It states that the pick's development margin is tiny, so the pick says nothing about which post-hoc method is better.
  - It states that K2's 3 seeds give only 10 seed multisets.
  - It states that only `k2_train` and `k2_val` are uploaded (dataset `lenser-p6-stage2-k2` holds exactly these two files, listed 2026-11-28).
  - Not changed: `lenser.seal.open_sealed_set_for_fixes` keeps its stage-1 behaviour (its fixture tests have no `prereg-v2`); the guard is in `scripts/p6_predict_fixes.py`, the only caller.
- **GPU (rule 9):** the projection `results/p6/gpu_estimate_v2.json` (M5, K1 and K2; within one weekly quota) is approved by Srijeet's message of 2026-11-29: "Use Kaggle GPU, use whatever, use my CPU, anything you want". At most two sessions run at a time. If the quota forces a cut, the registered cut rule applies in its order.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the second check of the final plan found one wrong number in the text and one missing safety check, both fixed. A tiny but consistent improvement no longer counts as "helps": it must be at least as large as the change we already call negligible.

### D-152 | 2026-11-29 | P6 | K2 waits for the quota reset (no second account); README results generated by a script
- **GPU quota.** M5 and K1 finished and pass every freeze check (`results/kaggle/p6_m5_v1/v1/results.json`, `results/kaggle/p6_k1_v1/v1/*/results.json`). K2 started at 10:50 IST with little of the weekly Kaggle quota left, while another of Srijeet's notebooks used the same quota.
- **Second Kaggle account: not used.** Srijeet offered a second account. Kaggle's Terms of Use (version of 2025-06-22, read 2026-11-29) forbid having or operating more than one active account and allow a ban without notice. A ban could delete the account that holds every Lenser dataset and job. So K2 stays on the project account.
- **Rule for K2, fixed before any K2 output was seen:** whatever seeds K2 finishes in the running session are kept. Missing seeds are trained in a later session on the same account after the quota resets, with the earlier output attached; `lenser.baselines._restore` reuses a finished seed only if its stamp (config, commit, code state, data version) matches, so no seed is trained twice and no seed is picked. Waiting is not a cut: the registered cut rule (plan §7) applies only if the quota still cannot cover K2 after the reset.
- **README (`scripts/make_readme.py`).** The results section of `README.md` is generated between two markers from `results/p5/confirmatory_v1.json`, `results/p5/descriptive_v1.json` and `docs/claims.md`. It shows the 19 pre-registered stage-1 tests, two descriptive figures (`docs/generated/figures/p5_accuracy_by_rung.png`, `p5_confident_answers.png`), and the text of every claim whose audit is PASS; other claims are listed by ID only. `tests/test_readme.py` fails if the README section differs from what the files give. Stage-2 results enter only after the P6 audit.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the last GPU job waits for next week's free quota instead of using a second account, which Kaggle's rules forbid. The README now shows only checked results, and a test catches it if anyone edits those numbers by hand.

### D-153 | 2026-11-29 | P6 | Stage-2 models frozen (`models-frozen-v2`); no GPU cut
- K2 finished all 3 seeds in its first session (done 14:34 IST), so the D-152 resume rule was not needed and the registered cut rule (plan §7) was not applied: `models/FROZEN_MANIFEST_v2.json` records `gpu_cut_rule_applied: false`.
- `scripts/p6_freeze_v2.py --write` verified all 18 model files (M5 5 seeds, K1 five families 1 seed each, K2 3 seeds, the 5 fix-3 models as H-M5c's comparator): every run clean, from its registered config as committed at `prereg-v2`, complete, and trained at the `prereg-v2` commit. The manifest is committed in 98cc80c; the tag `models-frozen-v2` is placed on the next commit (this entry), strictly later, as plan §6 requires. Only after this tag may any method see a v2 image (`lenser.seal` refuses otherwise).
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** all the new models are trained and locked. From here on nothing about them can change; next they take the new exam once.

### D-154 | 2026-11-29 | P6 | Confirm statistics crashed at the write (numpy bool); writer fixed, statistics re-run
- The confirm run (D-153; started 14:44 IST, detached, at f6d5c50 = `models-frozen-v2`) finished the stage-1 methods, M5, fix-3 and the K1/K2 checks; all four files are clean at f6d5c50: `results/p6/stage2_confirm_v1.json`, `stage2_confirm_m5_v1.json`, `stage2_confirm_fix3_v1.json`, `stage2_checks_v1.json`.
- `scripts/p6_stage2_stats.py` computed for 57 minutes, then `json.dumps` refused a numpy boolean nested in the results ("Object of type bool is not JSON serializable"; numpy 2 names its type `bool`). Nothing was written and no statistic was printed (the log holds only the start lines and the traceback), so no result was seen.
- **Fix:** `lenser.results_io.write_results` now turns any numpy scalar into the same plain Python value (`_plain`); numpy NaN and arrays are still refused. This changes no number, only how a value is stored. Tests: `tests/test_results_io.py` (numpy bool, int and float nested four levels; NaN and arrays still refused).
- The statistics are re-run once, unchanged, from the commit with this fix (a descendant of `models-frozen-v2`), on the four clean files above, with the same arguments. This is a repair of a crash, not a change to the analysis, so nothing becomes post hoc.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the final scoring crashed while saving its answer, because of how one yes/no value was stored. Nothing was lost or seen; the saving step was fixed and the scoring is run again exactly as planned.

### D-155 | 2026-11-29 | P6 | POST HOC diagnosis of the stage-2 outcome; next round is a new stage, never on v2
- Srijeet asked (2026-11-29) not to stop at the negative result but to find why the models fail and fix it. The registered stage-2 results stand as they are (`results/p6/stage2_stats_confirm_v1.json`): no method meets the fix bar. Everything below is POST HOC and descriptive.
- `scripts/p6_diagnosis.py` writes `results/p6/diagnosis_v1.json` and `docs/generated/P6_diagnosis.md`: per v2 rung, M0, M5 and K1 side by side, with M5's registered training coverage. Readings:
  1. **The information is in the images.** K1 (a network trained on each family's hardest rung) is far above M0 on every K1 rung, and K2 separates realistic CDM from no substructure. So the stage-1 collapse is a training-coverage failure, not an information limit, on those rungs. Caveat: K2's lens is the benchmark's fixed lens, which a network can exploit; F3 shows that shortcut breaks once the lens varies.
  2. **M5 works where its training covered the shift**: on the covered families it is labelled fixes or helps on every rung, and the share of its errors made confidently falls to near zero there. Its registered "yes" needed fixes on the families it never saw (F4, F5, F6, R4b, N1), and it got only "helps" there.
  3. **What M5's training lacked** maps onto the remaining failures: real and lumpy galaxy sources (F4, N1, R4a/b), realistic CDM subhalo populations (F5), line-of-sight halos (F6), instrument pixel grids (F7, R4; control C1 shows the Euclid resampling alone raises the error).
  4. **Why M5 lost clean accuracy**: each of three conditions was kept at its R0 value with probability 0.25, independently, so almost no training image was R0-like, and conditions were drawn jointly at their extremes. The network also had no access to the observing conditions, which a survey knows.
- **Rule for any next round (stage 3):** the v2 sealed sets are spent and are used from now on only as development data. A new method may be tuned on v1/v2 and design data, then frozen, pre-registered (`prereg-v3`) and evaluated ONCE on a fresh sealed v3 ladder rendered with new seeds and held-out source galaxies; at least one realism family is held out of training so the test measures generalisation, not training on the test distribution. The plan is written after the literature research (D-156) and needs Srijeet's approval, plus GPU-hour approval (rule 9), before any training.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the networks fail because they were never shown these kinds of images, not because the images lack the information. The retrained model already became honest on the conditions it was shown; it was not shown real galaxies, realistic dark matter or real telescopes. The next round adds those, and is judged once on brand-new sealed tests.

### D-156 | 2026-11-29 | P6 | Corrections after the P6 audit (3 FAIL, 3 UNCLEAR)
- **Audit:** `docs/audits/P6_audit.md` (independent reviewer sub-agent): 44 PASS, 3 FAIL, 3 UNCLEAR. Every stage-2 point estimate, Holm decision, label, family verdict and registered verdict, K1, K2 and the stage-1 fix-3/4 S5 rows reproduce with the reviewer's own code; order, seal and leakage checks pass.
- **Correction to D-154 (FAIL 1.10; D-154 stays as written):** the crashed statistics run's log did print, before the traceback, the number of Holm-significant tests in each family. It printed no test-level value, label or verdict. The re-run uses name-derived seeds and the same inputs and arguments, and printed the same counts, so the repair is safe because the run is deterministic, not because nothing was seen.
- **README status (FAIL 6.4)** and **learning note (FAIL 6.5)** updated: models frozen and the confirm run done; M3 marked as dropped before the tag; M1 described by its rule (refuse images less familiar than 80% of clean validation images; the refused share depends on the exam); the "negligible change" label added; the fix-3 row points at `results/p6/s5_fix3_fix4_v1.json`.
- **C021 (UNCLEAR):** the F5 clause becomes "and on F5_pyhalo_0.1 for vit_tiny; unchanged or nearly so on the other F5 rows", and "slightly" becomes "small" (D-128 item 4 is corrected by this entry).
- **K1 galaxy overlap (UNCLEAR 4.4):** recorded in `docs/data_cards.md`; K1 stays descriptive, its test images use held-out galaxies (C025).
- **Reading rule for "no detectable effect" (UNCLEAR 5.3), written AFTER the results, so POST HOC:** the registered labels and verdicts are unchanged. In any text, a row that is Holm-significant for the pooled ensemble but fails the 4-of-5 seed rule is reported as "significant for the pooled ensemble but not consistent across seeds", with its effect size, never as "no difference". This applies to 13 rows, most importantly H-M5c on F7_euclid_vis, where M5 is worse than fix 3 (C028).
- **Claims:** C019, C020, C022 PASS; C021 and C028 await the re-check; C023-C027 PASS from the audit rows; C029 (diagnosis, D-155) not yet audited.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the checker confirmed every number. It found three places where the text was wrong or out of date and three that needed clearer wording; all are fixed and go back to the checker.

### D-157 | 2026-11-29 | P6 | Corrections to D-155 after the P6 re-check
- **Re-check:** `docs/audits/P6_recheck.md` (same independent reviewer): all six FAIL/UNCLEAR items of the P6 audit now PASS; C021, C024-C029 PASS; C023 needed a POST HOC label on its M1 sentence (added). D-155 stays as written; this entry corrects it.
- **Reading 2 corrected.** D-155's heading "M5 works where its training covered the shift" overclaims. Correct reading (post hoc, descriptive): on the covered families M5 is labelled fixes or helps on every rung and its share of errors made confidently falls to near zero, but under the registered family rule it fixes only F3 (lens). On half of the covered rungs its worst-class Brier stays above the 0.60 bar, and at the strongest blur and noise its accuracy is close to chance. It also loses clean (R0) accuracy. See `docs/generated/P6_diagnosis.md`.
- **Reading 3 is a hypothesis, not a finding.** "Unseen" families are defined by what M5's training lacked, so the match between gaps and failures is partly true by construction. Evidence against a pure coverage story: on F7_euclid_vis the stage-1 fix-3 ensemble has a much lower worst-class Brier than M5.
- **Reading 4 corrected.** M5 drew PSF width, noise level and source brightness independently (each kept at its R0 value with probability 0.25, otherwise log-uniform), not "jointly at their extremes"; in addition, every M5 training image used the widened lens population, while R0's lens is fixed. Why M5 lost R0 accuracy is untested; these are candidate causes.
- **Plain-words correction.** "Not because the images lack the information" is shown only for the five K1 rungs and for F5 (K2, with the fixed-lens caveat), not for every rung; and M5's loss of clean accuracy belongs in the summary.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the checker found that the earlier diagnosis was too optimistic about the retrained model and too sure about why it failed. The corrected version: it improved a lot where it was trained, fully fixed only the lens shift, hurt clean images, and the reasons are hypotheses to test next.

### D-158 | 2026-11-29 | P6 | Stage-3 proposal: physics-complete retraining (M7), tested once on a fresh sealed v3 ladder
- **Request:** Srijeet (2026-11-29) asked not to stop at the negative stage-2 result but to research why the models fail and to build the strongest fix.
- **Research:** `docs/research/P6_stage3_research.md` (research sub-agent; sources checked by the agent, none citable until they pass the scripted bibliography check, rule 5).
- **Proposal:** `docs/research/P6_stage3_plan.md`. M7 = ResNet-18 pretrained with six changes (varied sources in every class; realistic pyHalo populations with LOS in every class and lens multipoles; an instrument bank on one angular grid; noise-whitened input with the known PSF, noise and pixel scale as inputs; a clean fraction and consistency loss; distance-aware abstention and condition-wise calibration), three ablations that test the D-157 hypotheses, and M0/M5 re-evaluated for replication and head-to-head.
- **Integrity:** v1 and v2 are development data from now on. The verdict is decided only on held-out rungs of a fresh sealed v3 ladder (unseen source family, unseen dark-matter population settings, held-out instrument, lens complexity and vortex parameters outside training, one realistic combination), with the stage-2 metrics, Holm, the seed rule and the R0 rule unchanged; covered rungs are reported separately.
- **Not decided here (needs Srijeet):** approval of scope and of the GPU projection (about 20-25 T4-hours, recomputed by a script before the tag). No code is written until the proposal is approved.
- **In plain words (drafted 2026-11-29 at Srijeet's request, not his own words):** the next model will be trained on realistic galaxies, realistic dark matter and several telescopes, told the blur and noise it is looking at, and protected so it does not get worse on clean images. It will be judged once, on new sealed tests that include kinds of images it never saw in training.

### D-159 | 2026-12-05 | P6 | Stage 3 approved; data engine: a CPU ray-map bank painted on the GPU
- **Approval:** Srijeet approved the stage-3 plan (D-158) on 2026-12-05 and asked for a second, wider research round before the method is fixed. That round (statistical formulations; physics-informed inputs and GPU simulation) is in `docs/research/` once reviewed; the method choices it leads to are recorded in the next decision.
- **Problem this solves:** realistic stage-3 images are slow on CPUs. Measured per image (`results/p4/ladder_cost_v1.json`): about 1.5-5.6 s for pyHalo CDM subhaloes and about 0.4-0.7 s for line-of-sight haloes, against about 0.002-0.01 s for the R0 recipe. A fixed 90,000-image training set with real physics would cost tens of CPU-hours per variant, and every ablation (other sources, other conditions) would need a new render.
- **Physics:** a lens maps each image position theta to a source-plane position beta(theta) (the lens equation, multi-plane with line-of-sight haloes). With the simulator's supersampling of 1, the noise-free image of ANY source is that source's surface brightness at beta(theta), times the pixel area, then blurred. So the expensive part depends only on the lens.
- **Decision:** split image making in two.
  1. **CPU, once:** a bank of lenses (class, per-lens world settings from a registered prior, beta(theta), and optionally the same lens without its substructure). Module `lenser.sim.bank`: resumable shards, SHA-256 manifest, re-makeable from (seed, split, class, index) and the spec; split ids keep training and validation disjoint by construction.
  2. **GPU, every batch:** `lenser.gpu_render` paints each lens with a freshly drawn source (Sersic, clumpy Sersic or a real COSMOS galaxy packed by `lenser.sim.sources.pack_stamps`), PSF, exposure and noise. One bank therefore gives an unlimited number of different training images, and ablations that change sources or observing conditions need no new CPU rendering.
- **Exactness (tests, not claims):** painting a stored ray map equals the simulator's own image for Sersic, clumpy, real-galaxy and smooth-twin sources, for all three classes, with pyHalo subhaloes plus line-of-sight haloes and with lens multipoles: to about 1e-12 relative on the CPU, and to 1e-6 relative after the GPU-side blur (`tests/test_gpu_render.py`, `tests/test_world.py`, `tests/test_bank.py`). The blur reproduces what the simulator does for a Gaussian PSF (scipy `gaussian_filter`, edges extended by repeating border pixels). Noise follows the simulator's formulas; its random numbers differ, its distribution is the same (tested by moments).
- **Simulator additions (defaults leave every earlier image unchanged; the full suite, including the frozen-hash tests, passes):** main-lens multipoles m = 3, 4 (`multipole_a3_sigma`, `multipole_a4_sigma`, own random stream), `Parts.n_macro` so the smooth lens keeps its multipoles, and `draw_world` / `with_world` (per-lens settings from the image's own `world` stream, three random numbers per key so streams stay stable).
- **Measured on this Mac (one core, not a results file):** one bank entry costs about 0.8 s (no substructure or vortex, with line-of-sight haloes) and about 2.3-6.7 s (pyHalo CDM, with line-of-sight haloes); painting costs well under a millisecond. The projection for the real bank is recomputed by a committed timing script before any large build.
- **Galaxy pools (COSMOS 23.5 sample, existing hash buckets):** 0-6 for stage-3 training sources (11,800 usable galaxies after the standing selection), 7 for training-side validation (1,589). Buckets 8 and 9 were the v2 and v1 test pools. Test galaxies for the v3 ladder must be new to every earlier set; how (a different catalogue or a held-out family) is fixed in `prereg-v3`.
- **In plain words (drafted 2026-12-05, not Srijeet's own words):** the slow part of making a realistic lens image is working out how the dark matter bends light. We now do that once per lens and save it as a "lens map". The GPU then paints any galaxy through that map in a fraction of a millisecond, with any blur and noise. One expensive map becomes thousands of different training pictures, and we checked that the painted pictures equal the slow simulator's.

### D-160 | 2026-12-05 | P6 | Stage-3 method after research round 2: what M7 is, and what was rejected
- **Inputs:** `docs/research/P6_stage3_research_r2_formulations.md` (statistical formulations) and `docs/research/P6_stage3_research_r2_physics.md` (physics inputs, simulation scale), written by two independent research sub-agents and read in full before deciding. Neither may be cited (rule 5); their scratch measurements guide design only.
- **The organising argument (formulations note §0, a derivation, not a result):** changing the training prior of a nuisance moves the ideal classifier's log-odds by a term that depends on the image only through the nuisance. Three cases follow.
  - (A) A nuisance read the same way under every class (PSF width): the prior does not matter, and a failure there is a learning shortfall.
  - (B) A nuisance confusable with the class (source clumps versus subhaloes): no post-hoc calibration can repair it, which is why stage-2's temperature, Laplace and pooling could not.
  - (C) A test outside the training range: no guarantee exists.
  Consequences: give the network the observed conditions; cover the confusable nuisances in training; spend effort on how the training set is allocated, not on more post-hoc calibration. The registered bar of 0.60 is below a uniform guess (2/3), so honest hedging can only "help", never "fix".
- **Rendering correction (physics note §2.3, scratch measurement to be re-measured by a committed test):** the recipe samples each pixel at its centre (supersampling 1). For compact sources this misses 12-24% of the substructure signal, up to several noise sigmas in single pixels: an unphysical cue that changes with source compactness.
  - Decision: stage-3 randomised training images and every v3 rung except R0 are painted at supersampling 4, from deflections interpolated bicubically from the stored native-grid ray maps. Instruments are painted at their own sub-pixel positions.
  - R0 (and the clean share of training) stays the exact recipe at supersampling 1, because the R0 non-inferiority rule compares with M0 on R0 as registered.
  - Pass rule for the painter: against lenstronomy at supersampling 4, maximum error below 0.05 noise sigma on a committed test set.
- **M7, as decided (replaces the change list of D-158 where they differ):**
  1. **Data: counterfactual triplets, streamed.**
     - Each bank lens (macro, multipoles, line of sight, world settings drawn per lens) is ray-shot three times: smooth, with pyHalo or point-mass subhaloes, and with a vortex. This is cheaper than independent lenses, because the slow line-of-sight halos are drawn once.
     - Every time a lens is used it gets a fresh source (real COSMOS from buckets 0-6, clumpy, or Sersic, independent of class), fresh observing conditions, a D4 rotation or flip, and a sub-pixel shift.
     - About half of each batch is triplets painted with the same source and noise, so the classes differ only in substructure; the rest are unpaired.
     - The bank size is fixed by a one-seed pilot at 5k, 15k and 30k lenses per class (development data). A registered diagnostic checks memorisation: the accuracy gap between seen and unseen bank lenses must be at most 0.01.
  2. **Conditions known to the network:** background-subtracted input divided by the known noise level, with a fixed arcsinh stretch, and FiLM conditioning on PSF width and family, pixel scale, noise level and exposure. Instruments form a continuous family (pixel scale and PSF drawn from ranges, Gaussian and Moffat). A support gate flags images whose conditions fall outside the training range.
  3. **Clean-image protection:** 30% of each batch is the exact R0 recipe on plain-recipe lenses (bank `r0_share`).
  4. **Loss:** cross-entropy plus Brier (Brier is the registered score), with group-DRO weights over class x source family x condition tier. The weights are clipped so that a group with no information cannot take over.
  5. **Privileged-teacher distillation for observing conditions** (replaces D-158's symmetric consistency loss). A teacher network sees the noiseless, unblurred render of the same image. The student learns the teacher's probabilities on the degraded render (one-way, no gradient to the teacher). By the tower property this target equals the honest posterior on the degraded image; a symmetric loss would instead force equal confidence on clean and degraded images.
     - The teacher's calibration on noiseless validation renders must pass a bound fixed in `prereg-v3` before it is used.
     - Distillation is never applied across source or halo changes.
  6. **Honesty at test time:** D4 test-time averaging with a view-disagreement score; a DDU-style feature density; an error predictor fitted on reserved training-side "pseudo-shifted" worlds; and a temperature plus two per-class biases that minimise worst-class Brier on training-side data (the exact minimax fix for that score). Nothing is fitted on a v3 rung.
- **Ablations (unchanged in spirit):**
  - A: no change 2.
  - B: no clean share, no distillation, no triplet pairing.
  - C: Sersic-only sources.
  The group-DRO weighting is declared "not separately tested" unless budget allows.
- **Rejected, with the reason recorded:**
  - Full simulation-based inference instead of classification: the same estimator for a discrete target, and as fragile under shift.
  - Learning to pivot, DisCo, DANN on conditions, V-REx and IRM: forcing equal behaviour across information levels caps clean accuracy, and IRM has no reliable gain.
  - A logit-variance penalty across sources or instruments: proposed by the physics note, but it is the same pivot problem, because information really does depend on the source. Pairing without a penalty keeps its benefit.
  - Weighted conformal for held-out families: the density ratio is infinite off-support.
  - Equivariant or larger backbones, self-supervised or foundation-model pretraining, mixup and curriculum: no evidence of robustness gains for this problem.
  - Classifying reconstructed sources; power spectra of raw images; porting halo rendering to another library.
  - Composing line-of-sight deflections additively: about 24% error on the line-of-sight signal.
- **Moved to `docs/later.md`:**
  - the physics residual channel (strong argument, large build; an oracle-residual ceiling run may be done on development data only if budget allows);
  - a Sigma_sub regression head;
  - a prior-diverse ensemble;
  - vortex-mass matching.
- **Bank prior:** `configs/p6_s3_bank_v1.yaml` (lens side). It is superseded before any bank is built by a triplet version (v2), because the independent-entry build was stopped after 35 shards and deleted (nothing was used).
- **In plain words (drafted 2026-12-05, not Srijeet's own words):** two research reports agree on the main idea. Show the network many kinds of realistic galaxies, dark matter and telescopes. Tell it the blur and noise. Let it learn from images that differ only in the dark matter. Make it say "unsure" honestly instead of guessing. We also found that the old simulator drew small, sharp galaxies slightly wrong, so the new images are drawn four times finer inside each pixel. Ideas that sounded clever but have a known flaw were rejected, and the reasons are written down.

### D-161 | 2026-12-05 | P6 | Exact deflections for the main lens and point masses in the supersampled painter

- **Problem found:** D-160 paints non-clean images at 4 x 4 sub-pixels from deflections interpolated (bicubic) between the stored pixel-centre ray maps. A check against lenstronomy's own supersampling-8 render showed that this fails near singular points: the centre of the main lens (an SIE, whose deflection jumps in direction there) and every point mass (DeepLenseSim's CDM subhaloes and the vortex), where the deflection grows as 1/distance. A smooth curve cannot follow a kink or a spike between grid points.
- **Decision:** the painter evaluates these components exactly, at every sub-pixel, on the GPU (`src/lenser/lens_alpha.py`): SIE (lenstronomy's NIE form with its tiny core), external shear, multipoles m = 3 and 4, and point masses. Only the rest is interpolated: pyHalo subhaloes and line-of-sight haloes (smooth on pixel scales) and the multi-plane coupling. Formally, alpha(theta) = alpha_exact(theta) + interp[alpha_bank - alpha_exact on the grid](theta).
- **Where the parameters come from:** `bank.analytic_table` recomputes them from each lens's seed (the same random streams as the bank, without pyHalo, so it takes milliseconds); tested equal to the bank's own lens parameters. The bank itself does not change and the running build continues.
- **Evidence:** `scripts/s3_paint_accuracy.py` writes `results/p6/s3_paint_accuracy_v1.json` (main-plane lenses, point masses exact everywhere), `..._v2.json` (the same with the point-mass window below) and `..._los_v1.json` (pyHalo subhaloes plus line of sight, windowed). It compares the painter with and without exact parts against lenstronomy at supersampling 4 and 8, in units of each pixel's noise. `tests/test_s3_stream.py` asserts that, for lenses with no line of sight, the painter equals lenstronomy's supersampling-4 render up to rounding. What remains against supersampling 8 is the 4 x 4 sub-pixel limit itself, which is largest near point masses. It is kept (D-160's choice; the DeepLense data it imitates were drawn at supersampling 1).
- **Point masses only near themselves (same day, before any training):** evaluating every point mass at every sub-pixel costs B x K x image on the GPU, and the vortex alone has 100 point masses, so it would cost more than the network. A point mass needs exact treatment only close to itself: farther out its deflection is smooth and interpolates well. So the painter interpolates the point masses with the rest and adds, within a square window around each one (`lenser.s3_stream.PM_WINDOW`), the exact deflection minus its own bicubic interpolation (`lens_alpha.point_mass_window_correction`, which reproduces torch's bicubic taps; tested). Cost: B x K x window. `pm_window = 0` keeps exact-everywhere evaluation for checks. `results/p6/s3_paint_accuracy_v2.json` and `..._los_v1.json` measure the windowed painter; `_v1.json` measured exact-everywhere.
- **Amendment 2: haloes in front of the main lens (same day, before any training):** with line-of-sight haloes, a ray is bent by the haloes in front of the main lens (redshift below z_lens) before it reaches the main-lens plane, so it crosses that plane at theta_L, not at theta. The exact parts (main lens, point masses) must be evaluated at theta_L, otherwise their kink and spikes sit at the wrong place and the error is interpolated. `results/p6/s3_paint_accuracy_los_v1.json` (window, no correction) shows the effect for an axion lens with line of sight.
  - Decision: a second, cheap lens-only bank, the **foreground bank** (`lenser.sim.bank.foreground_map`, `scripts/s3_bank.py --kind foreground`), stores theta - theta_L on the pixel grid for every lens with line of sight. It is computed by lenstronomy's multi-plane ray shooting through the in-front haloes only, to the main-lens plane. The painter interpolates it to each sub-pixel and evaluates the exact parts at theta - fg (`lenser.s3_stream`, `lens_alpha.point_mass_window_correction(..., fg=)`). The smooth remainder is still interpolated as before, so the formula becomes alpha(theta) = alpha_exact(theta - fg(theta)) + interp[alpha_bank - alpha_exact(theta_grid - fg)](theta).
  - It is a separate bank kind with its own folder, built from the same spec and seeds (so the running triplet bank stays valid). `lenser.s3_train.Bank.from_folder` refuses a line-of-sight bank without its foreground bank, and a foreground bank built from another spec.
  - Evidence: `results/p6/s3_paint_accuracy_los_v2.json` (`--los --fg`, written by the committed script) against `_los_v1.json`; timing in `results/p6/s3_fg_timing_v1.json`. Tests: `tests/test_bank.py` (foreground map), `tests/test_s3_stream.py`, `tests/test_s3_train.py`.
- **Tests:** `tests/test_lens_alpha.py` (all four components against lenstronomy; a perfectly round lens agrees to 1e-7 relative instead of 1e-10, because both codes set q = 0.99999999 and then divide by sqrt(1 - q^2)), `tests/test_bank.py::test_analytic_params_equal_the_triplet_lens_kwargs`.
- **In plain words (drafted 2026-12-05, not Srijeet's own words):** the bank stores where each pixel-centre ray lands. To draw finer, we guess where in-between rays land by smooth interpolation. That guess fails where the lens is "sharp": at its very centre and right next to small point-like clumps. These sharp parts have exact formulas, so we now compute them exactly everywhere and only interpolate the gentle remainder.

### D-162 | 2026-12-05 | P6 | Stage-3 training design (M7), compute split and the GPU job

- **Context:** D-160 fixes what M7 is; this entry fixes how it is trained, so the code (`src/lenser/s3_train.py`, `scripts/s3_train.py`, config `configs/p6_s3_m7_v1.yaml`) can be explained line by line. Everything here is development (training-side) data; nothing reads a sealed set.
- **Input to the network:** counts divided by the image's known background noise level and stretched with arcsinh, so one number range covers faint and bright images (`s3_train.whiten`). The noise level used is the background level after the ladder's bilinear resampling to the base grid, which averages neighbouring pixels and so lowers it by a known factor (`s3_train.background_sigma`).
- **Conditioning:** FiLM, meaning each residual stage of a ResNet-18 multiplies and shifts its channels by amounts computed from the condition vector (PSF width and family, pixel scale, noise level, exposure; standardised by `CondScaler.from_prior`). The FiLM layers start at identity (multiply by 1, add 0), so at step 0 the network is the ImageNet-pretrained ResNet-18 (as M0 and M5). D-160 also mentioned separate batch-norm statistics per condition tier; FiLM replaces this, because conditions are continuous and a tier split would throw information away.
- **Loss:** cross-entropy plus the Brier score (the registered metric), weighted by group DRO over 27 groups: class x source family (real, clumpy, Sersic) x condition tier (below or above the median of a degradation score computed from the prior). Group DRO keeps one weight per group, raises the weight of groups with high loss (exponentiated-gradient step, rate `dro_eta`, on a moving average of each group's loss), and clips each weight between 0.25/G and 4/G so a group whose images hold no information cannot take over.
- **Teacher (D-160 change 5):** a plain ResNet-18 trained first on the noiseless, unblurred supersampled render of the same lenses and sources (`teacher_view`). After training, a temperature is fitted on noiseless validation views, and its calibration error must stay under the config's `ece_bound` before the student may use it. The student's loss adds alpha x KL(teacher || student) on the degraded image (alpha in the config), with no gradient into the teacher.
- **Batch composition (`BatchSpec`):** a share of each batch is the exact R0 recipe on plain-recipe lenses (`clean_share`, D-160 change 3). A share is triplets: one lens painted as no_sub, cdm and axion with the same source, conditions and noise (the random generator's state is copied so the noise is identical), so the classes differ only in substructure (`paired_share`). The rest are single images.
- **Model selection:** the step with the lowest worst-group Brier on a fixed validation set (validation bank, bucket-7 galaxies, painted once with a fixed seed).
- **Bank-size pilot and memorisation check:** student runs on the first 5k, 15k and 30k training lenses; the gap in accuracy between images of seen lenses and of unseen (validation) lenses, both with validation galaxies, is recorded (D-160's bar).
- **Compute split (rule 9):** the triplet bank's training part is built on four Kaggle CPU sessions and its validation part on another (`kaggle/jobs/p6_s3_bank_v2*`). The foreground banks are built on the Mac, because Kaggle allows only five CPU sessions at once and they were all in use (the foreground launchers `p6_s3_fg_v2_t*` were written but never ran). Galaxy packs (`scripts/s3_pack_sources.py`) are built on the Mac. The foreground banks and galaxy packs reach Kaggle as a private dataset (`lenser-s3-inputs`). Their SHA-256s are checked against the committed records (`results/p6/s3_sources_*_v1.json`), and the foreground spec is checked against the triplet spec.
- **GPU job (`kaggle/jobs/p6_s3_m7/job.py`):** it finds bank folders by their SPEC.json (kind and split), not by path, so outputs of several sessions merge. It runs `scripts/s3_train.py`, saves a checkpoint before Kaggle's session limit and resumes in a new session from that output. Merged-bank links go to scratch space outside the saved output. To fit GPU memory, galaxy stamps are kept in float16 after dividing each by its peak, with its flux normalisation divided by the same factor, so painted images are unchanged up to float16 rounding (tested).
- **FFT convolution:** PSF kernels of 17 pixels and wider are applied by FFT (`gpu_render.convolve`, tested equal to direct convolution), because the cost of direct convolution grows with the kernel's area and wide Moffat PSFs at fine pixel scales give large kernels; the FFT's cost does not depend on the kernel size.
- **Order of runs, each needing Srijeet's approval of the measured GPU-hour projection first:** timing (`--stage time`, seconds per step written to a results file with the projection for the config's `plan`), then the teacher, then the pilot, then more seeds and ablations A-C.
- **Ablation switches (`scripts/s3_train.py --ablation`, `ABLATIONS`):** A: no condition information (no FiLM inputs, and every image divided by one fixed noise level, `s3_train.fixed_sigma`, instead of its own); B: no clean share, no triplet pairing and no teacher; C: Sersic sources only. Each run's fixed validation set follows its own training setting, because it only picks the training step on training-side data; the ablations are compared afterwards on common evaluation sets.
- **Independent code review (before any training run), fixes:**
  - A checkpoint stores a fingerprint (commit, config hash, stage, seed, number of lenses, ablation, teacher hash), and resuming with a different one is refused. A run spread over several Kaggle sessions is therefore one run of one commit (rule 7).
  - The teacher's temperature is fitted on half of the noiseless validation views and its ECE is checked on the other half, so the registered bound is not checked on the fitting data.
  - A step whose loss is not finite is skipped (no update, no group-DRO update) and counted; the run stops after `MAX_BAD_STEPS`.
  - Group DRO now multiplies every group seen so far by exp(eta x its moving-average loss), so a group missing from one batch keeps its weight instead of losing it.
  - Noise is drawn from a child generator seeded by one draw of the batch generator (`s3_stream._child`). Poisson sampling may use a rate-dependent number of random numbers, so without this the three classes of a triplet, whose rates differ, would get different noise in later pixel-scale groups.
  - `bank.load(stack_deltas=True)` fills the two subhalo maps into one preallocated array, so a full bank is not copied a second time when loading.
  - **First GPU teacher session (found on Kaggle):**
    - Some steps had non-finite losses. Cause: the bank's world prior (`lens_e_sigma` up to 0.3 in `configs/p6_s3_bank_v2.yaml`) rarely draws a main-lens ellipticity |e| of 1 or more, which lenstronomy caps at 0.9999 (axis ratio 5e-5).
    - lenstronomy built the bank in float64, where this is finite. The GPU painter worked in float32, which rounds sqrt(1 - q^2) to exactly 1, so atanh(1) is infinite.
    - Fix: `lens_alpha.alpha_sie` computes in float64 and returns the input dtype (test `test_needle_lens_is_finite_in_float32_and_matches_lenstronomy`, which fails without the fix).
    - Two more guards: a non-finite step now reports which images and lenses caused it, and the fixed validation set refuses non-finite images at start-up.
    - The needle lenses are kept in training (faithful to the simulator). Whether the v3 world prior should cap the ellipticity is decided in `prereg-v3`.
    - The same session showed that Path.rglob does not follow symlinked folders on Python 3.13, the Kaggle image's version. Bank folders are now found with os.walk(followlinks=True).
  - **Teacher result and GPU-hour projection (5 Dec):**
    - The seed-0 teacher completed its full schedule on Kaggle (`results/kaggle/p6_s3_m7_teacher/v1/s3train/teacher_s0/results.json`, pinned 89947c8). It skipped no steps, and its held-out ECE passes the bound (`passes_ece_bound`). Its best checkpoint was the last evaluated step, so the schedule did not overtrain.
    - The separate timing run is dropped. Its only purpose was the seconds per step behind the GPU-hour projection, and the teacher measured that on the same hardware and code (`steps` with the session runtime in the Kaggle log). Its last queued version was pinned before the symlink fix and could only fail at start-up.
    - Srijeet gave blanket approval on 5 Dec for the stage-3 GPU runs (teacher, pilot, extra seeds, ablations), so the pilots start as GPU slots free (Kaggle allows 2 batch GPU sessions, queued ones included).
  - **Two runs per session (6 Dec):**
    - Problem: a student step costs more than twice a teacher step, because it paints two images per example (the degraded one and the teacher's clean view) and runs the teacher network. At that speed (Kaggle logs of `lenser-p6-s3-m7-pilot5k` and `-pilot15k`), one student run of the configured schedule is longer than one 11 h session, and the ten student runs in `plan` would take several weeks of Kaggle's weekly GPU quota.
    - Cause of the waste: each Kaggle session has two T4 GPUs and is charged as a whole, but one training process uses one GPU. Half the paid GPU time was idle.
    - Fix: `kaggle/jobs/p6_s3_m7/job.py --also KEY=VALUE` starts a second run in the same session on the second GPU (`CUDA_VISIBLE_DEVICES`), for example `--also seed=1`. Only seed, bank size, ablation and tag can differ; the stage, config and teacher are shared. The science code is unchanged.
    - Memory: a full training bank held once per process would not fit twice in a session's RAM. `Bank.from_folder(cache=...)` (`scripts/s3_train.py --bank-cache`) writes the loaded bank once as .npy files and opens it memory-mapped, so both processes read one copy from the operating system's page cache. The first process builds it under a file lock. The copy is named by a hash of the bank manifests and the size, so another bank or size never reuses it.
    - Checks: the cached bank equals the in-memory bank array for array, including the foreground map (`test_bank_cache_is_memory_mapped_identical_and_reused`, the line-of-sight test). A training run with the cache gives the same history as one without (`test_teacher_student_and_timing_stages_run_and_resume`). Pair mode refuses one GPU, an unchanged second run and two runs writing one folder (`test_m7_job_pair_mode_builds_two_runs_on_two_gpus`).
    - Not yet known: whether two runs slow each other through the shared CPUs. The first paired session's log answers that.
    - Runs already started keep their commit (89947c8): a resumed checkpoint must come from the same commit (fingerprint). So the 5k and 15k pilots resume alone. The remaining eight student runs go in four pairs: seeds 0+1 (seed 0 also completes the bank-size pilot), seeds 2+3, seed 4 + ablation A, ablations B + C. The single-run `lenser-p6-s3-m7-pilot30k` version is replaced by the seeds 0+1 pair.
  - Known limitation, kept: the memorisation gap's "unseen" lenses are validation lenses, which also choose the checkpoint, so the gap may be slightly underestimated. It is a sizing diagnostic, not a registered result.
- **In plain words (drafted 2026-12-05, not Srijeet's own words):** the network is told how blurry and noisy each picture is. It is trained to be right and honest about its doubt, with extra attention to whichever kind of picture it is worst at. A "teacher" that sees perfect pictures shows it how sure it should be. The heavy lens maths is done once on CPUs and stored, and the GPU only draws pictures from it and trains.

### D-163 | 2026-12-12 | P6 | Recover the development pilots and audit the teacher before scaling M7

- Kaggle marked the small and medium bank-size sessions complete when they stopped as designed at the time
  limit. They produced checkpoints and partial logs. The standalone large-bank session was cancelled. No
  pilot has written its final bank-size diagnostic, so the size choice remains open.
- Independent review found that loading the optimizer checkpoint directly onto CUDA also moves the
  group-DRO weights to CUDA. The group-DRO calculations use CPU counts and moving averages. Restore the
  checkpoint on the CPU and let PyTorch move the model and optimizer states they own. Only the two exact
  original pilot files may cross from the historical pin. The trainer checks the original recipe, teacher
  and bank identities and records the migration in the resumed result.
- Bank folders are checked against the committed input manifest. The merged counts, lens-index ranges and
  file hashes are checked before the bank is used. Ordinary checkpoints record the merged input identities
  and teacher temperature.
- Recovery check: one bounded Kaggle session, with one original checkpoint assigned to each T4. Verify that
  both workers advance through the smoke steps with finite losses and completed optimizer updates. The
  launcher requires both success codes. The short session is a development check and produces no scientific
  result. Srijeet authorised the available weekly quota. Hold the full-size pairs while the development
  controls and bank-size decision remain open.
- The teacher's initial temperature fit and scoring reused lenses and source galaxies across the row split.
  The existing result stays as a record of the original development check. Before confirmatory use, reserve
  new grouped data for independent calibration, compare a matched teacher-off student, and check model
  behaviour with nuisance-only controls. Treat the clean-view teacher loss as a training method with an
  empirical test. The assumed sufficiency of the clean view does not follow for the render grids in use.
- Research comparison and proposed development controls are in the latest section of
  `docs/research/P6_stage3_plan.md`. No v3 test images were opened for this work.

### D-164 | 2026-12-12 | P6 | The discarded teacher calibration split is followed by a grouped development check

- Replayed the original teacher validation draws and verified their identity. Used the original Kaggle bank
  rather than the locally rendered version, whose shard hashes differ, with the verified foreground bank.
  The raw teacher weights match the committed teacher record.
- `scripts/s3_teacher_recheck.py` used distinct, previously unused lens and real COSMOS IDs to fit
  and score a temperature. The result is `results/p6/s3_teacher_recheck_v1.json`. On this subset, applying
  the newly fitted temperature worsened the top-label calibration point estimate and slightly worsened
  held-out log loss and Brier. The calibrated point estimate missed the earlier calibration screen. The
  conservative interval is too wide to establish the underlying error against that screen. The scope is
  noiseless simulated views with real source stamps.
- The result changes the order of work. Complete the bounded restoration check, then compare teacher-on
  and teacher-off training on a budgeted development run with the same other settings. Judge them by
  student behaviour under degradation and keep the convenient raw teacher score as a reference. Hold
  production seeds pending that evidence. No v3 claim changes.

- The matched development control can queue alongside the recovery check because it starts from freshly
  initialised students. Both use the same training inputs and setup. The comparison uses the same seed,
  shorter schedule, clean-image fraction, pairing, group weights algorithm and validation set in each arm.
  Its only training change is disabling the teacher term and its input render in one arm. Accept the pair
  for comparison only when both results files record the full configured schedule. Neither job opens v3.

### D-165 | 2026-12-13 | P6 | M7 checkpoint recovery, teacher comparison and bank-size follow-up

- Both original student checkpoints restored on their assigned Kaggle T4 and advanced through the finite-update
  check. The recovery checkpoints, log digest and checked step counters are recorded in
  `results/kaggle/p6_s3_m7_resume_check/v1/verification.json`.
- Both matched student arms finished the configured development schedule. At the checkpoints selected by
  worst-group Brier, teacher-off had lower worst-group Brier and higher shifted accuracy. Overall validation
  accuracy tied at the selected checkpoints, and teacher-on had higher overall validation accuracy at the
  final training step. The full histories are in `results/kaggle/p6_s3_m7_teacher_compare/v1/s3train/`.
- Scored both students and the seed-zero frozen M0 and M5 runs on the same degraded real-source simulated
  triplets. Replayed and excluded lens and real-source IDs used for teacher checkpoint selection, student
  checkpoint selection and the student's validation-side memorisation check. The development pool also
  supplied the separate teacher calibration recheck. No candidate was fitted on this comparison.
- The teacher-off student had the lowest average and worst-class Brier on this development sample. The
  scene-bootstrap accuracy difference versus teacher-on spans zero, and teacher-off raised the smooth-lens
  false-positive rate relative to teacher-on. The interval describes scene sampling for these weights.
  These findings motivate evaluating probability quality and false alarms together. The full controls and
  first-generation comparison outputs are in `results/p6/s3_compare_development_v1.json`.
- Carry teacher-off forward as the development recipe. To isolate bank size, use the same seed, shortened
  schedule, and trainer pin as the completed middle-size arm. Compare its memorisation gap and worst-group
  Brier with the smaller and larger banks after both complete. The old longer-schedule pilots with the
  teacher still provide a checkpoint recovery test. Their metrics do not form this matched comparison.
- The bank-size jobs use the existing budget. The simultaneous session is capped at the previous matched
  pair's cap. Do not treat this one-seed size diagnostic as a v3 result. Calibrate any confidence threshold
  on development data and measure smooth false alarms and injection recovery together on separate scenes
  before proposing a v3 operating point.
- The ROC check in `results/p6/s3_compare_development_v2.json` reports smooth false alarms at the first
  attainable point at or above half recovery. Both students have similar overall injection discrimination.
  The teacher-off student still gives many false alarms at the matched recovery point. These curves describe
  the development renders and do not define a threshold for deployment or v3.

### D-166 | Hold candidate selection after the matched bank pilot

Both Kaggle workers finished the short teacher-off schedule. The result records are under
`results/kaggle/p6_s3_m7_bank_compare/v1`. The middle arm comes from the earlier matched teacher job.
All arms missed the existing signed familiar-minus-unfamiliar accuracy screen. The middle bank came
closest and had the lowest worst-group validation Brier. The large bank had the lowest mean Brier
on the common shifted development triplets. Neither observation clears the sizing screen.

`scripts/s3_compare_development.py --banks` checks the model digests, schedule, training configuration,
bank and condition scaling. It scores the same scenes as D-165 and repeats them with either blur width
or background RMS doubled up to its training ceiling. Recompute the conditioning and whitening each
time and report the original tiers for matched comparisons. Shared generator states couple the renders
without requiring identical photon residuals. The middle model's original scores and scene IDs replayed
exactly. See `results/p6/s3_bank_development_v1.json`. The paired intervals sample scenes only.
Accuracy differences relative to the middle bank were inconclusive and smooth false alarms remain common.

Keep the original misses. Before scaling, separate sampling variation from lens familiarity by
replaying the saved students on repeated draws with matched class, source and observing conditions.
Report clean and shifted contributions separately and account for repeated lens IDs. Treat this as
exploratory diagnosis. No candidate is frozen or advanced to the sealed comparison.

### D-167 | Measure lens familiarity before changing the student

Use the same teacher-off development checkpoints and nested training prefixes as D-166. The private
`p6_s3_familiarity` job pins `scripts/s3_familiarity.py`. It splits training rows at the prefix boundaries.
Each validation lens is matched without replacement to a lens in every band with the same plain-recipe
flag. Every student scores every band. A bank member was eligible for training. The experiment does
not verify that every eligible lens was sampled. The shared band and the size-weighted bands answer
different questions. Report both. The change on a newly eligible band relative to the smaller model
is exploratory because their training histories differ.

Use all classes, repeated draws of the mixed source prior, a shared paint dictionary and coupled noise
within a matched row. Separate clean, shifted plain-lens and shifted random-lens views. Save probabilities
and row identities. The review script checks their digests, recomputes accuracy contrasts, and combines
strata at the original clean sampling weight and validation lens composition. Resample whole matched
rows within each lens type, retaining the clean and shifted paints of a plain lens together. Inspect
smooth plain-lens agreement before interpreting contrasts. Intervals are conditional on these models
and the validation source collection. Validation lenses influenced checkpoint selection. Macro lens,
subhalo and line-of-sight differences can still affect comparisons within the random-lens stratum.
No revised pass threshold or sealed test access. Retain D-166 regardless of the diagnostic outcome.

### D-168 | Separate lens familiarity, class bias and changes in the smooth lens

- Verified the completed D-167 outputs against the committed model identities, file hashes and
  paired reconstruction. The common training band showed little advantage. The original pilot
  screens remain misses. In the shifted random-lens stratum, the students rarely identified a smooth
  lens correctly. See `results/p6/s3_familiarity_review_v1.json` and the raw Kaggle result.
- `scripts/s3_signal.py` fits class intercepts by balanced log loss on the shared shifted training
  band, then applies them to the validation band. The matched source and observing draws are shared
  across bands. The change recovers some smooth classifications with little change in overall
  accuracy. This is diagnostic only. A paired injection win checks whether the score moves in the
  right direction within a scene. Such a comparison uses a reference unavailable at deployment.
- `scripts/s3_smooth.py` holds the source and instrument draws fixed within a scene. It replays the
  noise generator, allowing photon noise to depend on flux. Reconstruct the smooth single-plane ray
  map analytically. Starting from the plain lens, vary the Einstein radius, ellipticity, shear or
  higher angular terms in isolation. Also measure all changes together. The stored bank comparison
  includes numerical reconstruction differences. Do not infer a causal line-of-sight effect.
- The initial smooth check copied absolute multipole amplitudes to the plain lens. The simulator
  scales amplitudes with Einstein radius. After independent review the follow-up preserves the
  fractional strength and uses different development lens IDs. It also resets individual blocks to
  plain values while leaving the remaining variation in place. The initial result is preserved.
  Both checks use selected checkpoints, reused development resources and exploratory paired intervals.
  Smooth-only checks cannot establish sensitivity to real injections or validate a repair.
- In the repeat, varying the radius alone produced frequent false alarms. Restoring only the radius
  still left frequent alarms. The final replay on the same repeat IDs adds paired full-minus-restored
  contrasts. It is not an independent replication. See the versioned `s3_smooth` results.
- Prioritise a controlled development comparison that separates plain and varied smooth lenses in
  the training loss. Match the training schedule, source mix and seed. A lower smooth false-alarm
  rate must be evaluated alongside injection recovery and clean accuracy. Lens group membership
  may guide training but must not be supplied to the student at inference. This is a proposed
  intervention pending review, not a change to a registered test.

### D-169 | Compare lens-aware training groups to a simultaneous control

Both development workers use the teacher-off recipe, middle training bank, seed and short schedule
of the previous matched comparison. Use the same validation groups and select the lowest worst-group
Brier as before. Only the intervention divides each shifted training group into plain and varied
lens recipes. The old group IDs remain for plain lenses. New IDs represent the same class, source
and degradation combinations on varied lenses. Neither model receives the recipe flag as input.

This changes the relative weights of clean and shifted views and how the group weights are clipped.
The flag also bundles several physical differences. Compare the training procedures as a whole.
Inspect final and selected steps, group weights, clean accuracy and the original familiarity screen.
For matched validation triplets compare smooth false alarms at half injection recovery, separate
CDM and axion curves, default class recall, and worst-class Brier. Keep the existing misses and
report uncertainty by lens. The diagnostic uses validation lenses and fresh paints. It cannot
support a sealed claim. Do not advance on a drop in default false alarms alone.
- `scripts/s3_lens_views.py` fixes new views before results arrive. Within each lens the class
  triplet shares source, instrument and generator state. The checkpoints were selected on other
  views of the same validation bank. `scripts/s3_lens_eval.py` re-estimates each empirical threshold
  in each paired lens bootstrap and uses a random stream distinct from rendering. Intervals are
  exploratory, conditional on these students and source collection. Repeated source stamps can
  induce additional dependence. Curves describe attainable operating points on these data.

### D-170 | Test one pooled decision threshold on a separate development split

The within-group curves of D-169 diagnose ranking, but at prediction time the true simulator group
is unknown. Keep the original comparison and add a separate operating-point check. Use the same
cached shifted triplets. Split by a deterministic hash of COSMOS row for real sources and lens ID
for synthetic ones. The calibration and scoring sides share neither lens IDs nor COSMOS rows.
Within a model, fit one threshold to find at least half the injections in the combined calibration
sample. Use that threshold unchanged for both lens groups on the scoring side. Report actual
recovery, including each type separately, beside the false alarm rate. Bootstrap both sides by
cluster, recomputing thresholds while preserving the match across models.

The historical checkpoint is a preflight, recorded in `results/p6/s3_historical_operating_v1.json`.
The model was much less sensitive on varied lenses at the shared threshold. Validation data helped
select the checkpoint. The split isolates threshold fitting only. Neither overall accuracy nor a
comparison to the queued model follows from this historical diagnostic alone.
### D-171 | Keep the simultaneous control as the development reference

The Kaggle job completed both training schedules and returned clean records. Verify selected weights
against the recorded digests, then compare on matched development scenes. The original selection
criterion favoured an earlier checkpoint for the intervention. It cleared the familiarity screen
while losing clean accuracy. Passing that screen alone is insufficient.

The selected intervention reduced default false alarms on varied lenses and improved worst-class
probability error there. CDM recall fell sharply. Requiring equal minimum injection recovery removed
the apparent false-alarm gain. The pooled threshold check also showed no clear benefit on varied
lenses and more false alarms on plain lenses. See `results/p6/s3_lens_groups_v1.json` and
`results/p6/s3_lens_operating_v1.json`.

The post hoc equal-step check in `scripts/s3_final_step.py` verifies the original best weights,
checkpoint fingerprints and full training histories. It checks exact control scores before comparing
the final model on the same scenes. Stored group weights precede batch normalization over present
groups. A zero dedicated varied-group weight for the control means its shared groups included both
recipes. It does not mean varied images were absent. Do not replace the original selection rule.

The secondary replay recovered some accuracy. At matched recovery, false alarms on varied lenses
remained similar. The development evidence does not justify advancing this intervention.
See `results/p6/s3_lens_operating_v1.json` and `results/p6/s3_lens_final_step_v1.json`.

### D-172 | Compare within-scene response with single-image discrimination

`scripts/s3_pair_response.py` compares each injection logit minus the smooth logit on the same
lens before and after injection. A win means a positive change, with half credit for ties. The
unpaired AUC uses the same margin across scenes. Resample validation COSMOS rows together and
synthetic sources by lens for the paired win interval. The selected and terminal control are
identical, so there are only three distinct sets of weights. See `results/p6/s3_pair_response_v1.json`.

For varied lenses the direction of the typical CDM response differed across simulation recipes.
The average and median can also have different signs. Across-scene discrimination remained weak.
A paired win does not imply detection from an individual image. The simulator comparison changes
more than one physical property. Shared generator states do not remove signal-dependent noise.
The small typical differences warrant numerical and noise controls before using paired ranks
as a training target. Test matched smooth nulls, independent noise and simulator strata before
spending another training session. No candidate was promoted and no sealed data were used.

### D-173 | Independent detector noise on matched scenes

Repeat the earlier within-lens comparison with fresh validation scenes and the selected D-169
control. Sample each simulator group equally. Apply shifted observing conditions even to plain
lenses. In `scripts/s3_noise_controls.py` the parent random stream is restored across classes
within a draw. Repeat the smooth render exactly as a software check. Compare each injection
with the smooth image from the other draw and average the crossed wins per lens. Under
exchangeability the reference is half credit. The directional smooth repeat is a noisy check.
Group the bootstrap by source row for COSMOS and by lens otherwise.

Shot noise depends on brightness. The extra Poisson step can consume different draws even after
restoring the stream. Report the settings separately. Bypassing the noise step also bypasses
clipping. The paired CDM direction persisted with independent draws for pyHalo and plain lenses.
The varied point-mass interval included chance. The pyHalo result was weaker when noise was
removed. Neither response establishes detection from one picture. See
`results/p6/s3_noise_controls_v1.json`.

### D-174 | Test the last layer on individual images

In `scripts/s3_noise_probe.py`, keep the encoder fixed and compare original scores, joint
temperature and class offsets, a ridge-regularised linear classifier and a classifier with
an extra penalty on changes in centred logits across noise draws. The linear fits use average
cross-entropy plus a weight penalty excluding the intercept. Test the derivative by finite
differences. Give a clean scene the same total weight as a shifted scene and no consistency
penalty. This mixture deliberately gives plain lenses extra weight. Only the noisy views and
the matched clean anchors enter fitting. Neither labels nor simulator identity are inputs to
the decision at scoring time.

Hold out whole lenses and repeated source rows from the refit. The underlying validation bank
was used for checkpoint selection. Use draw B alone for single-image scoring. Keep the empirical
ROC threshold separate from the one fitted on pooled shifted training scenes and applied unchanged.
Report CDM and vortex recovery separately at that fitted cut. Cluster intervals condition on
the fitted heads and thresholds. At the tested penalty strengths the ordinary refit improved
worst-class probability error on varied lenses but did not establish better discrimination.
The consistency penalty did not justify further training. See `results/p6/s3_noise_probe_v1.json`.
The probes are exploratory and are not candidates for the sealed test.

### D-175 | Direct ray check on a small subset

`scripts/s3_ray_check.py` regenerates the lens from its seed and checks the stored smooth map
and injection difference at pixel centres. On matched centres, replace the interpolated ray path
with direct subpixel ray shooting. For a displaced deflector, evaluate at the displaced coordinate
and restore the source frame. Use the same source, blur, pixel integration, network and detector
draw within each comparison. Compare the CDM-minus-smooth logit change after injection.

The directions agreed on the checked lenses. The coarse pixel scale restriction limits runtime
and the single Gaussian recipe allows matched random draws. This is a small numerical check
using fresh noise seeds. It leaves supersampling unchanged and cannot rule out general rendering
errors. See `results/p6/s3_ray_check_v1.json`.

### D-176 | How visible is the change before resampling?

Use `scripts/s3_template_distance.py` on the D-173 CDM and smooth views without the extra Poisson
step. Capture the expected instrument counts after blur, before resampling correlates the pixels.
Check the cached file hashes, source groups, noise flags and replayed noiseless logits.
For each pixel the reference variance is the absolute smooth count plus the squared product of
exposure time and background RMS. This follows the simulator's Gaussian photon and background
draws under the smooth hypothesis.

Divide both the template difference and the fitted directions by the reference standard deviation.
Record the original Euclidean norm and its residual after fitting background, brightness and
image translations. Then include the products of each spatial derivative with each centred image
coordinate to allow small affine distortions. Use a rank-aware least-squares projection. This
local approximation knows both templates. It is neither a lens model fit nor a detection
significance. Coherent changes such as a convergence sheet may survive the projection.

Split each recipe at its own median final residual and hold membership fixed for source-cluster
resampling. Use the same CDM-minus-smooth logit margin for independent-noise paired wins and
single-image AUC averaged over the draws. Keep the diagnostic entirely outside fitting.
In the upper pyHalo half the paired response was appreciably stronger than across-lens ranking.
The varied point-mass recipe still gave weak ranking. These conditional results cannot establish
a cause or be used to choose a threshold for observed images. See
`results/p6/s3_template_distance_v1.json`.

### D-177 | Does final averaging hide useful information?

`scripts/s3_multiscale.py` uses the original D-169 validation triplets for all arms to compare
on a larger common sample. Do not compare point estimates directly to D-174's different scenes.
Use whole shifted-source groups for splitting and attach each clean anchor to its shifted twin.
Reuse the original control, calibration, regularised final mean refit and the same held scoring
rules. Test richer pooling at the last stage and across all stages. Read the mean, population
standard deviation and peak per channel after conditioning. Verify that the final means reproduce
the output logits. These summaries discard location.

Centre each block on refit scenes and divide by its root mean squared vector norm. The final
joint normalisation in the ridge fit gives each arm unit mean squared feature norm on those
scenes. Count each scene once in every objective. Compare the all-stage and last-mean heads
primarily on varied-lens any-injection AUC. Report the last-stage pooling control, recovery,
false alarms, class probability error and clean accuracy. The fixed pooled training threshold
and the empirical ROC comparison answer different questions. Intervals are conditional on
the fitted classifiers. All results are exploratory.

The all-stage summary reduced varied-lens ranking relative to the final mean refit.
The richer final-stage summary also did not establish a gain. Neither result rules out
models that preserve where small perturbations lie. Each plain lens has both a clean
and a shifted scene, while each varied lens has only a shifted scene. See
`results/p6/s3_multiscale_v1.json`. Keep the original model as the development control.

### D-178 | Check the strength contrast directly

The D-176 intervals within each half condition on the original median. To quantify differences,
`scripts/s3_strength_contrast.py` resamples whole source groups across both halves, recalculates
the median within each recipe and recomputes the upper-minus-lower contrast in each draw.
For the across-scene AUC remove every comparison sharing a source key, including resampled copies.
Retain their multiplicities for the other comparisons. Retain the within-lens pairs for the
separate crossed-noise comparison. Check both paired point estimates against D-176.

The paired change was more often positive in the stronger pyHalo half. Its direction differed
for varied point masses. In both varied recipes the interval for the across-source AUC contrast
included zero. The intervals are descriptive and unadjusted across these explorations. See
`results/p6/s3_strength_contrast_v1.json`. Do not spend a full training run on the pooled readouts
or a universal paired ranking objective. A spatially resolved comparison remains open.

### D-179 | Learn a spatial correction from simulated changes

Use the original D-169 teacher-off student as a frozen encoder. Train on previously unused
rows of that student's training bank, with training source galaxies. Hold the validation
bank and its source galaxies out of head training. This is development work because the
encoder was selected on the validation bank. No sealed set is involved.

`src/lenser/s3_spatial.py` combines the early conditioned activation maps at a common
resolution. A small convolutional model makes local evidence maps for CDM and the vortex.
Log-mean-exp pooling gives an additive correction to the original class logits using
smooth as the reference. The correction starts at zero. Inference uses one observed image
and the instrument conditions used by the control.

`scripts/s3_spatial_job.py` renders noisy training triplets with independent noise and
makes noiseless views only on the training side. The auxiliary target is the local mean
squared change between injected and smooth expected counts, scaled by a smooth count
and background variance proxy. Normalising each map by its sum plus unity downweights
negligible changes. This is a proxy on the resampled grid. It ignores pixel covariance
and clipping, and it can include coherent changes. It does not label halo positions.

Train matched heads with classification alone, with cyclically relocated change maps
and with correctly aligned maps. A random nonzero shift per image preserves the change
values while disrupting their locations. Within each seed, keep initial weights, observed
images, batch sequence, optimisation and capacity fixed. Keep the last epoch for all
heads. Verify bank and weight digests, source separation, finite outputs and all runs.

The primary development question is whether alignment improves varied-lens any-injection AUC
against both matched controls and the frozen baseline. Average probabilities across
seeds per head. Report individual seeds too. Check false alarms at half recovery, clean
retention, and a pooled threshold fitted on a disjoint validation subset. Bootstrap by
source and lens as in D-177. Do not claim superiority from this pilot.

### D-180 | Does arc-weighted radial pooling improve single-image detection?

Use `scripts/s3_annular.py` and the D-177 views, source groups and fitted-threshold protocol.
Attach early activation summaries to the final feature vector. Compare edge-weighted means
in concentric bands against equal-size global statistics and against scrambled band labels.
The scramble keeps edge weights aligned with the feature map. Fit all transformations
using only the refit split. The input weights use smoothed observed image gradients and
absolute Laplacian responses, so noise and the instrument blur can affect them as well.
The design adapts a pooling idea from the Lens-LeJEPA workshop manuscript listed in
`docs/related_work.md`. See `docs/research/P6_spatial_comparison.md` for its limits.

The radial scheme improved varied-lens ranking over the global statistics control, but
did not establish a gain over scrambled band membership or over the original student.
The matched controls therefore give no reason to credit ring geometry. Retain the original
student. The development results are in `results/p6/s3_annular_v1.json`.

### D-181 | Spatial pilot verdict and fixed score-rule follow-up

The private D-179 GPU pilot completed. The local review script checked the pinned training
record, each head and prediction digest, distinct states, complete histories, clean twins,
held source groups and the independent AUC calculation. See
`results/kaggle/p6_s3_spatial/v1/spatial.json` and `results/p6/s3_spatial_review_v1.json`.
The aligned correction worsened varied-lens ranking against the original student and both
matched controls. At half recovery it also caused more false alarms. Its lower worst-class
probability error motivated a separate check of how much simple score adjustments can do.
Retain the frozen student as the baseline. Do not train a larger aligned head on this evidence.

`scripts/s3_score_rules.py` reuses the D-179 partition and fits only on the shifted calibration
side. Clean anchors contribute nothing to these fits. Compare the original with a common
temperature plus offsets, regularised multinomial logistic regression on log probabilities
(the Dirichlet calibration idea in `kull2019`), a fixed shallow boosted classifier on the CDM
and vortex log odds against smooth, and a boosted model that also sees each head's mean
change to those margins across seeds. All predictions are from individual images. No stopping
rule or hyperparameter was selected on the scored side. The choice to investigate score rules
was informed by the D-179 outcomes. These are adaptive development results.

The primary boosted-versus-original comparison did not establish better varied-lens ranking
and missed the clean accuracy tolerance. The larger score stack missed that tolerance too.
Log-probability calibration reduced mean probability error, but its point estimate on varied
lenses remained slightly worse than equal probabilities. Its ranking change was inconclusive.
See `results/p6/s3_score_rules_v1.json`. Report both recovery and false alarms at the fixed
threshold. The separate empirical ROC point uses held labels and is not a deployment threshold.
Keep the sealed set closed. No model is advanced.

### D-182 | Compare single-image review rules under a change in lens shape

Use the D-169 teacher-off development student. Reproduce the varied-lens ranking from
D-179 before fitting anything. This is a separate development experiment, outside the
sealed ladder. The protocol and screening tolerances live in
`configs/p6_s3_hst_gate_v1.yaml`. Do not change the class decision. Calibrate on circular
multipoles and evaluate on independent groups with elliptical multipoles. For each source
and lens keep both main-lens versions, the original triplets and the separate compact
injections together. No simulation truth, companion image or oracle fit enters the rule.

The primary comparison measures the fraction wrong among accepted predictions at the
configured review budget on the angular triplets. Lock all fits on calibration and also
report transfer of the corresponding numerical cutoffs, including ties. For the exact
budget use the nearest whole count with independent random tie keys shared by all
methods. Resample held groups together and rerank within each draw. Percentile limits
condition on the fitted rules. They do not include selection or calibration uncertainty.

Screen the combined rule for a worthwhile gain over maximum probability, an upper
paired limit below zero against both raw and learned confidence, no large per-class
coverage loss, at least half of each class retained and no material increase in accepted
false flags per angular negative. Treat any fit limit as a failed screen. A pass only
warrants replication. The separate binary score is one minus the smooth probability.
Use a strict threshold fitted on pooled calibration negatives, then count whole-image
flags on each matched negative and recovery on its truncated-halo counterpart.

### D-183 | Compare calibrated Roman backgrounds separately

Compare masked native detector patches in matching units, band and sampling. Reject
bad quality and missing error information. Use a robust estimate of noise amplitude
and covariance at adjacent pixels. No inference about a halo, the optical blur or
classifier validity follows from a background comparison. Require an independently
located arc and verified detector footprint before an arc-specific measurement.

Independent preflight added a paired comparison against temperature scaling as a
further screen. The learned confidence control uses both top-vs-rest log odds and
the top-two logit gap. The combined rule adds only the fit measurements. Keep the
last iterate of a capped fit for the descriptive rows and tabulate failures by split,
shape and class. Any such failure vetoes advancement. Compact recovery is classifier
only. The intrinsic source shape is fixed, so these are independent placements, not
evidence of transfer across galaxy morphologies.

### D-184 | Can the fit help classify instead of deferring?

D-182 failed its coverage screen. The student predicted the same label across the
held angular triplets. The apparent review gain came from changing which true
classes were accepted. At the separate threshold the compact injections triggered
the same flags as their matched negatives. See `results/p6/s3_hst_gate_v1.json`.

Use new independent development groups and a new seed for a separate classification
experiment. The circular side fits the feature standardisation and multinomial
readouts with fixed regularisation. Use the elliptical side once for the comparison.
For each group vary one condition at a time, moving a fixed share of unlensed source
flux into knots or increasing the true Gaussian blur while keeping the reported
instrument unchanged. Include all conditions equally on both sides. Test the change
of lens family, with these conditions represented in training, not transfer to an
unseen source family. No controlled single halo enters the classification score.

Compare the original frozen decision, recalibrated logits, residual strength alone,
fit measurements alone and both logits and fit measurements. Average across matched
conditions and classes, then resample complete held groups. The screening rule
requires an accuracy gain of the configured size, positive lower paired limits and
a lower Brier score with a negative upper change limit against both logits and the
original. Require the configured recall floor for every class in every condition and
no capped fits. The comparison to fits alone determines whether adding the frozen
student has demonstrated value. No selection or claim on sealed data.

### D-185 | Separate bright source structure from lens residuals

D-184 passed the aggregate accuracy and probability screens and missed class recall
on clumpy sources. Independent reconstruction found no clear additional gain from
including the student alongside fit features. See `results/p6/s3_hst_readout_v1.json`.
Use fresh scenes for this follow-up. Use broader Gaussian optics guided by the
WFC3 IR handbook, retaining the synthetic grid and noise model. This is a controlled
approximation. It is not a calibrated exposure.

Compare the same fit-based classifier with and without signed peaks and additional
positive source components. Assess the extra source features against both simpler
controls on flux-matched clumpy sources. Fit on fine renders only. Pair each held
clumpy image with a coarser render at fixed noise draws to check numerical sensitivity.
The fitted image model keeps fixed sampling throughout. Screen accuracy, probability
quality, class recall, smooth-source retention and the fraction changing label between
renderings. A failed fit vetoes advancement. Full settings and cutoffs are in
`configs/p6_s3_source_light_v1.yaml`. All results remain exploratory.

### D-186 | Provide a public check independent of private weights

Use `scripts/s3_review_replay.py` with the committed development records. Print
the pilot review counts and rebuild the later classification decisions from
saved features, normalisations and coefficients using only array arithmetic.
Check every confusion table against the record. This checks the readouts, not
the private network outputs or simulator. Keep the simulator tests optional on
the light installation and declare the readout dependency in the model extra.

### D-187 | Matched detector-plane control after seeing the source comparison

D-185 improved clumpy-source accuracy while failing probability quality against
the signed control and falling short on vortex recall. Its synthetic optics and
rendering differ from D-184. Compare methods only within each experiment.

Re-use D-185 explicitly as a post hoc diagnostic. Keep candidate peaks, number
of free amplitudes, numerical angular scales, blur and scoring fixed. Place extra
components directly on the detector instead of projecting them through the fitted
lens. Demand identical scene hashes and common measurements. Refit the same
classifier on the circular side. Bootstrap the paired source-minus-detector
difference on the elliptical side. This does not match the magnified image size
or prove physical origin. It is not independent confirmation.

The D-187 clumpy-source paired interval includes zero. Do not attribute the earlier
gain to ray tracing. See `results/p6/s3_detector_control_v1.json`. The public
replay checks the detector predictions and paired accuracy intervals against the
stored source comparison. The next useful control is prediction on a separate
image of the same source after checking the numerical resolution of both fits.

### D-188 | Predict light on the other side of the lens

Use a separate exploratory seed and the elliptical angular family, without added
mass perturbations. Compare smooth and flux-matched clumpy sources. Fit everything
on one detector half, leaving a gap at the centre at least as wide as the optical
kernel radius on each side. Mask before smoothing, initialisation, selecting
residual peaks and estimating any coefficient. Project extra positive components
through the fixed fit. Compare with the base prediction and the same projected
addition reflected vertically. This preserves its held-side energy and all pixel
values. Equal pixel weights keep this control exact. This measures squared error
in counts and emphasises bright regions. It is not a noise likelihood.

Sum losses over directions within each scene before taking the improvement divided
by baseline loss. Resample whole scenes. Require the configured mean gain, lower
paired limits above zero against both controls on clumpy images, limited average
harm on smooth sources, stability to fit-grid changes and converged fits. Keep all
folds, including those with no fitted source component near an opposite-side ray.
The geometric support count uses one exponential scale around an active centre.
A split alone does not identify two corresponding arcs. See the development plan
in `configs/p6_s3_cross_arc_v1.yaml`. The primary fit uses the finer grid.

### D-189 | Single-image response to a change of deflection

D-188 worsened opposite-side prediction on clumpy sources. Some one-sided fits
reached limits. Extra light from that procedure is not a correction to deploy.
See `results/p6/s3_cross_arc_v1.json`.

Use new circular training and elliptical evaluation templates. Fit the D-185
source-feature baseline again and augment it with the response to a softened
point and a family of uniform line deflectors. Include a radial slope contrast.
This targets the simulated vortex representation. It is not an astrophysical
model of an axion. Rotate deflection vectors for a control of equal dimension
and also test just the radial terms. No source or lens truth enters inference.
All standards and weights are fitted on training groups only. Each method has
the same logistic regularisation and the same matched scenes.

Measure change on clumpy sources against the source baseline. Require the
configured accuracy improvement, positive lower accuracy limit, a negative
upper Brier change limit, smooth-source retention, all class recalls above the
configured floor and no capped fits. Resample scenes in pairs. Separately check
against radial and rotated responses before attributing value to a line shape
or physical direction. See `configs/p6_s3_bending_v1.yaml`. This is exploratory
and cannot establish a detection or a ranking against external models.

### D-190 | Repeat the clumpy-source comparison with frozen readouts

D-189 passed its development screen. The simpler radial control deserves a
fresh comparison. No added value from the orientation scan on clumpy sources
has been established. See `results/p6/s3_bending_v1.json`.

Take all D-189 coefficients unchanged and evaluate on fresh elliptical
triplets. Repeat the original clumpy recipe and separately change the source,
the mass slope and both together. Keep the same image noise draws, placements
and mass perturbations across variants. Change the Einstein-normalised primary
lens from isothermal to elliptical power law while retaining the small angular
terms. Check positive convergence on sampled rings. These slopes stress the
approximation and do not represent a measured galaxy distribution.

Report paired accuracy and Brier intervals against the source-only measurements
with the original screen on the repeat and each stress condition. Inspect
recall separately by slope. Require all comparisons to clear their screens
without capped fits before describing broad robustness. Radial selection
originated after D-189. No confirmatory inference or tuning on this sample.

### D-191 | Test an extended halo separately from the original class labels

The frozen D-189 response improved the original clumpy comparison on fresh groups
but did not pass all D-190 stress conditions. See `results/p6/s3_profile_v1.json`.
That study still used point-mass populations and a simulated line. Use a separate
binary question here. Draw a truncated NFW perturber near each angular negative's
brightest pixel with parent mass before truncation. Keep the sky and photon random
draws paired. The true location enters the simulation and scoring only.

Fit on single noisy images and scan a fixed polar grid with one reference profile.
Remove the smooth lens and source directions from the response. Compare with also
projecting away light components selected from residual peaks. They are signed
linear nuisance directions. Calibrate separate whole-image maximum thresholds on
circular negatives pooled across both source types. Report achieved false alarms
on each elliptical family, paired net flags, localised recovery and changes in
net flags under the extra projection. Resample complete evaluation scenes at fixed
cuts. Keep nonconverged fits in summaries and report them. See the fixed parameters
in `configs/p6_s3_halo_scan_v1.yaml`. No detection claim from an individual score.

### D-192 | Learn which changes of the host should leave the label alone

D-190 found that a steeper primary lens could trigger the toy vortex label.
Use those spent development images as training material. D-191 is separate
binary evidence and supplies no labels for this experiment. Its pooled
threshold did not keep the same false alarm rate across source types.

Keep the original classifier and refit the same logistic readout on D-190's
isothermal images as a matched reference. Compare adding the corresponding
changed-slope versions and adding a squared penalty for logit differences
between each matched pair. Keep total example weight fixed between the new
fits. For standardised paired differences D and coefficient matrix B the
extra loss is penalty times the squared Frobenius norm of B D-transpose,
divided by two. Implement it by transforming the design with the symmetric
inverse square root of I + C times penalty times D-transpose D. Verify the
original objective gradient numerically. The augmented and penalised
readouts use the same standardisation and the same observations.

Use fresh development templates for evaluation. Resample entire scenes
within the assigned slope strata. For each new method require positive lower
accuracy and negative upper Brier change limits across the matched changed
profiles relative to both references. Also check retention in both original
profile conditions and false alarms and minimum recall separately within
each changed profile and source condition. Any capped fit vetoes advancement.
See `configs/p6_s3_invariance_v1.yaml`. Only the direct paired versus
augmented comparison can support a contribution from the extra penalty.

### D-193 | Public evidence tables for the profile experiments

D-192 did not clear the robustness screen. The paired rule improved probability
quality relative to the original but the accuracy interval includes no change.
See `results/p6/s3_invariance_v1.json`. Keep D-189 as a development reference only.

Reconstruct all classifier predictions in D-189, D-190 and D-192 from the public
measurements, weights and scales. Require the recorded class confusion matrices,
accuracy and Brier scores to agree. Print those results alongside the D-188 and
D-191 summaries. No private weights or model downloads are needed.

### D-194 | Separate a host-slope correction from changing the score scale

D-191's single threshold behaved very differently with and without source
knots. Test fresh groups with both source recipes and with the D-190 profile
changes. Retain the extended injection and location conventions, including
placement relative to each view's own brightest pixel. Compare the signed
knot adjustment against adding a local spherical power-law slope direction,
rescaling by remaining weighted residual RMS with a floor of unity, or both.
Each method calibrates its own pooled threshold without a source-type label.
A location is correct only if the maximum passes the cut and lies within the
configured radius. The slope approximation need not span a true elliptical
profile change. RMS standardisation can also downweight actual halo signal.

Average the paired localisation and false flag differences over matched views
within each lens. Resample lenses within slope assignment. Require an upper
limit on the observed false flag rate in every view, an upper-mass localisation
gain with positive lower paired bound against the signed knot adjustment,
a positive lower limit over scaling alone and no capped fits. See
`configs/p6_s3_scan_control_v1.yaml`. These are exploratory criteria only.

Preflight also requires the false flag ceiling in each changed-slope stratum.
Only a direct comparison against the slope-only arm can attribute gains to
the extra scaling. No control separates the change of injection position
from a change of slope across views. Method comparisons within views are paired.

### D-195 | Plot the paired result beside the profile split

The combined D-194 search met the developmental criteria. The benefit was
concentrated in high parent mass and smooth sources. See
`results/p6/s3_scan_control_v1.json`. Keep the binary search distinct from
the D-190 classifier. The latter's evidence figure pairs the average accuracy
gain with class-specific false alarms split by density slope. Reconstruct all
decisions from stored features and weights before plotting. Use Wilson intervals
for the binomial false rates and the recorded paired intervals for accuracy.

### D-196 | Lock the search before changing the placement prior

D-194 made the strongest localisation gains on smooth sources for the larger
injection. Test that case on new groups. Lock all the previous thresholds,
scan positions and halo templates. Each group gets one negative and the same
extended halo placed near a bright pixel or uniformly in area within a fixed
annulus. Keep concentration, truncation, base lens, source and random draws
matched between placements. The random position is shared across the source
and slope variants. Peak placement remains specific to the source and slope.
Report every view separately. All injected cases enter the denominator.

Compare localisation against the brightest observed pixel using the same flags.
A localisation gain near the peak alone could simply reflect the placement rule.
For the uniform placements report paired intervals against the brightness rule
and all scan controls. Keep all groups, including inaccessible locations and
any fit limits. Treat the result as a development replication with no population
or physical detection claim. See `configs/p6_s3_placement_v1.yaml`.

Preflight adds localisation among geometrically accessible injections and a
simulation-only comparator. Keep each positive flag but point to the best
position from the corresponding negative image. Neither placement truth nor
the negative companion enters the actual scan.

### D-197 | Rebuild the blind-scan tables and retain both placement controls

Recompute all D-194 cutoffs from the circular negatives. Check the grid, parent
digest and mass convention before replaying D-196 with the same cutoffs. Rebuild
the detected and correctly located counts directly from recorded scores and
sky positions. Show the brightest-pixel and paired-negative comparisons alongside
the actual search. The latter control is available in simulations only. Use
the unconditional denominator, including inaccessible injections. Report all
source types and both placement rules in `docs/generated/P6_scan.md`.

### D-198 | Show position dependence alongside false alarms

The locked D-196 scan found extended halos in smooth sources even with random
placement. Its localisation was weak with clumpy sources. The figure shows
absolute counts and marginal Wilson intervals for search and brightness
locations using the same detections. The false alarms use matched negative
views. Only paired intervals in the linked tables assess method differences.

### D-199 | Separate the location error from the flag decision

In spent D-196 predictions the winning position often lies near the true
halo even when a smooth source misses the cut. This is less common with
bright knots. Test a cutoff split by the remaining noise-weighted scatter.
Choose the split after inspecting D-196 and record it in
`configs/p6_s3_residual_cuts_v1.yaml` before fresh draws. Use only the fitted
image to assign the bin, independently for each negative and injection.
Compare a pooled cut to separate cuts with the same empirical calibration
budget on the original D-194 negatives. Keep the historical joint cut as
a reference. These cutoffs have no distribution-free guarantee.

Test fresh groups with uniform area placement and both parent masses at the
same coordinates. Keep every group. The primary comparison averages upper
mass localisation over paired views within each lens, then resamples lenses
within slope assignment. Require a positive lower paired bound over pooling,
no capped fits and the configured observed false flag ceiling in each view.
Show separate slope counts, wrong locations and correct but unflagged maxima.
No retuning on these groups. This development comparison cannot qualify a
model for the sealed exam.

### D-200 | Replay the residual-cut evidence

The split recovered many smooth-source injections, but the changed-slope
false flag rate failed the screen. Clumpy-source localisation remains poor.
Keep the result as exploratory. Recompute the thresholds and all group
statistics from public scores in `scripts/s3_residual_report.py`. Report the
best possible recovery using any cut with the winning positions unchanged.

### D-201 | Calibrate against difficult negatives in each simulated view

Use D-199 as spent calibration data. The earlier cut transferred poorly
from circular angular perturbations to elliptical ones under changed density
slopes. The new library includes the evaluation family's angular shapes.
This tests matched calibration, not transfer to an unknown population.
Only negative maxima enter calibration. In each residual bin take the most
conservative threshold across nonempty calibration views, with the allowance
in `configs/p6_s3_matched_cuts_v1.yaml` rounded down within each cell.
The allowance leaves headroom below the development ceiling. Empty cells
give no guarantee. Give the new pooled rule the exact same total number
of empirical flags. At prediction time neither rule knows the view.

Freeze the cuts before fresh draws. Retain the same paired comparison and
screen from D-199. Additionally require a reduction from the old split in
false flags on smooth sources with changed slopes. Keep small halo and
clumpy-source failures visible regardless of that decision. Changes to
calibration set and allowance are bundled. No attribution to either alone.
Use this as exploratory development only.

### D-202 | Check localisations against the matching halo-free image

The D-201 screen passed on these development groups. The benefit was
confined to the larger parent mass on smooth sources. Neither clumpy view
showed useful recovery. Keep the search as a development reference only.
Replay the split and pooled calibration budgets and decisions. Also count
correct locations where the paired negative did not trigger. This extra
diagnostic was added after seeing the result. It cannot be used for
selection or as a survey detector. Record fit boundaries separately.

### D-203 | Plot both masses alongside the false alarms

Use the public matched replay to plot the earlier split, the new pooled
rule and the new split on identical groups. Show the less successful lower
mass and the matched negatives beside the larger mass. Wilson intervals
describe each rate marginally. Use the paired replay for the mean difference.

### D-204 | Fit compact light and the foreground deflection together

The D-201 halo template used only the host brightness gradient. A joint fit
can use the deflection of bright source knots too. Implement this as a bounded
nonlinear fit with a radial power-law correction, retaining the angular basis.
Add positive exponential components at peaks of the smoothed residual, refitting
all positions, amplitudes, host and lens parameters each time. A detector
control uses the same stopping rule and parameter allowance, with the additional
light fixed in image coordinates. An ablation uses the complete source fit and
Jacobian but only the host gradient in the halo template. Keep the D-201 scan
grid and its calibrated decision unchanged as reference.

Use the earlier D-199 images without injected halos for calibration. Check the
image hashes. Match the D-201 count of flags within each original residual
band. Calibrate each whole-image maximum before the new groups. Retain all
images, even if optimisation reaches a bound or limit. Keep the halo position
uniform in area and shared across parent masses and views.

The key outcomes are correct positions before the cutoff and correct flagged
positions at the lower mass on clumpy sources. Average matched views within
lenses and bootstrap lenses within slope assignment. For the source fit require
positive lower bounds on position gains over both reference and detector,
and on flagged location gain over reference. Guard smooth upper-mass recovery,
observed false flags in each view and the incidence of capped fits with
`configs/p6_s3_joint_v1.yaml`. All intervals condition on the fitted cutoffs.
These are exploratory checks. Repeated method development precludes interpreting
them as a confirmatory test.

### D-205 | Transfer unchanged rules to observed galaxy shapes

D-204 improved raw position accuracy for the smaller halos in clumpy sources.
The lower bound for flagged recovery touched zero. The full development
screen failed. The improvement for the larger mass motivates a transfer
check. Keep every threshold and image-fit choice unchanged.

Use GalSim COSMOS stamps from the existing development validation pool and
their smooth twins. The pool has been used in earlier phases. The present
scan has no trained encoder and its calibration used only analytic sources.
No claim of project-wide unseen galaxies is justified. Check the local file
manifest, use each identifier once and skip duplicate IDs before scoring.
Pair position, lens, rotation and noise draws. Keep the primary radial profile
isothermal, with the same elliptical angular perturbations. Test both masses.
Save the stamp hash and source ID without redistributing the underlying data.
Require no new fit or selection on these images. This diagnostic uses real
source morphology in simulated observations, with no observed halo labels.
See `configs/p6_s3_joint_cosmos_v1.yaml`.

### D-206 | Stress lower-mass locations under source and sampling changes

D-205 failed on observed galaxy morphologies and struggled on the smooth
twins too. The initial clumpy source family closely matches the fitted one.
On fresh groups, pair it with D-190 variations of source size, ellipticity,
knot count and flux share. Keep both main-lens slopes, the same position,
noise streams and halo parameters. Raise the simulation sampling for all
views. Retain the D-204 thresholds only at the original fitting resolution.
Compare positions before any flag at a finer fitting resolution on the
identical pixels. The fine search is uncalibrated. A correct position
there is only a diagnostic. Report all capped fits. See
`configs/p6_s3_joint_stress_v1.yaml`.

Primary descriptive contrast is the change between recipes in the raw
position gain of the joint rule over the D-201 reference. Compare host
and full gradients separately. No method selection on these groups.

### D-207 | Replay joint fits and stress the cutoffs

The source variation test did not establish reliable smaller-halo recovery.
Replay the counts and paired intervals using public scores. Report the host
gradient control separately. Include fit limits and active bounds by view
and mass. After the main test, check the stability of full-gradient recovery
by deleting each calibration lens in turn across all views. Keep each
original residual band's allowed count fixed. These ranges describe local
sensitivity to individual calibration groups. They do not include variability
from a new calibration population. Keep the previous decision unchanged.

### D-208 | Show where the new method stops transferring

Plot the joint and earlier searches on identical images. Retain the smaller
mass and false alarm columns. Separate analytic sources from the paired
COSMOS and smooth twin views. Show unconditional rates and marginal Wilson
intervals. The full table includes the additional controls and paired
uncertainty for differences. No external performance comparison is implied.

### D-209 | Separate true image changes from model error

On the spent joint and transfer groups, rerender noiseless pairs and
require every noise-added image hash to match. Use the saved halo-free fit
for its parameters and weights. Verify its residual scale. Compare the
true change in light after removing the local fit derivatives with the
projected template at the grid point nearest the true position. Also
compare the absolute mismatch between the fitted halo-free image and the
noiseless halo-free simulation along that direction. This uses truth,
conditions on a fitted nuisance space, and ignores active bounds. It is a
post hoc error analysis only. It cannot estimate a detection limit.

### D-210 | Profile a pixelised source correction at a fixed fitted lens

D-209 motivates allowing more flexible galaxy structure. Starting at the
joint fit, allow a signed source correction on a regular grid with bilinear
interpolation and a quadratic amplitude penalty. Recompute the expected
response after profiling out this space and the local unpenalised fit
Jacobian. The halo template and ray positions stay at the joint fit.
Compare with the same number of additional detector-fixed coefficients
spanning the image and with no extra grid. Use the same projected residual
scale convention for all arms. Recalibrate all maxima on earlier D-205
negatives with equal total empirical flags. This changes the operating
point of the baseline. Do not compare rates across runs as if fixed.

Use new galaxy identifiers in the existing development pool and smooth
twins. Freeze settings before evaluation. Compare flagged lower-mass
localisation on COSMOS sources against both controls, requiring positive
lower paired bootstrap bounds and the configured false flag ceiling in
each view. Show both masses, raw positions, the fit diagnostics and how
much of the template remains after profiling. Resample galaxies. No
inference about unseen populations or formal detection significance.
See `configs/p6_s3_grid_v1.yaml`.

### D-211 | Retain the failed recovery test and inspect source flexibility

D-210 reduced image mismatch but missed the smaller simulated halos.
Report correct locations before flags, actual recovery and the remaining
template curvature side by side. A detector grid can explain a large
amount of light while absorbing most of the template. Check calibration
and fresh galaxy separation from public records in `scripts/s3_grid_report.py`.

### D-212 | Let the halo bend the fitted brightness correction

D-210 held the halo template at the analytic fit. Now add the negative
gradient of the fitted bilinear correction, projected through the same
optics and detector sampling. Keep the unpenalised nuisance derivatives
and penalty unchanged to isolate the template change. This is a local
approximation. It does not update the main lens after fitting the grid.
Test the sign and the zero-padded edges by finite differences. Keep the
earlier empirical budgets and verify the comparator thresholds. Exclude
the D-205 and D-210 galaxy IDs. On fresh groups require positive paired
lower bounds for lower-mass COSMOS flagged locations over all previous
arms and the same false alarm guard. Keep the larger mass descriptive.

### D-213 | Show where the search points and which positions survive calibration

Replay D-210 and D-212 separately. Check parent hashes, galaxy separation,
earlier cutoffs and paired results. Use the same galaxy denominator before
and after requiring a flag. Plot marginal Wilson intervals for context,
using the paired contrasts in the reports for method comparisons.
The updated response did not establish better lower-mass recovery.
Keep the original grid as a development reference. No model advances.

### D-214 | Reconstruct nonnegative light when testing a low-mass candidate

Keep the original source grid as a reference. Fit nonnegative total light
with a fixed neighbour penalty. Rank the same trial positions by the local
response after projecting out lens derivatives. Refit a shortlist with a
bounded, nonnegative deflection strength. Use the same starting solution,
bounds on shared parameters and continuation budget under both hypotheses.
Retry the null from the winning alternative. Record bounds and incomplete
fits without removing them. The score is an empirical ranking statistic.

Calibrate each search on separate COSMOS negatives with a matched alarm
count. Use random-area lower-mass injections on new COSMOS galaxies and
their smooth twins. Require positive lower bounds for paired flagged
location gains over both controls on COSMOS, plus the configured empirical
false-alarm and incomplete-fit guards in each view. Bootstrap galaxy IDs
conditional on calibration. Inspect sensitivity to calibration omissions.
All rules are exploratory and fixed in `configs/p6_s3_positive_v1.yaml`
and `scripts/s3_positive.py`. Exclude the smoke-test galaxies. Run the
sparse, CPU-based solver on a private Kaggle worker with verified inputs.

### D-215 | Audit all fitting stages before accepting a recovery result

Independent review found that the D-214 incomplete-fit check covers the
positive model on the evaluation set only. Preserve that original result.
Before reading the output, add a stricter guard covering calibration and
the joint initialiser as well as every continuation. A failure of either
guard blocks advancement. Report an extra sensitivity table treating
any incomplete fit as an abstention at the original threshold. Keep all
images in the denominators. Exclude zero gain from eligible locations.
Retain the shortlist diagnostic and report leave-one-out calibration
ranges. Successful solver status does not establish tolerance stability.

### D-216 | Separate shortlist misses from lost candidates and false locations

The true injection coordinate is known in simulation. Use it only after
scoring to count nearby positions retained at different shortlist lengths
on both the injected image and its matched negative. Summarise the fixed
search as a sequence of mutually exclusive outcomes. Give the same
galaxy one vote in uncertainty intervals for the difference in shortlist
coverage. Wider lists measure availability only. They have no calibrated
cutoff. Do not promote or tune a detector from these counts.

### D-217 | Test one image-relative peak score on spent position maps

The spread of the preliminary response across positions varies sharply
between images, and the largest refit gains on calibration negatives
often reach the template strength bound. For an exploratory diagnostic,
standardise each preliminary maximum by subtracting the mean and dividing
by the population standard deviation across that image's trial positions.
Count flags with a whole-image empirical threshold at the same calibration
budget. No spatial independence or Gaussian tail assumption. Retain all
images, including failures, and show how often the no-halo twin also
flags. This reuses D-214 and cannot promote a method. The fixed relative
rule needs fresh data and more iterations before any claim.

### D-218 | Check saturation and account for inspecting several list lengths

Independent replay confirmed the original counts and flagged saturation
of the calibration tail. Show the strongest calibration negatives through
the cutoff and every evaluation flag, including constraints and solver
status. On the preliminary lists, add two-sided exact discordant-pair
checks for each nontrivial length in both views. Use Holm across this
collection. The geometric full grid is deterministic. These checks are
post hoc and do not correct for choosing this experiment after earlier
searches. They cannot establish a detection. The fixed relative rule from
D-217 also misses the alarm guard and will not advance.

### D-219 | Refit the same images with longer limits and a smaller template

Run a sensitivity check using the already spent D-214 images and
identical software pins. Require exact image hashes. Increase iteration
limits on the nuisance fits and continuations. Use the earlier template
with these limits as a control. In the targeted arm recompute the full
truncated halo deflection at the lower parent mass, leaving the assumed
concentration and truncation fixed. Allow moderate variation in strength
but disallow the much larger multiplier used by the broad search. Verify
that the arms have identical initial fits. This contrast changes both
profile and strength range. It cannot isolate which matters.

Use the same positions, neighbour penalty, shortlist size, calibration
budget and tolerance. Count failures at any stage, on calibration as
well as evaluation. Report the raw and completed hits and quiet recoveries
at each method's cutoff. No dropping failed images. No fresh evidence or
advancement from this rerun, irrespective of its outcome. See the locked
settings in `configs/p6_s3_strength_v1.yaml`.

### D-220 | Share the no-halo fit across the paired searches

The initial Kaggle attempt at D-219 stopped during calibration because
the two initial solutions differed. The amplitude was fixed at zero but
the optimiser still received a template-dependent gradient in that
coordinate. The discrepancy reproduced on locally rendered inputs.
Set the entire deflection field to zero for all null solves. Compute the
initial state and the independent null continuation once per image, make
the arrays read-only, then give the same state to both searches. Keep
the retry from each winning candidate separate. Check the fitted vector
digests and residual scales, and record the projected gradient in scaled
optimiser coordinates. The gradient is diagnostic only.

Keep the original COSMOS hash check. Local renderings differ from the
archived Kaggle bytes, so use the same private Kaggle environment for the
comparison. Reuse the original script and result name only because the
failed attempt produced no result. The earlier D-214 record stays fixed.
A comparison with D-214 now changes both the null implementation and
iteration limits. The extended and targeted methods share the correction.

### D-221 | Replay both searches and distinguish convergence from detection

The public replay verifies the pinned revision, parent hashes, scene
identity, common starting and continued null fits, rankings, strengths,
cost reductions, cutoffs and failure counts. D-219 does not rescore the
older signed grid. Require its fields only when verifying the original
D-214 record. Report the projected step at the winning fit as a diagnostic
in the scaled optimiser coordinates. Preserve the status-based guard and
the original denominators. Count changed positions only where both
methods returned a positive gain.

### D-222 | Measure changes to the position map in simulation only

Before reading the corrected comparison, define a paired diagnostic for
the preliminary response maps. Compare the blind maximum to the maximum
after subtracting the matching negative map. Check every unrelated
negative as a descriptive control. Keep the recorded localisation radius,
positive maxima, full denominators and paired galaxy resampling. The
target coordinates enter scoring only. These maps come from the same
earlier groups and shared noise. There is no matched negative in the sky.
This cannot establish individual detection, a physical sensitivity limit
or a method suitable for survey use.

### D-223 | Display paired scores at their own method cutoffs

Plot the negative companion on the horizontal axis and the injected
image on the vertical axis. A point represents a galaxy pair with
shared noise draws. Divide both scores by the corresponding calibration
cutoff. Use the injected position only to mark spatial agreement.
The shaded region alone is insufficient for recovery. Show the
completed quiet hits and the total negative flags below each panel.

### D-224 | Cross the noise draws to inspect the paired location signal

The simulation-only subtraction partly cancels noise. Repeat the
preliminary extended search on local renderings of the same COSMOS
development scene parameters. Use both noise draws in each galaxy,
once matched to a halo-free image with the same draws and once crossed
with the other draws. Compare to the blind maximum and the difference
of two halo-free maps. Bootstrap whole galaxies after averaging the
noise repeats within each galaxy. Keep failures in the denominator.
Each image is fitted independently. Score only positions, without
threshold selection. No claim of recovery from a single observation.

This is a separate local experiment. Check exact IDs, foreground hashes
and rotation. Allow machine roundoff on the angle-derived positions
and profile draws. Reproduce the initial local image bytes internally
and hash all new observations. Local and Kaggle source rendering differ
at the byte level. Do not combine maps across environments. The earlier
Kaggle comparison still requires matching image hashes.

### D-225 | Retain the independent-noise check and separate its interpretation

Replay the crossed contrasts from archived maps after verifying scene IDs,
foreground hashes, physical coordinates and parents. The gain relative to
the blind search disappears on average when the noise is independent.
Retain the comparison with halo-free differences as a distinct diagnostic.
Do not infer equivalence or treat simulated subtraction as an observable.

### D-226 | Test sensitivity by position on fresh development galaxies

Before evaluation, use the committed sensitivity configuration and the
earlier low-mass instrument and search geometry. Exclude the prior COSMOS
location groups and smoke galaxies by ID. Fit from scratch per observation.
Historical classifiers used this pool. No weights, labels or predictions
from those classifiers enter this experiment. Reserve different galaxies
for calibration and evaluation. Use independent noise for each observation.

Compare the small-template lens-only screen, a screen that also allows
source-light adjustments, and a score accounting for predicted response
at the template strength. Use each image's maximum. Apply the inherited
strict calibration fraction to whole negative images before evaluation.
Primary exploratory contrast is weighted versus screen for correctly flagged
locations on uniform-area injections. Bootstrap whole galaxies for paired
differences. Require positive lower interval, acceptable negative flags and
solver completion under inherited limits before proposing a replication.
Keep misses and incomplete fits in totals. Report completed hits separately.

Secondary comparisons rotate the injection at fixed radius to the steepest
smoothed image gradient, or increase concentration to the upper endpoint
at the original position, preserving physical truncation radius and parent
mass. Position choice uses noiseless light only for simulation design. Check
the halo-free fitted response at the nearest search point against recovery.
Report negative-image location controls with the same positive flags.
All secondary comparisons are exploratory. No new sealed data or model selection.

### D-227 | Account for local errors on a second fresh sample

D-226 did not improve random-area recovery. Some halo-free companions
already point to the injected locations. Test a local variance adjustment
on a new split that excludes all D-226 calibration and evaluation galaxies.
Keep the earlier filters as paired controls. Use smoothed squared residuals
in noise units, floored at detector variance, to repeat the lens projection,
source regularisation and scoring under the same spatial weights. This may
suppress real features. It is a data-dependent ranking, without a Gaussian
significance interpretation.

Use the D-226 design and screen with local_weighted minus weighted on
area injections as the primary exploratory difference. Show all controls,
including the lens-only screen. Count alarms on independent negatives.
Use the same simulation-only location diagnostics as before. No threshold
updates on evaluation images, new classifier training or sealed access.

### D-228 | Separate where to look from whether to flag

D-227 failed the random-area improvement criterion. An exploratory look
at the unconditional location guesses from both experiments suggested a
possible signal at sharp edges. These experiments motivated the choice
and are excluded from this repeat, including their calibration galaxies.

Before generating new images, fix the original weighted filter and edge
placement. Compare the nearest winning guess with the guess from the
independently noisy halo-free companion at the same truth coordinate.
The location criterion requires more gains than losses, a two-sided exact
McNemar p below the configured alpha, and the inherited numerical guard.
Retain all groups. Separately report the difference in net advantage
between edge and area, bootstrapping whole galaxies, and the inherited
alarm checks. The latter remain mandatory for any detection claim.
The repeat is exploratory development, outside the preregistered tests.

### D-229 | Audit the location result separately from detection

The position-only repeat met its decision rule. Decline to promote
the detector because the separate random-placement recovery test failed.
The archived reports now include an exploratory median split by predicted
response to address a review gap. The figure selects a middle-ranked map
without looking at the injection outcome. The pixel replay reconstructs
selection, geometry, physical profiles, noise, digests and failed-fit
status using the local simulation environment. The activity report reads
a pinned git history and counts author dates in India, without inferring
working time. See [review](audits/P6_sensitivity_review.md).

### D-230 | Compare conjugate rays within one exposure

Use the prior weighted screen as reference. Test a contrast between
distinct pixels mapped near the same background position, with opposite
image parity under the inferred lens. Match mutual nearest neighbours,
require separation relative to the optical blur, difference model residuals
in flux units and propagate detector noise. Apply the same difference to
the blurred lens and halo derivatives. Project out lens changes and rank
the template by its reduction in Student loss. The scrambled control rolls
the second indices by half their length. It keeps the same marginal pixel
sets while disrupting geometry. See the conjugate config for fixed scales.

Use the previous design, new seed, and exclude all prior development
location and calibration groups. Lock whole-image cutoffs separately
before evaluating. Primary screen is arc minus weighted correctly flagged
locations on random-area injections, with positive lower paired bootstrap
bound and inherited negative and numerical guards. Also report other
placements, quiet hits, pair counts, unthresholded maxima and the scrambled
control. Require improvement over scrambled pairs before attributing a gain
to correspondence. These are exploratory checks. Retain all fit failures.
Only prior images were used in implementation checks. Use the Mac GPU
for matching and Student scores. The shared double-precision nuisance fit
and rendering stay on the Mac. Keep sealed sets closed.

### D-231 | Audit paired pixel geometry and measure signal lost in the contrast

The primary random-area detection criterion failed. Keep that result.
Replay the same images to compare each GPU map against an independent
double-precision projection and check all pair choices. Report the effect
of halving the source tolerance as a post hoc diagnostic with its own
negative calibration. Using only the negative fit, propagate each known
noiseless perturbation through the contrast and lens projection. Compare
the remaining norm with the projected model mismatch in the true signal
direction. This oracle calculation explains losses and is unavailable to
a detector. The extra replay is for diagnosis only.

### D-232 | Preserve common light and unpaired pixels

D-231 found severe signal loss from differencing and removing flexible
lens terms. Keep the earlier match and add its orthogonal complement
for each pair. Pass unpaired pixels through unchanged. This preserves
the full noise-scaled signal norm before projecting out lens changes.
The Student loss is coordinate dependent. Compare it to the same loss
on original pixels and on rotated, scrambled pairs. No selection of
a preferred method from the evaluation results.

Use a disjoint development cohort excluding every D-230 galaxy.
Calibrate whole-image maxima as before. Primary screen is basis minus
weighted on random-area correctly flagged positions with inherited
paired bootstrap and numerical and negative guards. Check the original
arc contrast and the additional controls descriptively. A contribution
from matching needs support over both unrotated and rolled controls.
No adjustment to the original detection or location decisions.

### D-233 | Keep the earlier reference and separate location from discovery

Neither multiple-image variant improved correctly flagged positions in
the primary comparison. The first lost substantial physical signal. The
second retained all input components yet ranked injections close to chance
against other galaxies. Do not promote either. Use the [paired comparison](generated/P6_conjugate.md),
[signal replay](generated/P6_arc_replay.md), [basis results](generated/P6_arc_basis.md)
and [ranking check](generated/P6_basis_summary.md) together.
The next diagnostic should isolate template direction and location error
on spent data. No new sealed evaluation or phase change.

### D-234 | Separate grid spacing from template and reconstruction error

Use only spent D-230 evaluation groups. Recreate all images and verify
their original fitted parameters and nearest-position weighted scores.
At fixed negative fit compare the nearest grid, exact coordinates,
exact coordinates with the injected halo profile, finite deflection
at those parameters, and the true noiseless change. Include a smoothed
gradient at the exact location with the standard profile. Measure
direction after projecting out lens derivatives and response after
accounting for flexible source light. Compare absolute model error
along that direction to the projected signal. Refit each injected
image separately to examine the effect of adding its exact position
to the weighted search. Keep the old cutoff solely as a diagnostic.
Bootstrap whole galaxies. All exact-position tests use privileged
simulation information and cannot establish detector performance.

### D-235 | Compare a penalised score and a finer grid independently

D-234 finds that location changes matter for alignment. Even the exact
position fails to clear the old cutoff for random-area targets. Review
identified a position-dependent scale in the old weighted surrogate.
Remove the scale by using the decrease in the minimum penalised
least-squares objective at unit strength, divided by the same global
variance adjustment. Verify against direct minimisation and retain
the previous surrogate as a control.

Use the inherited low mass, instrument and placements. Subdivide each
radial and angular interval according to the new config. Reuse the
original templates in double precision on the common positions. Use
the Mac GPU for the dense optical response and check relative agreement
with the original on every image. Cross both scores with both grids.
The primary exploratory comparison is corrected fine versus old coarse
correctly flagged random-area positions. Keep the D-226 paired interval,
negative and numerical guards. Recalibrate all maxima on separate
negatives. Report edge and compact recovery, the two single changes
and ranking across different galaxies as secondary diagnostics.
Exclude every earlier location cohort. Never supply coordinates or
a matched companion to the search. Keep v3 sealed.

### D-236 | Retain the negative comparison and isolate signal loss

D-235 improved proximity for random placements without increasing
successful detection. Keep all comparisons and the old reference.
The revised score is a valid local penalised improvement. It has no
demonstrated recovery advantage here. Treat all groups as spent.

On D-234 fits, compute a post-hoc upper bound on the old signal-only
score by completing the square in amplitude. Compare free directions,
directions orthogonal to lens changes and individual source-adjusted
directions. The reference cutoff stays fixed solely for interpretation.
See [the derivation](research/P6_direction.md) and
[the review](audits/P6_direction_review.md). Next check prediction
in withheld arc regions on spent images, with halo-free controls.
Keep the sealed ladder closed.

### D-237 | Can scores elsewhere predict a false peak?

Use archived coarse weighted maps only. This quick control masks nearby
candidate scores, not the underlying pixels. The original fit saw the
whole image. Use earlier location calibration negatives to estimate a
mean map and a Ledoit-Wolf covariance. Predict each coordinate using
only coordinates farther away than the existing localisation tolerance.
Compare the original, mean subtraction and distant prediction subtraction.
No variance rescaling. Calibrate maxima per method on D-235 calibration
negatives. Reuse D-235 evaluation galaxies for exploratory comparisons.

Inspect squared prediction error on evaluation negatives against mean
subtraction, then paired random-area recoveries, negative alarms and
ranking. Bootstrap whole galaxies. A real halo can also affect distant
scores, so subtraction can lose signal. No blind confirmation, no new
galaxies and no promotion. Keep the masked-pixel check separate.

### D-238 | Predict a hidden aperture on spent random-area galaxies

Supply the injection centre to both the negative and independently noisy
injected member of each D-235 evaluation pair. Fit a smooth initial source,
then the flexible nonnegative galaxy and lens without a halo. Compare
all pixels against pixels outside an aperture and optical guard. Exclude
the aperture before estimating any fit input. Set the guard so fit and
scoring pixels share no pre-blur cells in the adopted optical operator.

Apply a finite nominal halo to the reconstructed light at the supplied
centre. Score only inside the aperture by the decrease in squared residual
loss using the predicted no-halo variance. Compare injected versus negative
ordering across different galaxies as primary, with paired galaxy resampling.
Also report matched ordering, errors on negatives, predicted change versus
true change, and incomplete fits. Keep all pairs. This is a post-hoc probe
of the fit, with no location search, detection threshold or promotion.

### D-239 | Resolve equality at the distance boundary

Review found coordinates at mathematical equality passing a strict
floating-point comparison in D-237. Keep that archive. Add a numerical
guard of the grid agreement tolerance to the admissible distance and
rerun on the identical groups. Treat the guarded version as the intended
exclusion and report both. The diagnostic remains exploratory.

### D-240 | Match the brightness prior and mask-edge variance

Independent review found that zero-filled mask neighbours could lower
the smoothed noise estimate, and that the brightness normalisation
affected the source penalty. Repeat D-238 without changing any galaxies
or apertures. Divide the smoothed masked counts by the smoothed mask
where supported. In both fits scale the nonnegative reconstruction
using the maximum outside the guard for that exposure. Keep the earlier
angular-fit behaviour as default for all prior analyses. Require identical
normalisation within each comparison. Verify optical separation at
every archived centre. Report both versions as exploratory.

### D-241 | Share source uncertainty across distorted images

Repeat the D-240 exterior fits with the same supplied random-area
positions. Verify pixels, exterior fit hashes and the original scores.
Use a local quadratic approximation to the exterior source fit with
the same neighbouring-node penalty and per-exposure brightness scale.
Propagate the uncertainty into the aperture and subtract the predicted
exterior response to a finite halo from its direct patch effect.
Do not change any mask or remove a galaxy.

Primary diagnostic on negatives is predictive loss per patch pixel
including the log determinant, shared source versus detector noise and
versus separate source deviations by orientation. The baseline fitted
galaxy stays common. Split the deviations before integration and blur.
Check noise-scaled errors, uncertainty versus error and overlap with
oppositely oriented exterior rays. Repeat with only free nodes, joint
lens derivatives, diagonal covariance and without halo compensation.
Secondary measures are fixed-strength and unit-direction cross-galaxy
ranking, paired by galaxy as in D-240. Test a blind development detector
separately before drawing any detection conclusions. No sealed data.

### D-242 | Blind joint search and a separate targeted repeat

D-241 improved predictive loss versus detector noise, but splitting
orientation deviations lowered mean loss further. Joint fixed-strength
ranking merits a repeat on new galaxies. Freeze the following exploratory
comparisons before generating any new scores. Select using the inherited
exclusions plus every D-235 galaxy. All earlier groups are spent.

Blind search. Supply only an individual noisy exposure. Compare the
original weighted search with a local joint lens and shared source
profile on the original grid. Use a finite deflection through the
fitted source. Retain the gradient prior on the adjusted light itself.
Use the inherited global residual variance scaling and separate
negative calibration of whole-image maxima. A direction-only comparison
is secondary. Primary is the paired change in correctly flagged and
located random-area injections, joint versus weighted. Keep D-235
false alarm and fit guards. Report edge and compact placements, negative
companion control and ranking separately.

Targeted repeat after blind maps are saved. Supply the random-area
position to each member of the new evaluation pairs. Repeat the D-241
exterior comparison of joint versus noise fixed-strength cross-galaxy
ranking with whole-galaxy paired intervals. Require a positive lower
limit and the inherited fit guard. Check shared versus split loss
on negative exposures and report Z as secondary. The known-position
comparison cannot certify blind detection. No tuning across the two
analyses. Do not open the sealed ladder.

### D-243 | Targeted comparison after the blind archive

Use the comparison locked in D-242. Rebuild the blind observations and
verify their hashes. In the targeted repeat use the random-area coordinate
for its own exposure and the companion, fit only exterior pixels and
retain every outcome. The same exterior normalisation, angular guard,
source prior, exposure-specific noise and local uncertainty alternatives
apply as in D-241. No blind score is an input to the targeted ranking.

### D-244 | Check local physical feasibility

Review of the blind method identified a risk from unconstrained local
adjustments after a constrained fit. On every joint evaluation alarm,
recompute the winning profile from explicit augmented least squares with
the gradient penalty. Use reference optical integration and check each
right-hand side separately. Report source negativity and lens bound
violations for both the adjusted null and halo model using the original
bound tolerance. Do not discard or reclassify any alarms.

### D-245 | Refit flagged positions with physical bounds

Both adjusted models violated the source floor at every joint alarm.
For diagnosis keep exactly those candidate locations, solve the same
quadratic with the original lens and brightness bounds in both arms
and bound the optimisation gap. Verify on small independent active-set
solutions. No thresholding, post-selection detection claim or removal
of existing outcomes. Full recalibration and new evaluation would be
needed before changing a detector.

### D-246 | Attribute the largest blind scores on the previous evaluation scenes

At the D-242 winning position and nearest random-area position, split
each score into noise, noiseless injection, changes from integrating the
same fitted light at the simulator sampling and padding the detector
edge, remaining image mismatch, source penalty and template cost.
Use every negative and random-area exposure, verify the parent image
and fit hashes and require the components to sum to the archived score.
This is algebra at the selected fit. It does not identify a causal
effect or recalibrate a search. Keep truth out of the original ranking.

### D-247 | Check numerical optimisation using rectangular QR

An independent reviewer found an ill-conditioned example where the
normal equations understated the remaining optimisation gap. Add
that regression case. Rebuild the same augmented matrices and bounded
solutions, factor the column-scaled rectangular designs with QR, and
compute the projected gradient gap with the triangular factor. Check
the solve and conditioning, keep the original archive and report the
comparison. Both estimates remain subject to floating-point error.

### D-248 | Separate image coverage and main-lens mapping

Use the spent D-242 evaluation negatives. A single-scene engineering
check suggested that the finite source grid might clip the galaxy.
Compare both field widths at fixed node spacing and regularisation per
edge. For each, fit nonnegative light to the noisy exposure at the
previous mapping, true mapping, true deflection with fitted translation
and an unconstrained isothermal projection over the search annulus.
Keep detector weights fixed. Verify simulator counts and the earlier
signed mismatch at every selected peak. Use the clean target only to
diagnose weighted error and the component along the old search direction.
Compare paired differences across galaxies. Store interleaved batches
to bound runtime. No detection claims, threshold changes or new data.

### D-249 | Widen the source throughout the blind fitting procedure

An engineering check of the wider fit used the same spent scene as
D-248. Repeat the complete D-242 scan on every old calibration and
evaluation exposure. Start from the original analytic estimate, then
jointly refit the lens and a wider light grid at the same spacing.
Change only the node count in the reconstruction. Retain the weighted
method's separate correction basis. The local score approximation
still permits signed adjustments. Use the Mac GPU for the optical
cross-check and sparse solvers for the fits. Save calibration first,
then interleaved evaluation batches under its hash. Compare nearby
peaks, false alarms and thresholded recovery with separate calibration
for each method. Use paired galaxy resampling at fixed cutoffs for
the primary random-area joint method. Reused images cannot confirm
an improvement. Defer any new development sample until review.

### D-250 | Check calibration sensitivity and competing peaks

On the same development archives resample the calibration negatives
and evaluation groups independently with shared draws across methods.
Recompute the strict order-statistic cutoffs and compare paired changes
in false alarms and hits. For the random placements separate the best
nearby and outside scores at the same coordinates in injected and
negative exposures. Compare the margin changes between those exposures
and check whether residual rescaling affects the conclusion. This is
post hoc. Negative companions have separate noise realisations.

### D-251 | Can the existing search grid find a halo with known host geometry?

Use D-242 again. Fix the source and main lens to the simulator values
and evaluate the noisy data against the entire old template bank. No
individual injected position or profile enters template construction.
Use the exact independent Gaussian variances of this simulator, including
the variance-dependent normalisation. Calibrate maxima separately on
the same negative calibration set and compare to both previous joint
searches. Random area remains primary. Also compute the expected
log-likelihood ratio analytically with the true simulated mean and
variance. Only use it to assess where the noise-averaged map peaks.
Verify counts at null and a preselected grid point against the full
renderer. The exercise uses privileged information, changes the optics
and scoring rule, and cannot establish a detection limit.

### D-252 | Remove the known source and then the known deflection

Use only D-242 development scenes. Keep D-251 as the simulation-only
control and separately show the sensitivity to requiring a positive
log ratio after noticing the negative order-statistic cutoff. Retain
the original rule for primary comparisons. Limit the new comparison
to random-area injections and their independently noisy negatives.

Re-estimate a wide, nonnegative brightness map with padded optics under
the null, then hold it fixed across every template. Compare the earlier
wide fit's estimated deflection with the true main deflection at the
same estimated source centre. Each arm solves for its own light using
the observed exposure. This is a plug-in diagnostic. It can absorb a
real perturbation during reconstruction. It does not profile over the
source separately for each halo.

Use private Kaggle CPU workers because these are sparse numerical fits.
Verify the COSMOS files, scene identifiers, exposure, positions and every
D-251 conditional template map after rendering on the new platform.
Keep native image hashes and fit agreement flags. Score agreement is
not bitwise image identity. Recalibrate each arm on the same earlier
calibration groups, keeping all solver flags. Report false alarms,
locations, hits, quiet hits and paired whole-galaxy changes at fixed
cutoffs. No fresh sample or sealed access.

For cross-platform evaluation allow roundoff in regenerated trigonometric
coordinates and exposure time. Keep archived coordinates and identifiers
unchanged and check simulated scores independently.

### D-253 | Recenter a source fit that stopped before the precision check

The private D-252 calibration stopped before writing a result because
a light solution did not meet the gap tolerance. Preserve the identical
tolerance. For a missed check solve again in increments around that
solution, using the residual as the right-hand side and the negative
current brightness as the lower bound. Recompute the physical loss and
projected gradient gap after addition. Reject a worse or infeasible
solution and keep the original failure rule after bounded retries.
The earlier D-248 path does not request coefficients and is unchanged.

Save each successful galaxy with the code and input fingerprints.
A failed scientific subprocess leaves an INCOMPLETE marker so the
private output can preserve checkpoints. A completed transfer is
insufficient. Reject marked outputs and require every part, the pinned
commit and the calibrated cutoffs before reporting. The original
attempt left no completed calibration to reuse.

### D-254 | Compare frozen and refitted sources with a common objective

Independent replay of D-252 flagged sparse discordant hits and a
sensitive calibration tail. Add exact paired tests at fixed cutoffs
and resample calibration and evaluation groups separately. All these
checks are exploratory. See the [sensitivity table](generated/P6_arc_calibration.md).

Implement a reference calculation in src/lenser/arc_profile.py and
share the bounded correction routine with the earlier replay. Test
against independent dense nonnegative least squares, including changes
of active constraints, ordering and a stopped fit. The reference
compares the same fixed-weight quadratic under frozen and refitted
light. This changes the D-252 likelihood. Recompute both arms with
this objective before comparing. Fixture checks establish no detection
performance.

Before full execution keep the D-242 cohort, random-area targets,
wide grid, padded optics, prior, measured detector weights, estimated
lens, translation and template bank fixed across arms. Refit the
source separately at the null and every finite candidate. Use the same
precision requirement as D-252. Treat any unresolved candidate as an
incomplete run. Do not drop difficult fits. Use the larger of zero and
the separately calibrated order-statistic cutoff for each arm. Require
strict exceedance. Report false alarms, hits, quiet hits and ranking
with paired differences, resampling both splits. Also compare change
in nearby versus outside margins under injection and its negative
companion. Require independent solver and candidate-order checks before
relying on accelerated results. Remain on spent development data.

### D-255 | Exercise the source comparison on one spent development pair

Reproduced the paired reconstruction table at the previous handoff
before changes. Select the first D-242 random placement and its negative
by archive order, irrespective of their score. Rebuild both on the D-252
private CPU environment. Verify image and lens fit digests against
the worker archive. Give the search one noisy image at a time. Keep the
angular mapping, weights, optical integration, wide grid and template
bank fixed across the two D-254 objectives. Recheck the frozen losses
by direct rendering and repeat the endpoint candidates in reverse order.
Abort rather than dropping incomplete candidates. This run tests numerical
feasibility and runtime only. No thresholds, detection rate or promotion.

### D-256 | Replay a frozen review policy across angular lens simulations

Use the stored D-182 review rules with the same classifier on the
D-184 development archive. Verify hashes, split separation and pairing.
Do not refit or use the extra halo class. Use the old batch budget,
shared tie order and a paired bootstrap of scene groups. Report the old
thresholds separately. Evaluate all original safeguards. Compare gain as
a difference of integer counts divided by the common budget so equality
does not fail from subtracting rounded risks. Report the composition of
accepted images and which classes supply correct decisions. Decompose
the change using the old within-class error fractions as reference.
These classes are for retrospective diagnosis only. The comparisons
are exploratory because the simulations have been studied before.

### D-257 | Is the wrong location a repeatable feature of the same galaxy?

Use D-252 evaluation maps only. After the D-255 pilot, ask whether
an injection changes the score pattern locally while a persistent
host-dependent peak wins the absolute search. Compare the peak on
the injected exposure, the companion negative and their pixelwise
score difference. Average over every other galaxy as a mismatched
subtraction control. For each map report whether the winning position
is within the previous radius, irrespective of detection threshold.
Use all other injected coordinates as a spatial control. Record peak
coincidence and paired whole-galaxy intervals for the difference
versus the unchanged map. Reject exact ties and incomplete pairs.
Keep the D-255 example separate. No tuning or new cutoff. A matched
negative is available only in simulations. Separate noise draws and
different sensitivities across the field complicate interpretation.
This diagnostic cannot be used as a detector.

### D-258 | Test local score contrast without a paired negative at inference

The repeat-map diagnostic uses data a real search cannot access.
Test a single alternative on the spent D-252 estimated maps. Subtract
the median score of surrounding templates farther than the localization
radius and no farther than its diameter. This scale follows the existing
spatial tolerance. A broad nuisance peak could be suppressed, but a
broad halo response could also be removed. Rank by contrast alone.
Require positive underlying improvement at the winner for any alarm.
Use the original calibration order statistic on maxima with a floor
of zero for both methods, and strict exceedance. Count nearby winners,
false alarms, located alarms and quiet hits. Resample calibration and
evaluation galaxies separately, paired across methods. No truth,
companion, labels or per-galaxy tuning at inference. This is a
development diagnostic on previously inspected maps, with no promotion.

D-257 review clarification. Report the repeated winners outside the
radius separately from all repeats. A repeated peak can still happen
to be near the injected location. D-258 reports realized calibration
counts because rejecting nonpositive raw winners can lower coverage
of the negative tail. Do not interpret a quieter search as improved
detection. For a sensitivity check keep the same winning index and
apply that veto before recalculating the cutoff on both methods.

D-258 numerical audit. Exact floating comparisons assign nominally
equal radial separations to different sides of the annulus. Preserve
the original computation. Add a sensitivity check treating separations
within a roundoff band of either edge as equal to that edge. Use a
band of sixty-four machine epsilons times the largest absolute grid
coordinate or diameter. Exclude the inner edge, include the outer edge
and leave the evaluation labels unchanged. Report both results.

### D-259 | Remove the predicted smooth response and discount large residuals

Use the D-249 wide detector on spent scenes. Reproduce the initial
and continued fits, finite template energies and both reference maps.
Use the same source and lens derivatives for all positions. Remove the
linear score that would remain if the fitted scene were observed
without residuals. This can remove a penalty bias, not the mismatch
between true and fitted galaxies. Primary alternative is the remaining
dot product divided by the square root of the sum of squared projected
template weights times the larger of unity and the squared local
standardised residual. Large discrepancies may be model errors or
signal. Also report centering with projected noise norm and global
residual scaling. These statistics need empirical calibration.

Compare to joint and directional searches using separate original
strict cutoffs on maximum scores with a zero floor. Primary is change
in above-threshold localized random placements against joint, with
the original false-alarm guard. Resample calibration and evaluation
groups separately and pair all methods. Retain independent noise as
primary. Repeat random injections with the negative's standard-normal
draws but the injection's own shot noise scale. This is a diagnostic,
not an extra sample. Report nearby peaks, false positives, quiet
hits and repeated wrong peaks. No sealed evaluation. Use the previous
short Mac batches to match the existing fitted parameters exactly.

### D-260 | Learn a background map from negative scenes only

Split the D-259 calibration archive in half by its original order. Train
only on the first half. Reserve the second half for the cutoff of
each method, including all reference methods. Use the original
calibration fraction, strict exceedance and a zero floor. Keep all
evaluation galaxies outside training and cutoff fitting.

Fit one ridge regression shared over search positions to predict
the D-259 guarded response on negatives. Use image-derived projected
energy, residual scale, penalty contribution, search radius and the
weighted average and scatter of responses farther than the original
localization tolerance. Add interactions through a quadratic expansion.
Use inverse squared separation for the distant weights. Score by
subtracting the predicted response. Choose shrinkage by leave-one-
galaxy-out mean squared prediction error on training negatives alone.
Report the result of that selection as descriptive, and report
prediction errors versus predicting zero on the cutoff set. Do not
retune after inspection. Compare localized hits against guarded as
primary and include joint as a reference with the same calibration.
Preserve the noise and evaluation rules of D-259. Intervals condition
on the trained model. Score changes do not establish improved recovery
on new galaxies.

Independent design review recommends one secondary control. Remove
the distant response mean and scatter, retaining the same training
pipeline, to check the effect of possible self-subtraction. Keep
the full model as primary. Report the exchangeable continuous
order-statistic rate separately from observed alarms.

### D-261 | Re-inject smaller halos without changing the detector

Use D-259 and D-260 scoring unchanged. On the spent evaluation
galaxies simulate the same area injection with half and a quarter
of the original parent mass. Hold concentration and truncation
in units of scale radius fixed. Recalculate angular radii and
deflections using the original cosmology. These controlled variants
do not sample the full cosmological relation between concentration
and mass. Reproduce the original injected exposure first and keep
its standard-normal noise draws across masses, with the appropriate
shot noise scaling. The no-halo controls retain their independent
draws. Refit each image separately. No mass, position, companion
image or truth in scoring. Retain the original larger search template,
so this is a transfer check, not a matched scan at the new mass.
Compare all masses at identical D-260 thresholds and count nearby,
located, false and quiet alarms. Use paired whole-galaxy intervals
conditional on the trained rule and fixed thresholds. No extrapolation
to lower masses. No new galaxies or sealed results.

### D-262 | Reward localization while learning to reject blank images

The D-260 regression predicts negative scenes more accurately on
average but pushes peak locations away from injected halos. D-261
found no located alarms at either smaller mass. Test a discriminative
alternative on new location-development galaxies. No sealed data.

Train on the earlier paired negative and half-mass images in D-259
and D-261. A categorical model chooses between no halo and one
of the original templates. The training target on an injection is
the nearest template. The null has fixed logit zero. Each template
uses the same standardized linear score with an unpenalized intercept,
a uniform template offset minus log of grid size, and a unit Gaussian
penalty on slopes. Use the archived responses, projected moments,
smooth-scene bias and residual scaling only. Never input simulated
parameters, paired controls or positions to the learned score. No
hyperparameter selection. Fit and save the model before new scenes.

Use the original development sizes, instrument, grid and angular
structure. Exclude all earlier location galaxies including D-242.
Render new calibration negatives before evaluation. With each new
evaluation negative, render a half-mass injection and a reference
mass injection at a common random area position. Use independent
negative and positive noise, common draws across positive masses.
Retain the original search template. Primary is the change versus
joint in localized half-mass alarms. Choose the winning logit and
threshold the log of the sum of template odds. Also show guarded.
Use separate original strict order statistics with zero floors.
Require positive lower paired hit improvement and the original
negative guard to justify further study. Show all locations, quiet
hits and wrong repeats. Recompute cuts in paired group bootstrap
samples. Keep all groups and abort on incomplete fits. The comparison
is exploratory. Previous classifiers used this source pool.

### D-263 | Separate failed localization from alarm threshold failures

Use the new D-262 validation pairs only after the principal analysis.
Record proximity before thresholding. At the injected neighbourhood
take the maximum local template score and compare with the strongest
outside. Compare this margin with the one from the companion negative
at the same position. Report the negative location as a control.
For the learned model, use individual template logits for spatial
margins and reserve the aggregate odds for the presence decision.
Break down failed hits by peak too far, nearby but below threshold,
and above threshold nearby. Report paired margin sign counts and
whole-galaxy intervals for median changes, independently noisy
exposures. This simulation-only diagnostic uses known positions
after scoring. No cutoff search, detector selection or phase claims.

### D-264 | Interpret sparse hits against random positions

After D-262, audit agreement on individual located hits across methods.
Conditional on the observed alarm locations, replace each injection
by an independent location uniform in area on the original annulus.
Compute the probability of proximity using disk intersection areas,
and convolve independent Bernoulli probabilities for the count tail.
Keep all thresholds fixed. This is a post-hoc geometric reference,
not a calibrated discovery probability. Methods and masses overlap.
The independence assumption tests a location-blind reference and
cannot exclude foreground systematics.

### D-265 | Protect the remaining location development galaxies

Keep the original catalogue inventory reproducible. Run
`scripts/s3_arc_pool.py --after-choice` for the updated inventory.
Exclude the prior history and smoke draws, D-242, and all D-262
calibration and evaluation galaxies. Refuse duplicate, overlapping
or out-of-pool IDs in the added cohorts. The inventory counts IDs
only. Check image content separately before any further comparison.
The D-262 criterion failed. Preserve the remaining sources while
testing template scale and sampling separately on spent controls.

### D-266 | Check the geometric reach of the search grid

Report the distance to the nearest tested position on D-262 after
scoring. This distinguishes a hole in the grid at the evaluation
tolerance from a failure to assign a high score nearby. A candidate
inside the tolerance can still be too far away to match the light
pattern. No detector scores or thresholds change.

### D-267 | Separate template mass from angular sampling

Reuse the spent D-262 calibration and trial images with the original
shared-light null solution. Require exact hashes for the exposures,
both parameter vectors and a replay of all original template moments.
Change the physical parent mass at fixed concentration and truncation
in scale radii. Test the original and reduced masses separately and
together on both the original grid and its nested refinement. Never
use injected coordinates, mass or companions to score the image.
Preserve the original fit returned by fit_null. The continued vector
is a numerical check. Reuse the sparse factor within each exposure.

The primary diagnostic is the change in located small injections for
the combined fine search relative to the original coarse search under
guarded scoring. Report joint separately. For every search recalibrate
the D-262 strict cutoff on its own full-image negative maxima. Use the
first maximum for exact ties, original mass first for a mass tie at
the same location. Compare position before cutoff, located alarms,
quiet hits, false alarms, repeated wrong peaks and spatial margins.
Use paired whole-galaxy resampling with calibration resampled separately
and cutoffs recomputed. Require a positive lower paired hit difference
and the original false alarm guard to justify testing on new galaxies.
This is exploratory. No mass determination or sealed data access.

Use short local batches on the original numerical backend to check
identity. The dominant solve is sparse and uses the existing CPU
factorization. A GPU version would require separate validation.

### D-268 | Independently bound full-size candidate-specific light fits

Resolve the outstanding D-255 check on the original pair. Retain
the host fit, detector and smoothness penalty. On each exposure
solve the smooth null, original profiled winner and strongest
profiled candidate within the scoring tolerance. Use a cold block
active-set solve and independently feasible primal and dual vectors.
Compare intervals against the original optimization and gap estimates.
Recheck each loss by direct ray sampling. This verifies selected
optimization problems. Shared optics and host assumptions remain.

### D-269 | Separate position mismatch from information lost in a local refit

Use only the small simulated injections in D-267 after blind scoring.
Supply the true noiseless image change for diagnosis. Measure the
fraction of whitened squared change remaining in a local penalized
fit allowing changes to the main lens alone, source alone and both.
Keep the original noisy reconstruction and weights fixed throughout.
Compare the projected direction at the nearest original centre, the
smaller profile there, the finer nearest centre, the exact centre,
the injected profile and the combined guarded winner. Require the
stored blind scores to reproduce. Split each score into injection,
noise and residual model mismatch contributions. Use whole-galaxy
paired resampling and label all quantities as simulation diagnostics.
These use truth and cannot select an alarm, mass or location.

### D-270 | Replay the numerical check on its original worker platform

The Mac reproduced the earlier local search exposures but did not
match the private Linux worker's D-255 pixel hashes. D-268 stopped
before comparing objectives. Keep the hash requirement and the
two original archives unchanged. Reuse the private D-255 CPU
environment and its dependency pins for the selected fits. Treat
local pivot checks as engineering fixtures only. No GPU required.

### D-271 | Align the location decision with the scoring radius

On spent D-262 images only, hold the trained categorical model and
its coarse input features fixed. Its location label is the nearest
old centre. Assume a location is uniform in area inside the clipped
nearest-centre cell conditional on that label. For every allowed
output centre integrate the overlap of the scoring disk with each
cell. Weight the original odds by these fractions. Compare the
original peak and total-odds alarm with the new position at the
unchanged alarm. Then compare the new position with an alarm using
only the best disk's odds. Include coarse actions and the full
D-267 fine grid of possible answers, using the same old features.
Calibrate on the original negative maxima with strict rank and no
floor because a disk holds a fraction of the total odds. Require
the original rank to reproduce the positive archived cutoff.

Primary exploratory comparison is the fine disk alarm and position
against the original choice model on the small injections. Resample
galaxy groups with calibration separately. Keep the D-267 improvement
criterion and show all false alarms and quiet hits. Require convergence
under angular quadrature refinement and unchanged trial decisions.
No new training, truth in scoring, posterior calibration claim or
unexamined sources. The cell assumption can fail for the actual light.

### D-272 | Check the small counts in the decision experiment

After D-271 report the paired changes in false alarms and located
small injections for every rule. Count shared hits, removed and added
negative alarms. Use the D-264 location-blind geometric reference at
each rule's reported positions. No new decision or selection.

### D-273 | Does a second image help predict the first?

Use the first spent D-269 scene in archive order. Replay both exposure
hashes and the D-269 diagnostic. Supply the true smooth lens for geometry,
never the halo position or flux. Use the padded simulation optics and
select opposite orientations by shared source weights. Remove pixels
with less than half their weight supported by the retained opposite
side. Exclude all optical overlap with either side from common context.
Report the change in predictive loss from adding the other side, with
both directions and the same detector variance within each comparison.
Propagate the source covariance and the perturbation in the donor.
Repeat the injection with smooth truth for shot variances as a sensitivity
check. These are development diagnostics. No blind ranking or promotion.

### D-274 | Check direction of change on the next spent pairs

After seeing the first result, apply the same procedure to the next
two distinct galaxy pairs in D-269 archive order. No replacements
for unavailable geometry. Show changes per direction and the absolute
whitened error on the controls. This is a small exploratory check
within prior development data, with no new decision rule.

### D-275 | Test correspondence and the cost of more flexible light

After observing large residuals on a smooth control in D-274, keep all
the same masks, exposures, scales and detector variances. On controls
roll just the donor ray assignments by half the donor list, as in the
earlier conjugate comparison. Reproduce the original posterior scores.
Separately double the source gradient prior width with correct rays on
both exposures. Check the change in conditional energy as well as
predictive loss. Show all directions, with no rule selected from them.

### D-276 | Verify the historical code behind the counterimage reports

The initial readers checked current input hashes but copied the
fingerprint field from the same archive for comparison. Recreate
the producing code index from Git and verify the script byte hash,
seed and clean status. D-274 must check its imported script at the
producing commit. Fail explicitly if a D-275 mask is unavailable.
Preserve all measured files and original producer commits.

### D-277 | Infer the smooth lens outside both images

Use the D-273 and D-274 development pairs only. Fix opposing detector
windows on both coordinate axes before seeing any flux. Use the existing
annulus bounds as radial endpoints and their difference as full transverse
width. Keep all window pixels and report supported source weight. Exclude
overlapping optical footprints from context. Fit only the exterior. Use
the existing cropped fitting optics for every arm including the supplied
smooth-lens reference. Keep the same plug-in detector noise in all arms.

Primary comparison is conditional prediction with and without the donor
when the lens distribution is held at its context estimate. Allow the
source to respond to the donor at each lens value. Also report a fixed
lens point estimate and joint conditioning with lens feedback. Disrupt
the donor correction by rolling whitened innovations by half a band
inside equal-count context-predicted brightness bands. Use the integer
square root of the donor pixel count for the band count. This control
preserves predicted brightness and is a statistical stress test.

Search the same fine combined D-267 physical templates. Propagate each
finite change through the fitted context and donor. Average conditional
log score changes over directions and axes, then maximize over masses
and locations with stored order resolving ties. Join known positions
only in the report. Use the D-267 tolerance. Record all failures without
replacement. No alarm calibration on these design cases, no promotion.

### D-278 | Separate the light-model residual from shot noise and position

After D-277, replay its injected exposures at the same fit digests.
Propagate the noiseless difference, simulated noise and smooth mean
through the frozen linear prediction. Include the same template cost
throughout. Reproduce every cut score before examining peak positions
when each term is removed. Show a sensitivity excluding bound fits.
Use no new decisions, models or exposures. Strengthen the D-277 reader
to check historical donor inputs and log numerical fold failures.

### D-279 | Cover the annulus and check sensitivity to poor windows

After D-278, keep the same three spent pairs and cut calculation.
Replace the axis-aligned rectangles with opposing sectors. Use four
axes at even intervals starting at the horizontal, assign each pixel
centre in the original search annulus exactly once and keep the same
optical exclusion. The primary comparison is Gaussian matched peak
distance against D-277. Secondary comparison replaces each window's
Gaussian score by its multivariate Student log-density change using
the earlier conjugate degrees of freedom. Apply it to both layouts.
Report the same controls and failures. No calibration, resampling,
replacing galaxies or changes to the physical templates.

### D-280 | Explain the gap between the best nearby and distant candidates

Keep the D-277 and D-279 matched Gaussian cut winners fixed, comparing
the best nearby and distant templates across both masses. Split the
nearby score minus distant score into signed contributions. Separately
repeat D-278 reranking on the sector design. Verify all injected cut
maps including the disrupted arm, omitted in the initial D-278 replay.
Check sensitivity to excluding lens boundary fits. No new observations
or thresholds. D-279 reports now read the archived crop and preserve
each successful exposure's loss if its companion failed.

### D-281 | Predict the response to the fitted galaxy inside each fold

D-280 found that the smooth contribution favoured distant winners.
Return to the original D-277 rectangular matched cut as the reference.
Adapt D-259 to the prediction operator. Pass the exterior fit's own
noiseless prediction through the same frozen context and donor transfer,
then subtract that response before ranking each exposure separately.
Hold the quadratic cost and covariance fixed. Require the original fit
digests and scores to reproduce. Compare peak error and control residuals
on every design galaxy. No access to simulation truth in the correction.

### D-282 | Cross noise and smooth reconstruction residuals

Use the archived D-278 terms and D-277 primary matched cut only.
Retain the same physical bank, injected change, cost, training fit
and covariance. Include a signal-only reference. Report both fixed
D-280 winner margins and reranked margins under the full factorial
contrast. The latter can interact through selection alone. The noisy
expansion point is shared. These results describe spent simulations.

### D-283 | Let noise change the fit

Replay the D-277 matched cut on the same noiseless injected means.
Keep the shot and sky variance model. Recompute initialization, noise
proxy and templates without the random draws. Check the resulting
scores against the direct conditional predictor. Cross the same
component toggles within that expansion. At the original fixed pair
of winners compare the smooth contribution between fit conditions.
No fresh galaxies or additional noise draws.

### D-284 | Isolate geometry, pixel integration and source flexibility

Replay the D-277 matched cuts and reproduce the D-280 baseline, noise,
injection contrasts and energy. Freeze the exterior peak, noise model,
masks, original whitening and nearby-minus-distant template direction.
Show lens feedback separately from fixed geometry. Cross inferred and
supplied deflections with original integration, simulation sampling and
padded simulation sampling. Retain the fitted translation. Check that
the original source rendered with simulator geometry and padded optics
reproduces the actual mean. Compare the earlier relaxed gradient prior
at both endpoints. Report smooth mismatch and conditional energy. Only
the optical calculation and signed source solution change within each
fixed-geometry comparison. No search using supplied geometry.

### D-285 | Test an isothermal constraint and a second start

D-284 points to smooth deflections as a source of error. On the same
development pairs use only context to estimate the lens. Refit from the
original solution with the radial correction removed from both the
optimization and uncertainty propagation. Retain shear and angular
freedom. This uses knowledge of the simulation family, never a supplied
lens parameter. Secondary arm releases the constraint, choosing between
the restart and original by the exterior objective alone. Keep the old
matched scoring, template bank and masks. No threshold or fresh data.

### D-286 | Adapt the light prior to predicted brightness

D-285 improved some fits without nearby winners. Keep the original
D-277 geometry and templates. Change only the signed prediction prior.
Interpolate the allowed neighbour difference variance from the original
to the D-284 relaxed value by the brighter exterior-estimated endpoint
as a fraction of peak source light. Compare with uniform relaxation.
No target or partner data set the prior. Check every original fit and
map. No alarm calibration or new scenes.

### D-287 | Cross the two corrections without selecting a winner

After D-286 compare adaptive light with the D-285 restricted geometry.
Repeat the original and relaxed penalties under the same restriction.
Check the archived restricted scores. Report both predictive losses,
the smooth control maximum and the nearby-minus-distant margin as well
as peak error for all variants. No fitted thresholds or new cohort.
A lower loss alone cannot promote a candidate.

#### D-287 numerical retry and disposition

The projected covariance failed the symmetry check in a restricted
fit. Preserve the successful records. Retry the failed equations in
unit-diagonal coordinates with the same residual, symmetry and positive
definiteness requirements. Keep the original search as reference.
Neither the adaptive prior nor the restricted geometry, separately or
together, localized the injections. See the [review](audits/P6_arc_factor_review.md).

### D-288 | Search the small bank with supplied light and deflections

Use only the D-277 development pairs. Apply D-251 forward likelihoods
to the D-267 joint fine grid with the true smooth deflections and
source. Keep the injection position and profile out of bank construction.
Compare original and expected scores on the full crop and the union of
target windows. Repeat under independent shot and sky draws shared
between pixel selections. Require a nearby peak in expectation and on
the actual exposure before attributing a miss to reconstruction alone.
Report control maxima separately. No threshold, promotion or new galaxies.

### D-289 | Restore the light fit and combine plausible lens reconstructions

D-288 passed the full-crop location check. Retain its physical grid,
padded optics and candidate-dependent Gaussian scores. Estimate a
nonnegative source under each smooth lens, keeping its light fixed
for the scan. Compare supplied deflections with the fitted translation,
the D-262 full lens and the D-277 exterior lenses. Fit light on all
pixels with the same D-262 weights. Average the inferred-lens log
ratios with equal weights before selecting a mass and location. This
consensus is an exploratory robustness check. The fits share pixels
and do not provide independent evidence. Keep both members of each
development pair. No tuning or calibration on these scenes.

### D-290 | Change only what the source reconstruction sees

Keep the D-289 fitted geometry, translation, peak, weights, likelihood
and original injected scoring exposure fixed. Change the target of the
nonnegative smooth source fit between the no-halo and injected means.
Repeat adding the same realized injected noise to each target. Compare
the change of smooth prediction with the injected difference in the
same weighted pixels. Repeat with supplied deflections at the fitted
translation. These are interventions requiring simulation truth. They
cannot replace a blind search or measure physical light loss.

### D-291 | Predict the residual pattern after source fitting

D-290 finds a strong response to injection in the reconstructed light.
Apply the local derivative of the nonnegative brightness fit to every
finite trial template, freezing the binding nodes, deflections and
weights. Subtract the predicted response before comparing to the
observed residual. Use the same fixed-weight gain with and without
this change. The primary arm uses the full inferred lens. Repeat with
supplied deflections as a diagnostic. Compare the predicted response
with D-290 after scoring. No tuning, thresholds or new galaxies.

### D-292 | Remove residual patterns aligned with smooth lens adjustments

D-291 returned a nearby maximum at negative gain. Compare the same
scores before and after removing the span of transferred local smooth
lens derivatives from both data residual and templates. Allow the
entire linear span including directions at bounds as a conservative
diagnostic. Check the source response vectors separately against direct
subtraction and constrained refits at each selected winner, and after
ranking at the known injection. No oracle information in the search.

### D-293 | Cross existing noise streams at fixed true scene

The D-292 nearby location has a larger control maximum elsewhere.
Replay each mean under both existing noise streams, changing shot
amplitude with the simulation mean. Repeat every lens and light fit.
Keep D-292 unchanged. Check the lens projection by direct least squares
and the earlier original maps. Decompose every candidate into smooth
residual, signal, realized noise and signed template cost after ranking.
Control distances refer to the paired injection site only. No new
galaxies or threshold selection.

### D-294 | Check consistency across repeated exposures

D-293 shows a recurrent false location and noise-dependent peaks.
Compare equal averaging with requiring agreement via the lower score
at the same candidate. Use only the previously computed D-293 maps.
Do not supply a matched control to the ranking. Report its score at
the winning injected candidate afterwards. The exposures do not
provide fresh galaxies. D-288 report tie order now matches the stored
repeat winners. Confirm the printed results remain identical.

### D-295 | Test source discretization by moving the brightness grid

The first D-293 control keeps its peak under changed noise. With the
original D-292 scene pairings, fix the fitted smooth deflections and
translate only the source coordinate origin by half a grid step along
either axis or both. Refit brightness and recompute every template and
lens derivative. Compare the original with equal candidate averaging
over all phases. Check the unshifted D-292 maps in full. A change could
also reflect the moving boundary. Do not select a phase by outcome.

### D-296 | Distinguish fitted deflections from angular approximation error

Follow the control-only comparison in the D-295 report. For each
D-293 smooth control fix its winning direction before substituting
the bounded D-248 angular approximation to the simulated rays and
the exact simulated rays. Keep original translation, light penalty,
weights, optics and noisy data. Refit brightness and report signed
smooth contributions, weighted image mismatch and ray errors weighted
by positive simulated flux reaching the detector. This comparison
does not identify which geometry is inferable from one observation.

### D-297 | Separate primary ellipsoid and angular representation

Use the D-296 controls and D-293 fixed peak directions. Project the
smooth ellipsoid plus shear and the elliptical angular modes separately
on the common annular basis. Require agreement with the combined fit
and inactive bounds before interpreting this linear decomposition.
Replace each projected component independently by the simulated one.
Refit the light with fixed translation, weights and optics. Report the
signed smooth term and interaction. No new search or halo labels.

### D-298 | Freeze an expanded smooth angular response on development data

D-297 showed differing contributions of host and angular departures.
Retain the D-292 blind estimator. Add the next odd and even circular
orders in both phases to the local smooth deflection span after source
transfer. The new directions approximate angular structure and can
also erase genuine signal. Check retained squared template norms and
the baseline maps. Use no simulated lens inputs in either estimator.

Use configs/p6_s3_arc_modes_v1.yaml. Keep all prior D-262 calibration
negatives. For a small screen use the next contiguous evaluation pairs
in the D-267 ordering after the D-277 design prefix. Check galaxy IDs,
draws, stamp and exposure hashes. These galaxies have been studied
previously and cannot establish independent validation. No new draws.
Use only controls and small injections. Keep the same search grid.
For each method separately take the D-262 strict order statistic on
calibration maxima with a zero floor. Primary endpoint is the change
in correctly located alarms. Report false alarms, nearby maxima, quiet
hits, paired whole-galaxy bootstrap intervals with calibration resampled,
and exact paired discordance. Require positive lower gain, false fraction
within the prior cap and no rise in false alarms before considering any
expansion. Retain every failure. No threshold tuning or holdout access.

D-298 review before calibration. Require the design replay and compare
the complete stamp lists between runs. Store both numeric cutoffs in
the calibration record and require identical code for evaluation.
A per-galaxy solver failure creates a separate incomplete record with
the failure reason. It blocks the comparison. No exclusion or redraw.

### D-299 | Separate failure to clear the cutoff from a wrong maximum

On the fixed D-298 evaluation maps, partition outcomes by whether
the best nearby candidate clears the locked cutoff and whether it
wins. Keep both conditions necessary. Count shared locations across
the control and injection and compare with the area-based D-264
reference. Delete one calibration source at a time, preserving the
flag budget, to check sensitivity of the threshold. These are secondary
diagnostics. Do not replace the primary endpoint or select a threshold.

### D-300 | Account for the change in correctly located alarms

The expanded hit was already a nearby maximum on the original map.
For every case with either winner nearby, decompose the change in
peak excess over its own cutoff into the change at the old candidate,
the gain from reselecting the maximum and the change in cutoff.
Keep the fitted scores, thresholds and all decisions fixed. Compare
location margins descriptively across every evaluation pair.

### D-301 | Diagnose the no-halo calibration tail at fixed directions

Take the union of D-298 calibration controls strictly above either
locked cutoff and all ties at the boundary. Separate alarms from
boundary cases. The shared alarm membership was observed during
archive inspection. Do not use the evaluation scores or tune cutoffs.
Replay the full maps, stamp and exposure, both foreground digests and
template retention. For each method freeze its own winning mass,
site, projected response, weights, normalization and source translation.

Split each peak by telescoping through brightness fits to the
simulated mean under supplied, bounded-projected and inferred rays.
Record the direct noise, response to noisy light fitting, change
between fitted and projected rays, remaining family discrepancy,
light-fit residual under supplied mapping and template cost. This
order is conditional on a lens and weights fitted to noisy data.
Cross the mappings with wider support and finer spacing separately
on the noisy image. Keep the gradient coefficient fixed. Compare
against the supplied brightness field, verify the optical replay and
track incomplete interpolation coverage weighted by positive true
light and throughput. Use signed projections alongside full-crop
weighted mean square error. No new draws, reranking or promotion.

### D-302 | Check the ranking of the smooth reconstruction objective

Archive inspection suggested that the strongest no-halo alarms were
also unusually costly light fits. Describe their descending loss
ranks and the rank correlation between the fitted brightness objective
and whole-search peak on all D-298 calibration controls. Repeat the
correlation outside each strict alarm set to show how much the tail
matters. This post hoc association uses shared pixels. Do not set a
loss threshold, exclude a difficult image or infer detection rates.

### D-303 | Test alternative smooth fit starts on the same calibration tail

The supplied projection reduced the fixed-direction error, and the
most costly smooth fits raised alarms. Test whether relaxing the
dependence on parametric source initialization helps. Reuse exactly
the D-301 cases. Freeze the original D-298 detector as reference.
Include the original start and use earlier rigid and flexible angular
solutions plus a circular start centered at the observed light-weighted
radius. Initialize nonnegative source nodes from each exponential.
For each start solve the same halo-free joint objective, then refit
light at padded simulator sampling. Select the lowest padded objective
with original first on ties. Selection sees only the noisy observation.
Do not select by halo peak, truth or the companion image.

Recompute the entire original search at the chosen fit. Check baseline
replay, old and reselected peak, lens bounds, objective and fit to
the simulated mean. Count any solver failure and block comparison.
This is a diagnostic on selected calibration cases only. No cutoff
transfer or advancement. Check independent cases and paired recovery
before considering a new detector.

### D-304 | Check paired location rankings after the identical restart rule

D-303 lowered the maxima on the selected strict controls. Test for
harm without fitting any new thresholds. Reuse the entire D-298
design group, disjoint from calibration but previously examined.
Process the no-halo and small-halo images individually. Keep the
same restart set and choice, original projected score, search bank,
localization tolerance and detector weights. Verify every original
map and the auxiliary initializer statuses. Only after searching both
images, report the maximum, distance to the injection on the positive,
best nearby minus best distant score and the signed score change at
the same nearby location on the companion. The companion contrast is
descriptive and includes different noise. Never use it for selection.
No independent validation, threshold, promotion or new galaxies.

### D-305 | Explain the remaining location errors at fixed candidates

The D-304 location distances were unchanged. At each restart-selected
best nearby and distant site and mass, replay the original and chosen
fits from their saved lens coordinates and refit the brightness.
Require exact image hashes, objective replay and matching archived
candidate scores. Contrast the smooth-image error, supplied injection
change, direct noise and template cost between these candidates.
Also check the old pair of winners so that candidate switching can
be distinguished from score changes. The supplied components are
post hoc, conditional on the data-dependent fits and selected sites.
No change to the detection rule or calibration.

### D-306 | Cross the unchanged restart rule with archived noise streams

D-305 suggests different adverse terms on the missed injections.
Complete the D-293 crossing for the D-304 restart rule by replaying
only the missing combinations of scene and noise stream. Retain
all original fits, compare every baseline score with D-293 and
keep each restart independent of its companion. Report location,
gap and exact site repeats within and across streams. The same
galaxy contributes repeatedly. These comparisons are diagnostics,
with no recalibration, new threshold or increase in sample size.

### D-307 | Test opposite-orientation partners on fixed candidate patches

Use the union of D-306 original and restart winners across both
exposures and both streams within each design galaxy. The site list
was already selected on these data. Keep both masses. Use the D-240
aperture width and an opposing D-279 angular sector centered across
the origin from the site. Withhold both regions plus the actual blur
guard from the foreground fit. Use the D-277 cut conditional update.
Use only the fitted ray overlap with orientation reversed to rank
partners. Compare with equal-count lower-overlap pixels assigned
without replacement by standardized log brightness and radius from
the exterior fit. Also report context alone and the whole partner.

Freeze configs/p6_s3_arc_partner_v1.yaml. Require the minimum grid
weight on both sides. Keep up to the configured fraction of eligible
donors scoring above the lower half by the configured margin. Stable
index ordering resolves ties. No eligible pair means retain the
context prediction for both and flag unavailable. Primary comparison
is change in control predictive loss per pixel for high versus low
overlap. Keep both candidate responses, alignment and energy separate
from predictive loss. No rate estimates. Retain failed fits and block
complete comparison on failure.

### D-308 | Reuse the same matching rule for a site-blind annular scan

Use every D-279 opposing sector pair in both directions on every
D-306 image and noise stream. No supplied location or companion
enters the per-image search. Reproduce the original D-279 context
and full-partner scores on the original exposures. Average score
maps over dependent directions, then maximize over mass and location.
Compare high overlap against the lower-overlap control and the whole
partner. Report each control maximum, location errors, nearby gaps,
repeated sites and consistency across streams. Keep the earlier
localization tolerance. A forced winner cannot establish detection.
No recalibration, tuning, fresh galaxies or holdout access.

### D-307 and D-308 audit correction | Preserve ascending indices on ties

The descending end of a stable ascending order reverses exact ties.
Sort negative overlaps stably for high donors. Repeat both protocols
with new result paths, preserve the original files and compare the
selected sets and scores. No settings or metrics change. Validate
whole-sector averaging, the empty-pair rule and optical separation.

### D-309 | Check why the opposite sector can miss a partner

After inspecting D-307 an originally persistent control site had no
eligible match. For every unavailable case replay its exterior fit.
Compare the fitted and supplied source mapping on the same detector
sampling. Use the same source translation, blur, geometric overlap
and support threshold. Compare the original sector with the entire
opposite half of the annulus and then the opposite half of the crop.
Keep every region optically separated from the target. This checks
geometry alone. Some additional pixels already informed the lens fit.
Do not add these pixels to prediction or retune the sector.

### D-310 | Check whether a fixed small-halo candidate gains on a recurring rival

Use only the corrected D-308 archive. Fix the nearest grid site to
the known injection and the smaller template. Choose the strongest
distant rival over both masses from the high-overlap control in the
other noise stream. Freeze these indices across all arms, control
and injection within the evaluation stream. Repeat in reverse.
Report the near and rival changes separately, the control and
injected gaps, and the alignment and template cost changes.
Check that they reconstruct each signed shift. A positive shift
can still leave a losing candidate. These are paired diagnostic
changes after refitting, including noise amplitude and donor changes.
No new search rule, performance estimate or independent galaxies.

### D-311 | Isolate what the better matched pixels change in the search

On the D-308 archive only, rank with high minus low for the same
mass, site and direction, then average directions before selecting.
Reproduce high alone alongside it. Subtraction cancels a common
score offset even when that offset varies by template. It can also
cancel genuine response and amplify errors from mismatched donors.
The contrast has no likelihood interpretation. Report the paired
site repeats, errors, near versus far margins and the two component
scores at the contrast winner. Retain all comparisons. No position,
control, other stream, fitted coefficient or threshold enters the
ranking. Do not select a variant on these galaxies for deployment.

### D-312 | Reserve a wider area for matching before fitting the lens

D-309 suggests the angular restriction can hide shared source light.
Use the original D-307 fixed patches only. Reserve the opposite half
of the annulus before fitting, including the full optical guard.
Use the identical new fit for the original sector and the half-ring.
Retain the original overlap and support criteria. Cap donor counts
at the configured fraction of the original sector size. Reduce to
the smaller qualifying count when both areas have matches. Rematch
the lower-overlap comparison within each area at the final count.
If only one area can supply a pair, show its loss against the same
exterior context separately. Never mix fallback and matched changes.

Primary readout is wide minus narrow high-overlap control predictive
loss per pixel on jointly available patches. Show the change from
the old exterior-only loss separately to track the cost of hiding
more pixels. Keep every paired injection and noise stream. Store
candidate score and energy per mass but never rank across different
patches. Keep failed fits in a separate record and block the report.
No threshold, new search, independent galaxy or sealed access.

### D-312 numerical replay | Eliminate source coefficients before the lens solve

The wide fit failed the covariance symmetry check after diagonal
scaling. Keep the incomplete archive. Use the same fixed targets,
exterior solution, source gradient precision and unrestricted lens
increments. Eliminate the light coefficients and factor the remaining
noise-weighted lens residuals stacked with the light penalty by QR.
Check source residuals, held responses, lens rank, symmetry and
positive definiteness. No ridge, bound change or tolerance change.
Verify against dense augmented least squares and the completed
patches of the original run. Boundary flags remain a limitation.

### D-313 | Inspect binding lens coordinates in the half-ring experiment

Replay every D-312 exterior fit. Identify lower and upper active
coordinates with the existing optimizer tolerance and retain the
projected gradient norm. Hold each binding coordinate fixed in the
local uncertainty calculation. Remove its column rather than adding
a penalty. Leave the nonlinear fit, source-only donor gain, sky,
variance, masks, selection and templates unchanged. Verify the
unrestricted high-donor results against D-312. Compare conditional
loss against both the unrestricted replay and D-307. This estimates
sensitivity to fixing active parameters. The actual allowed changes
are one-sided, and the calculation cannot establish convergence.
No expansion to a whole-ring search on this geometry.

### D-314 | Combine separately masked, displaced narrow views

D-312 found the missing geometric match at a high cost to the exterior
fit. D-313 exposed frequent binding angular terms and mixed changes
from fixing their local increments. Retire the half-ring exclusion.
At every D-307 disk, keep its existing narrow prediction and add
the two immediately adjacent narrow sectors in separate fits. Each
fit hides the target, its prospective partner and their optical guard
before any estimation. Use D-312 elimination on the new fits.
A sector may be exterior data in another fit. The target is hidden
in all fits. Apply D-307 selection and fallback separately.

Mix the normalized conditional densities of the entire patch with
equal weights, under the null and each trial separately, then form
the log ratio. All components use the identical target pixels and
units. They are dependent predictions. This is a predictive mixture,
not an independent evidence product. The primary comparison is mean
high-overlap control loss change per galaxy versus D-307. Inspect
partner availability, binding rates, previously recurrent control
scores and paired injected changes. No ranking across target disks.
Only consider a site-blind extension if all galaxies improve control
loss without increasing the recurring control artifact. No tuning.

### D-315 | Complete the missing angular coverage on unmatched patches

The D-314 mixture improved control prediction by galaxy but failed
the repeated-site criterion. No whole-ring extension. All D-312
high-overlap partners at the missed location fell outside the
centre and adjacent masks. In a post hoc diagnostic only, take
every D-314 patch with no qualifying high partner in any view.
Partition the remaining opposite half-ring by the sign of the
cross product with the target direction. Refit each remaining
edge separately with its own optical guard. Require exact coverage,
no duplicate donors, and the original patch. Counts and eligibility
come from the new exterior only. D-312 donor IDs are for audit only.

Compare the equal mixture of the edge high predictions against the
same edge fits without partners, and against D-307 and D-314.
Keep the original fallback on either edge. Measure control peaks
over both masses at this fixed site and the paired change for each
mass. No injection coordinates or control subtraction in scoring.
Preserve the D-314 failure. No ranking, tuning or advancement on
this previously selected subset.

### D-316 | Separate changes from the exterior fits and partner updates

The D-315 edge context and matched scores were close at a previously
unmatched location. Use the D-314 archive to decompose the change
from centre high to mixed high. The first term compares mixed and
centre context. The second compares the changes from context to
high within each method. Check their sum for every loss and score.
Report all galaxies and streams for the control losses and report
both masses at each site inside the previous tolerance or repeated
on the original D-306 controls. Retain the known-location selection
only for readout. This identity accounts for the observed change and
does not assign independent causal effects to different fits.

### D-317 | Separate mapping and light at the same D-307 disks

Replay the complete D-307 site list unchanged. Flag the D-306
recurring controls and sites inside the original tolerance only
at readout. Never rank across disks. Keep every lens, stream,
matched negative, mass and target. Reproduce D-307 high scores,
energies and fits. Hold its template responses, whitening, source
origin, donor membership, noise proxy, sampling and gradient prior
fixed. Apply the D-284 fixed-lens comparison with light reconstructed
separately for inferred rays, the D-248 angular projection and the
supplied smooth lens. Include the D-284 relaxed prior on inferred
and supplied rays and compare padded simulation sampling on both.
Record whether the projected coefficients would violate the bounds.

Split each fixed-direction score into smooth mismatch, injected
difference, direct noise and signed cost. Verify against direct
residuals. Score shifts are projections onto the original halo
direction. Separate signed terms from total smooth residual power.
No latent input may reach a detector. Do not interpret remaining
error with supplied rays as exclusively a source effect.

Before numerical replay add a fixed-source diagnostic on the padded
optics. Restore the fitted origin before using continuous simulated
light. Compare inferred and supplied rays both with this light and
with exterior-refitted light. Keep the same D-307 projection. The
difference between the two geometry changes measures interaction.
For the padded refits record the shared-pixel noise scale of their
difference using the conditional linear maps. Split direct target
noise from propagated noise for each solution. Conditioning on a
fitted operator omits changes to the operator itself under noise.

### D-317 replay correction

The first attempt passed the whole source prediction tuple to the
adjoint check instead of its covariance. Cases with partners failed.
Preserve the incomplete record. Pass the same covariance to the direct
and adjoint paths and exercise the production wrapper with a donor
in the fixture. Repeat all inputs. No method or threshold changed.

### D-318 | Test source curvature and a constrained lens residual together

The recurring control in [D-317](generated/P6_arc_fixed.md) retains a
large smooth component with supplied rays. Elsewhere the supplied mapping
can change its sign. On the same disks cross the original source penalty
with a trace-matched squared grid Laplacian, and the existing local
lens basis with an additional correlated deflection pattern from the
exterior quadrupole. Give its amplitude a standard normal prior. Freeze
the nonlinear fit, target masks, optics, variance proxy, donor selection,
template and noise streams. Recompute all predictive covariances and
template transfers. No simulation truth in the estimator.

The combined change is the candidate. Single changes are diagnostic.
Require a strictly lower recurrent control maximum across masses in
each stream, no decrease in any paired small-template response at the
previous nearby sites, and no higher mean target predictive loss per
galaxy on controls. Require complete replay with unchanged fit records.
Report all control sites, bounds, small-template energy and residuals.
No change of thresholds or new galaxies. Passage would warrant only a
development search test, never a recovery claim.

### D-319 | Decompose the lost paired response before further changes

The [D-318 combined change](generated/P6_arc_curvature.md) failed the
screen. Keep the original detector. The lens arm reduced the recurrent
peak but reversed the sign of the paired response on a nearby disk.
Separate the lens update of the predicted mean, transferred template
and predictive covariance. Average marginal contributions across all
orders. Reconstruct the additional column by a scalar Schur complement
and require agreement with the full joint solve. Repeat under both
light priors. Compare the fixed-operator projection of the simulated
signal with the independently fitted paired score difference. Use
simulation components only for attribution. No search or threshold.

#### D-319 disposition

The scalar update reproduces the direct scores and energies.
The [paired breakdown](generated/P6_arc_lens_update.md) shows that
the added lens direction can reverse the signed signal contribution
even with unchanged partner membership. The recurring peak fell, but
the combined control maximum rose at most of the selected site-stream
pairs. Retain the original method. Quantify alignment between the
remaining lens pattern, the predicted halo and the simulated change
in the original whitened coordinates before any new intervention.
Keep supplied inputs diagnostic only. See the [review](audits/P6_arc_fixed_review.md).

### D-320 | Compare the lens correction with halo patterns on the same pixels

Follow D-319 with the same sites, masks, exposures, partners, masses
and light penalties. Use each prior's original predictive covariance
before adding the lens direction. Compute inner products on the exterior
after eliminating the original nuisance coefficients and on the target
after its partner adjustment. Keep the exposure, smooth component,
injected change, noise, each trial template and the extra lens column
in that order. Save only small cross-product tables and summaries.
Report norms as well as angles. Zero vectors have no defined cosine.

Verify the rank-one update from these products against every D-319
endpoint and the D-318 predictive losses. Separate the transfer of
the exterior fit from the change in uncertainty. A direct diagnostic
may read simulated components, but an image-only rule may access only
observations, candidate patterns and inferred lens inputs. Decide the
next intervention only after the replay. No calibration or search.

### D-321 | Use information outside the patch when testing the lens correction

[D-320](generated/P6_arc_overlap.md) verified both endpoints. At the
nearby disk with the sign reversal, the exterior template aligns
much better with the injection than the conditional target template.
The true signal also shares the lens direction. Orthogonalizing
against that direction could remove genuine signal.

Use only the observed image, templates and inferred lens columns of
the D-320 tables. Combine the penalized exterior contrast with the
conditional target contrast, counting the exterior once. Integrate
over a fixed equal split between the original model and the extra
lens column with its original unit prior. Normalize the mixture
separately for the null and each halo. The primary arm uses the
original light penalty. Report the curvature sensitivity, exterior
only, no extra lens, unrestricted extra lens, and the conditional
mixture separately. Same masks, donors and target covariance update.
This is a local composite score. Do not interpret it as calibrated
odds or compare across disks as a blind search.

Reuse the D-318 screens against the original target-only baseline.
Additionally require no higher worst sampled control per galaxy and
stream. Report all changed control maxima and paired responses.
Count strict gains and losses before rounding. No threshold fitting,
new galaxy, independent recovery claim or alteration of the reference.

### D-322 | Average candidate positions within the existing tolerance

The [D-321 mixture](generated/P6_arc_evidence.md) failed. The diagnostic
joint score without the extra lens term improved paired responses,
but increased some control peaks. D-320 exposed poor target alignment
at a nearby location. Keep the original light prior and nonlinear
fit for each disk. Use a uniform discrete distribution over existing
candidate centres within the recorded localization radius of that
disk centre, including the centre. This is a discrete bank, not
uniform area or a prior for the true position. Each location uses
the same exterior, target, donor IDs, lens and source fit. Integrate
local likelihood ratios separately for each mass. No maximization
over positions. Use observed counts only.

Primary score is the integrated joint contrast without the extra lens
mode. Include the mixed-lens joint and original conditional alternatives
as diagnostics. Require centre reproduction at both masses. Reuse the
D-321 checks and require no lower small-mass score on injected nearby
disks, since an increased paired response can come entirely from a
decreased control. Check every sampled control. No release, new
galaxies or threshold changes. This is an exploratory comparison.

### D-323 | Locate the lost response in the archived position bank

The [position mixture](generated/P6_arc_neighborhood.md) failed both
nearby checks. Keep the reference. On the same nearby disks compare
the centre, the nearest bank point to the injection and the best
small-template score in the injected image under each archived rule.
Identify whether the nearest full-grid point is included. Compare
the injected-image winner with the matched control winner and rank
the nearest position by paired change as a diagnostic. Decompose
the mixed response using weights proportional to control likelihood
ratios. Also show the unweighted mean paired change. A strong paired
response and a high absolute score are different requirements.
Use truth and matched controls only for interpretation. Do not
promote a different rule or expand the development set.

### D-324 | Separate existing preferences from changes due to the injection

The [nearest template](generated/P6_arc_proximity.md) is present
but not top ranked in the selected near disks. The nearest grid
point is stricter than the original tolerance. Report which local
winners are within that radius, also on the matched controls,
without counting them as recovered alarms. Keep D-322 joint_base
winners and the nearest template fixed. Decompose each injected
winner-minus-nearest margin into the existing control margin and
the paired differential response, separating target and exterior
contributions. Repeat on the same two positions with the lens mixture
to see if adding lens flexibility closes or enlarges this gap.
No new estimator, score selection, calibration or independent search.

### D-325 | Explain the preference already present on controls

[D-324](generated/P6_arc_gap.md) found an existing control preference
for the later winner in every nearby pair. Keep these same comparisons.
Reproduce the D-322 primary small-template score for the full local
bank in each nearby disk. Separate smooth prediction, simulated
injection, realized noise and signed template cost in target and
exterior. Sum to the original joint score at every position. Verify
the original centre with D-320. Report the winner minus nearest gap
under control and injection with the same positions as D-324. The
source, masks, variance and donor selection are specific to each
exposure. This uses simulation truth for diagnostics alone. No tuning.

### D-326 | Can removing either signed error term alone fix this ranking?

The [fixed winner margins](generated/P6_arc_preference.md) can hide
a different candidate taking over. Repeat the D-282 bookkeeping
on the archived D-325 small-template bank with unchanged fits, costs
and covariance. Re-rank all positions with both error terms, either
term alone, and neither. Report exact nearest and tolerance separately
and show the no-halo counterpart. No detector has access to this
decomposition. It neither refits the lens nor removes the dependence
of an estimated operator on noise.

#### D-326 disposition

The [archive check](generated/P6_arc_rerank.md) favours examining
smooth prediction bias before expanding the position bank. Even
removing both direct terms leaves a residual positional ambiguity.
Retain D-307 as the reference for these patches. Next test whether
an image-only error estimate transfers across optically separated
exterior regions. Include D-281 and no adjustment as comparators.
No candidate advances to a new search, calibration or fresh sample.
See the [research note](research/P6_arc_overlap.md) and
[independent checks](audits/P6_arc_overlap_review.md).

### D-327 | Learn reconstruction bias across separated exterior views

Use all D-307 development exposures and disks, without reading the
sealed holdout. Reserve the entire disk and opposite donor region
and their optical guards. In the remaining annulus take four diagonal
windows relative to the disk direction, centred between the cardinal
directions. Each has the D-307 sector half-width divided by two.
Use the central half of the annular radial range to limit removal
of lens constraints. Exclude all four and their pre-blur footprints
from one common fit, normalization, variance and feature calculation.
Require pairwise disjoint optical footprints. Rotate each window as
validation with the other three as training, within one image only.

Compare no correction and the D-281 self-prediction principle on
this common context, without a donor update. Decompose the fitted
source into a Gaussian-smoothed field at one source-grid spacing
and its remaining detail. Propagate each through the fitted lens,
blur and exterior transfer. Learn the amplitudes predicting signed
residuals by generalized least squares on training windows with
joint predictive covariance and independent unit-variance penalties
centred on the self-prediction amplitudes of one. Hold each operator
fixed within a fit. No measured validation residual or simulated
component may set a coefficient. Keep unsupported records.

Primary check is common-whitened squared prediction error on unseen
control pixels, averaged equally over windows then sites within each
galaxy and noise stream. Require strict improvement over both references
in every galaxy and stream for both observed error and the simulated
conditional mean error (smooth target minus prediction from noisy
exterior). Report pure smooth mismatch separately. Check signed
transfer, fit bounds and coverage. On injections propagate the same
linear update through the injected change and report directional
retention and the response after separate fits. Never equate these
with detection. No detector score change before transfer passes.

### D-328 | Separate exterior coverage from the number of training sectors

[D-327](generated/P6_arc_sector_error.md) failed. Many fits reached
a lens bound with all windows hidden. Keep the same evaluation windows,
targets, donor exclusions, priors and transfer criteria. Compare
learning on just the opposite diagonal window (i) with the D-327
fit and (ii) with a new fit restoring the unused two sectors and their
unused guards. Use the same validation windows for every comparison.
The latter is the candidate. Repeat in reverse. Never let either
window enter that pair's exterior. Report fit bounds and coverage
and compare raw validation errors across fits because whitening
changes. Retain every failure. No search or threshold change.

[D-328 results](generated/P6_arc_sector_pairs.md) and
[review](audits/P6_arc_sector_error_review.md). Restoring context
helped raw prediction in most comparisons. The learned adjustment
failed the within-fit screen. The paired projection was unstable.
Keep both variants diagnostic only. Preserve the detector and thresholds.

### D-329 | Locate loss in the saved paired projections

Use every restored pair from D-328. Decompose the raw injection-reference
inner product into the uncorrected residual change plus the signed
increment of self adjustment and the additional learned adjustment.
Check closure pixel by pixel and against the original pooled ratios.
Report energies and numerators first. Omit each sector contribution or
site in turn as an influence diagnostic. No score change or new data.

### D-330 | Factorial development replay on the restored windows

[D-329](generated/P6_arc_sector_split.md) shows cancellation between
large contributions. Reproduce both D-328 endpoint fits and keep the
archived injection residual direction fixed for every comparison.
Freeze the nonlinear control reconstruction and compare control plus
the mean signal with the actual paired injection. With the actual
images, release lens only, light only or both from the control optimum.
For every release optimize both images with the control peak and
control noise weights. Keep the halo amplitude zero. Report departures
from the frozen response, the joint interaction and the remainder to
the original independently initialized fits. The signed prediction
layer always updates around its current nonlinear reconstruction.
These conditional probes use matched controls and cannot be deployed.
Retain convergence failures. No location selection or score changes.
Repeat the downstream solve at fixed control variance and at updated
brightness variance. The cold remainder also includes normalization
and noise-weight differences, so do not attribute it to initialization.

### D-331 | Bounded correction with evidence from the opposite sector

Use the D-328 restored archive alone. Replace the unconstrained learned
coefficients with an image-only mixture of none and self. Set equal
prior odds before reading candidate results. On the opposite sector
alone compute the Gaussian log likelihood ratio of self versus none
with their common predictive covariance. Use its logistic transform
as the weight on self in the held sector. No coefficient may use the
held error, a site ID, injection status or simulated truth. Repeat
in reverse and keep the original D-327 control transfer requirement.
Report the paired projection and maximum weight change per group.
Bounded adjustment need not preserve the difference across exposures.
Require separate frozen signal tests if transfer succeeds. No promotion
or detector change on the strength of the paired projection alone.

### D-332 | Limits of scalar self corrections, development controls only

After the independent D-331 recount, ask whether globally damping the
self correction could ever clear this screen. Solve the exact quadratic
inequalities for an open interval of common weights between zero and
one that beat both endpoints for the observed and conditional errors
in every group. Compare to an optimistic per-window envelope allowing
a different weight for each window and metric, using its validation
answers. This last calculation is unavailable to the detector and
cannot select a weight. Use it only to decide whether better predictors
of a scalar could possibly help. Do not fit thresholds or select sites.

D-330 isolated a lens contribution and a light contribution plus a
substantial independent-fit remainder. D-331 improved the attenuated
projection on one stream but worsened raw prediction relative to the
unbounded learner there. It still failed transfer. D-332 rules out
a global fraction for these folds. Keep detector and thresholds unchanged.

### D-333 | Does the opposite sector tell us where to adjust?

Use the D-328 restored pairs and D-331 weights. Compare actual control
loss to the expected loss under all within-group reassignments of
those same weights. Compute this expectation from the first and second
moments. This diagnostic can mix validation information across fits
and is neither a candidate nor a significance test. Also compare to
the best constant using the control answers. Test one image-only
alternative, the continuous maximum-likelihood amplitude constrained
to the same segment on the opposite sector. Use zero for no donor
power, record the same paired checks and original transfer gate.
No threshold search. Report all groups and methods.

D-333 failed transfer for both rules. The opposite weighting was
worse than the shuffled expectation in both streams of the same
galaxy. An angularly opposite region may image different source light.

### D-334 | Check where the opposite regions actually map

Replay all restored D-328 nonlinear fits on the original masks and
verify the exact saved parameter digests. For each sector stack the
positive and negative parity source masses from the blurred ray
operator and divide by the ideal total including off-grid rays. Sum
the elementwise minima between sectors with swapped parity. Multiply
D-331's weight by this common mass. Report same-parity and parity-
ignored overlaps as geometric checks. Preserve zero-overlap cases.
Use the existing strict screen and paired projection. This evaluates
this particular scalar gate, not the full information in repeated
images. No validation pixels in feature construction.

The [D-334 replay](generated/P6_arc_sector_rays.md) fails transfer.
Opposite windows share little reversed-parity source coverage on the
fitted grid. Overlap alone does not explain the D-333 ordering. Even
the galaxy with no reversed overlap benefited from the angular rule.
Global reconstruction effects may transfer without shared source
coordinates. Preserve the original detector. Next establish whether
independent windows elsewhere see the same part of the source before
trying to borrow their residuals. Compare orientation and coverage
against controls with similar brightness and radius. Keep v3 sealed.

### D-335 | Trace partners across all simultaneously hidden windows

Use only the common D-327 exterior, with its original target disk,
opposite region and diagonal windows masked before normalization or
fitting. Verify exposure, masks and nonlinear fit. Compare the D-334
ray histogram intersection against each other diagonal sector in all
orientations. Record angular opposition, maximum, exact zeros and
unique positive best index stability across noise streams. No positive
unique maximum means no unique assignment. Summarize controls and
injections separately. Also check D-307 pixel matching eligibility
over pooled alternative sectors versus just the opposite, including
the original disk against its opposite plus the diagonal sectors.
Use the inherited minimum support, contrast and budget. No target
light or true location in selection. Geometry alone cannot establish
a detection. Keep all unavailable cases. No scoring in this step.

### D-336 | Prevent matched pixels from subtracting the small template

D-335 found widespread matches and some instability. Test the original
D-307 disks only, with the exact D-335 geometry. Before any blind
ranking, use each trial's smaller TNFW pattern from the fitted source.
Predict with D-312 source elimination. Compare no donor, self, original
opposite high, expanded high and matched low. Repeat expanded high
and low with a source-only donor update constrained to annihilate the
smaller exterior-residualized template at the donor. Propagate full
covariance. Unavailable means no update. Propagate both mass templates
and record signed scores and energies. Never use the injected field
for fitting, matching, protection or ranking.

Candidate is protected expanded high. Keep the D-327 strict observed
and conditional control MSE requirement against no correction and
self within each galaxy and stream, using the same baseline whitening.
Also require lower control predictive loss than protected low, no
higher maximum control score across either mass on each sampled disk
than no donor, and higher small-template injected score and paired
change than no donor at every sampled site inside the existing location
tolerance. Report frozen simulated response and refitted paired
projection separately. No complete search, deployment, recalibration
or independent-galaxy interpretation. The existing location-selected
patches are diagnostics only.

D-336 failed its fixed aperture checks. Preserving the trial template
algebraically did not give reliable control or injection performance.

### D-337 | Let donor pixels supply halo evidence

Use the same D-335 masks and D-336 fixed apertures. Evaluate the joint
Gaussian likelihood ratio over target and matched donors. The increment
to the no-update score is the conditional donor score given the target.
Verify direct and factored evaluation agree. Include matched low and
opposite as alternatives. Hold support and covariance fixed across
mass and null hypotheses in each comparison. Only the high pool is
the candidate. No comparing raw likelihoods between different pixel
sets. Require both an increased small score and increased paired change
on every near exposure against context and matched low, without a
higher control peak than context at any sampled disk. Retain earlier
prediction and safety requirements before any blind extension.
For diagnosis separately project the actual simulated change, smooth
mismatch and noise through the same linear map and compare template
alignment to that at the supplied true position with trial profile.
No label, simulated component or true position may enter scoring.

### D-338 | Test whether a finer physical trial bank fixes the mismatch

D-337 failed. At a previously examined disk, moving to the supplied
center strongly improved cosine. Test the smaller mass on a Cartesian
grid of native detector pixel spacing in the original localization
radius around every fixed disk center. Keep all trial centers within
this disk, even when they extend beyond the original polar grid.
Keep D-337's fit, covariance and pixels identical for every trial.
Use a discrete uniform log-mean-exp of likelihood ratios to include
position uncertainty. Evaluate context, low and high. Primary high
must improve nearby injected scores and paired changes over both its
central trial and integrated context and low, and must not increase
any control small score over its own central trial or integrated
context. Compare the earlier control peak including the unchanged
large template. Check how often the highest scoring local small
trial moves closer. It is diagnostic only. Break ties by center first
then row order. No truth until all maps are complete. At readout
separate the trial nearest the known position from the observed peak.
Report directional alignment and signed score components. No global
search. These sites remain selected on previously studied images.

D-338 improved nearby injected scores against the original centers
but failed the control, comparator and localization checks. Do not
advance this search. Keep both diagnostic and operational results.

### D-339 | Can the current small patterns localize the injected change?

On the D-338 stored maps alone hold fit, trials, selection and cost
fixed. Re-rank all nearby injections with full scores, then suppress
only the simulated shot and sky term, only smooth mismatch, or both.
Show center, nearest available and winner distances, and the margin
between the full winner and nearest, split by score contribution.
Perform the comparison for context and both partner arms. Check
winner changes and exact index agreement across streams. These
simulator-only readouts are unavailable for a real observation.
Do not feed true position, control residual or injected difference
back into the algorithm. No thresholds, site removal or tuning.

### D-340 | Does a repeated exposure improve local ranking?

D-339 found that suppressing both direct nuisance terms moved the
chosen point closer on the nearby high-overlap disks. Test a practical
noise check on the original D-338 observed maps only. With both noise
streams of the same scene aligned on their common trial grid, take the
arithmetic mean of their scores before position selection and position
averaging. Compare each method with its own mean center. Record the
paired change, whether the peak moves closer on every nearby disk,
and whether control peaks or position-averaged control scores rise
on any disk. Compare mean-score peak distance with mean individual
distance. The mean score is a consensus statistic, not a joint
likelihood or independent replication. Do not remove shared errors,
combine controls with injections during prediction, or modify selection.

D-339 and D-340 disposition. Direct noise removal and smooth mismatch
removal have different effects on the fixed trials. Supplying both
components improved the selected locations. Averaging actual repeat
maps did not reproduce that result in the high-overlap arm.

### D-341 | Does a position selected in one exposure survive another?

Use the D-338 archive only. On every selected disk choose a peak on
one noise stream and evaluate its score minus the center score in
the other. Reverse streams. Select independently within the injected
and control images. Also evaluate each injected selection at that same
offset on the held paired control to diagnose recurring structure.
Compare with the integrated search and the center. A conservative
local update moves only if both streams strictly prefer each other's
peak to the center. When both pass use the candidate with the higher
worst-stream improvement, reverting to center for a tie between
distinct proposals. No tuning. Require closer positions on all near
disks without increasing mean selected control scores on any disk.
Report rejected updates, cross-stream transfer and all controls.
These masks are reused and do not give independent evidence.

Outcome in the [reciprocal check](generated/P6_arc_repeat_transfer.md).
Every arm failed the screen. In the high-overlap arm every transferred
near proposal also improved on center on its paired control. Keep the
existing detector and thresholds. Next separate coherent reconstruction
error from noise across offsets before designing any correction.

### D-342 | Which score contributions survive a change of noise?

Development analysis of the archived D-338 fine maps after D-341.
Compare each offset with its central score, using all noncentral
trials before any peak selection. For each signed term report the
median across sites of its root mean square over both streams and
its normalized agreement across streams. Exclude zero-energy pairs
from agreement only. Show control sites, controls at near sites and
near injections separately. For each D-341 positive transfer, check
whether the same offset would still beat center on the second stream
without each contribution separately. Also check injection-selected
offsets on their paired controls. Keep fits and choices fixed. No
retuning, independence claim or candidate promotion.

Outcome in the [term table](generated/P6_arc_repeat_terms.md).
High-overlap near preferences vanished when the known smooth mismatch
contribution was removed at the fixed proposals. Direct noise removal
alone left those preferences positive. Other arms show weaker reliance
on smooth mismatch. The injection contribution also repeats. Keep the
detector unchanged and next test whether the smooth contribution can
be predicted without looking at the candidate pixels or simulator truth.

### D-343 | Predict signed errors without borrowing the trial halo

Reuse only D-338 fixed development disks, masks and offsets. Freeze
the D-338 target-only filters, costs and positions. Use the full
lens-plus-source predictive covariance to regress target residuals on
optically disjoint donors. Project every fitted small-template offset
out of the whitened donor space before prediction. Unlike D-336, the
constraint covers the entire fine bank. No simulation truth enters the
predictor. Primary donors are the common remaining pool plus D-335
high-overlap pixels. Compare with the same common pixels plus matched
low, no correction and the exterior self prediction. Keep the common
pool so the constraint does not consume the entire matched set.

Measure prediction of smooth score differences relative to center,
excluding the center from squared error. Require strictly smaller
control error than all alternatives within each galaxy and noise
stream, and no increase in any control peak versus unchanged. Require
closer winning positions, no decrease in frozen signed halo response
and no decrease in refitted injection-minus-control score at the
nearest available trial in every near case. Compare positions with
the unchanged winner. Report ties as unchanged. No blind ranking or
new detector if any requirement fails. Frozen model-template invariance
does not guarantee preservation for actual simulated perturbations.

### D-344 | Separate training history and symmetry averaging in the P3 ResNets

Parallel exploratory internal validation only, no change to the P3 gate.
Use the original and revised scratch checkpoints. The revised probability
ensemble has already been inspected. Compare each original orientation
with the mean probability over all square symmetries, per seed and in
equal seed ensembles. Verify the internal split from train filenames,
image and checkpoint hashes and agreement with archived identity logits.
Keep any regressions. Report accuracy, NLL, class recall, calibration,
corrected and newly incorrect labels. Check matched initialization and
compare learning curves after the same number of epochs as the shorter
run and at selected checkpoints. Do not select a variant on the Kaggle
test folder. These are reused validation images, not independent evidence.

D-343 failed. The larger overlap arm reduced error relative to no
adjustment but did not reliably protect the real simulated change.
D-344 improved accuracy in both ensembles on reused validation images.
Calibration did not improve uniformly. Neither result changes the
frozen selection procedure.

### D-345 | Separate direct leakage from changes of the fitted correction

Keep D-343 sites, filters and noise pairs. Cross fitted operators and
donor masks between control and injection solely for diagnosis. Split
the change in the subtracted score into the effect of the input signal,
change in shot noise, change of masks and change of fitted operator by
symmetric endpoint averaging. Check closure at every offset. Report
signed components at the nearest trial on near sites, not just counts.

Also test an observable alternative that uses the whole disjoint pool
without donor selection. Use the identical full-bank constraint and
D-343 screen against all prior alternatives. Keep every site. Do not
use the counterfactual control to form an operational prediction.

D-345 failed too. The fitted operator was the largest absolute
contribution to the change of the D-343 correction at every nearby
trial examined. Holding the donor pool fixed did not solve this.

### D-346 | Which part of the fitted correction changes most?

Diagnostic only. Split the D-345 fit term at the mean paired image
and each endpoint donor mask. Cross the target filters, constrained
donor gain and the exterior prediction. Average marginal changes over
all replacement orders, then over masks. Require closure against the
archived fit change at every offset. No candidate selection from this
table. Separately report descriptive paired discordance for each
D-344 ensemble with the existing exact McNemar implementation, Holm
over the two recipes. Reused validation disallows confirmatory claims.

D-346. The donor gain was usually the largest fit contribution.
Separate covariance changes from changes in the protected directions
before proposing another filter. The revised ResNet ensemble showed
little evidence of an accuracy gain from orientation averaging on
reused validation data. Keep the identity reference.

### D-347 | Restore automated test collection with scientific dependencies

The previous GitHub run failed during collection. Newer analysis tests
import scientific and model code at module scope. Install those extras
in the existing matrix and use CPU wheels for model checks. Keep the
full test command, repository checks and paper checks. Only the physics
job needs the extra halo packages.

### D-348 | Is the protected subspace moving or is the regression changing?

Use only the development pairs and exact D-346 fit decomposition.
Within its donor gain contribution, swap the joint covariance and the
donor halo bank in both orders. Allocate their average increments with
the same external weights, endpoint masks and residuals as D-346.
Check closure at all offsets. Record magnitude and sign at the nearest
trial. These are counterfactual model combinations for diagnosis.
They cannot be used to select positions, and neither input is the
unique physical cause of a fitted change.

D-348 outcome. The changing bank contributed more to the donor gain
than the covariance at every sampled nearest trial. Test relaxing the
per-offset constraints while protecting the average response.

D-347 follow-up. Collection and the physics suite passed. The paper
builder treated a Kaggle worker verification receipt as a scientific
result. Exclude only the receipt shape without macro fields and the
local partial checkpoint directories. Continue to reject malformed
results, dirty macro inputs and uncommitted evidence.

### D-349 | Protect the mean halo and penalize offset-dependent leakage

D-348 suggests a risk from forcing the donor update to reject even
weak directions in the changing bank. On the same D-343 fixed target
filters and donor masks, force zero response to the equal-weight
mean donor template. Add the population covariance of the templates
over the existing uniform offset prior to the donor covariance. This
penalizes expected squared template removal at the modeled amplitude.
No tuned multiplier. Compare matched high (candidate) and matched low,
plus the high mean-only constraint without the penalty for diagnosis.
Repeat the D-343 criteria against no correction, self, matched low and
the D-343 hard high baseline for control contrast error. Compare peak,
near localization and both response measures with no correction.
Report theoretical leakage across offsets, measured against frozen
target predictions, and paired drift of the subtracted score at fixed
nearest offsets. Keep all failures and the blind detector unchanged.

D-349 failed. The alternative reduced drift but did not improve the
count of closer winners. Its constraint on the mean modeled template
did not preserve the signed response of every injected image.

### D-350 | Can blending the saved predictions rescue the screen?

Before learning mixture weights, check necessary conditions for any
single convex blend of D-343 and D-349 predictions plus no adjustment.
Use signed frozen response and independently refitted paired changes
at each nearby nearest offset. Also check each original winning control
trial against its own original peak. A linear combination preserving
each contrast cannot use a strictly harmful component when no remaining
component helps that row. Eliminate until stable. Compare the subsets
of conditions and all combined. Use exact arithmetic on the archived
floating-point predictions. Uneliminated weights do not imply a
feasible solution. No fitting, thresholds, or fresh test data.

D-350. On these saved maps only the unchanged score survives both
signal constraints. Control peaks alone also rule out any fixed
nonzero blend of the listed corrections.

### D-351 | Does a different mixture for every image or position suffice?

Diagnostic before learning weights. At each nearby injection compare
all strictly closer positions with every remaining position. For one
convex mixture per image, reject a closer trial if another noncloser
trial strictly dominates it under every archived D-350 method,
including no correction. Also check the more permissive case where
each position can use a different mixture. Bound its best possible
closer score by the largest closer endpoint and its competing score
below by the largest noncloser lower envelope. Require a strict gap
to rule it out. Report when neither bound excludes better positioning.
No signal or alarm constraints in this optimistic diagnostic.

D-351. At some sites a closer trial is dominated under every method.
One site remains blocked even by independent endpoint choices per
position. The bound covers the listed maps only.

### D-352 | Look for paired-only exclusion by combining inequalities

Independent review of D-350 found a stronger paired-only certificate
than row elimination. Verify without selecting sites or coefficients
by hand. Intersect the open intervals giving strictly negative
coefficients for each pair of paired-response inequalities. Use exact
rational signs and an interior point of the first nonempty intersection.
Report every coefficient for the witness. This is a retrospective
consistency check, not a new validation dataset or detector.

D-352. The paired constraints alone rule out a nonzero constant blend.
No reason to fit a weighting model on these same maps.

### D-353 | Protect the trial and changes under small position errors

Use a new predictor per trial. In whitened donor space exclude the
template at the trial and its local position slopes estimated by
least squares from immediate axial neighbors on the existing grid.
Keep boundary one-sided differences and all identifiable directions.
This replaces protection of the entire disk or its mean. Freeze
D-343 target filters and costs. A varying projection is a heuristic
score correction, not a normalized likelihood. Compare matched high
(primary), matched low and a template-only high ablation. Require
lower smooth control contrast error per group than D-343 none, self
and high, D-349 soft high and the new matched low. Require unchanged
or lower control peaks, closer winners and no loss in frozen or
refitted signed response on all corresponding cases versus unchanged.
No changes in sites, test access, calibration or detector promotion.

D-353 failed. Local protection preserved the fixed signal more often
than mean protection but did not increase the frequency of closer
winners. No operational changes. The initial launch stopped at the
dirty-tree guard before measurement. Replayed with the research note
committed. Do not search more mixtures on the same galaxies.

### D-354 | Where does the physical halo pattern disagree with the injection?

After D-353, diagnose the forward model before changing any detector.
Use every D-338 injected disk within the existing center tolerance
in both streams. Keep the fitted exterior, target, high partner mask,
and joint whitening fixed within each disk. Report target alone
as a check. Replay nearest native template power and injection term.
Move from nearest to supplied position, then supply the injected profile,
then change only integration and padding. At the latter settings cross
fitted and supplied deflections with frozen grid brightness, positive
exterior-only brightness refit and continuous supplied light. Reproduce
the simulated counts, including the sign of the perturbation.

Compare detector pixels before subtraction, after a signed source-only
exterior response, and after the joint lens and source response.
Report squared template error relative to signal power, cosine, norm
ratio and signal power relative to before. Check the cross term in the
error budget. Primary is target only, matching D-353. For each paired
change require a common direction in every row before describing it
as consistent. Record exceptions. A decrease in power alone does not
establish worse localization. This is a known-position diagnostic.
No blind score change, new galaxy, holdout, thresholds or claim.

D-354 complete. See [paired changes](generated/P6_arc_response.md).
The supplied source reduced mismatch throughout. Exact centering
and a new fit of the same light basis did not. Prioritize an
image-only change to the light representation. Keep lens and held
pixels fixed and distinguish response fidelity from localization.

### D-355 | Replace the light basis in the finite response only

Use the D-338 sites, all controls, both noise streams and the target
pixels alone. Reproduce every uncorrected map. Fix geometry, exterior,
weights, covariance and residual data. Change only the finite response
and its corresponding cost, over the complete disk at the search mass.
Use nonnegative exterior-only brightness at the original grid spacing
with cubic cardinal splines and the same coefficient gradient penalty.
Compare with the identical refit on linear hats and the original
nonlinear fit. No width choice from this experiment. Different support
and effective smoothness are part of the intervention.

Require lower joint relative squared mismatch at the nearest trial on
every D-354 injection than both alternatives, no higher peak in each
control, closer winners and no loss of signed fixed response or paired
nearest score change versus both on every nearby view. Report ties
as unchanged. Preserve failures. Do not replace the detector, rank
across disks, select more sites, tune the threshold or open the holdout.

D-355 failed the complete screen. [Paired results](generated/P6_arc_spline.md).
The image-only cubic fit reduced pattern error consistently, including
against the refitted linear grid. It did not improve localization
over the latter. No promotion. Separate the influence of the background
residual and noise from what improved patterns alone could achieve.

### D-356 | Can reducing exterior mismatch recover a unique nearest peak?

D-339 removed entire terms. D-355 improved local response without
moving the peak relative to a matched refit. On the D-355 nearby
injected maps, hold all templates, covariance, costs and fitted states
fixed. For each method ask whether the nearest trial strictly beats
every competitor as we scale the smooth term alone, direct noise alone,
both equally, or both independently from zero to full. Count wins with
neither error, each single error and both. Give the supremum common
retained fraction with strict victory continuously from zero, or no
margin if the nearest already loses. Use exact inequalities on archived
terms. Check both per-view and common feasibility. Do not use a favorable
scale in a detector. These interventions require the truth. They cannot
predict the effect of changing an exposure, retraining or removing
spatially varying residuals.

D-356 [margin results](generated/P6_arc_margin.md). Neither single
uniform suppression could recover a unique nearest winner. Some
locations remain blocked even with both terms scaled independently.
Do not fit such scales. Next check how the grid and the physical
response affect the ranking under idealized conditions.

### D-357 | Can template fidelity alone resolve the remaining ambiguity?

Use every D-354 nearby injection on the D-338 target grid. Reproduce
the original maps, then at each trial cross supplied source light
and padded integration with fitted versus supplied rays and scan
versus injected profile. Include a padded fitted-light scan baseline.
Keep residual data, joint covariance and exterior subtraction unchanged.
No truth in nominal scores. Supply the injection center as a separate
diagnostic column, excluded from all grid rankings. With the true
rays, light and profile, require the exact-center response to reproduce
the simulated change and maximize the signal-only score. Compare nearest
wins and metric distances over the original grid with and without
smooth mismatch and direct noise. Record whether the added physical
center strictly beats every grid trial under all terms. A failure here
cannot rule out improving the residuals themselves. No detector selection,
new positions for deployment, holdout access or detection claim.

D-357 [physical comparison](generated/P6_arc_oracle_grid.md) passes
the ideal closure check but the strongest possible supplied template
does not restore the observed location. Compare the pairwise physical
separation with noise and smooth offsets before testing further light fits.

### D-358 | How much of the ideal pairwise separation survives?

Replay D-357 at supplied geometry, light and halo profile. Use each
grid alternative and an added no-halo alternative separately. Compare
the best linear separation on the model crop, raw target, target plus
exterior and the actual frozen target score difference. Divide by the
standard deviation of a new noise draw under the injected mean.
Check the transpose by reproducing D-357 terms and the norm bound.
Compare actual smooth and noise offsets to ideal margins. For spatial
rivals report the nearest trial, the highest observed score outside
the original tolerance, and the weakest full-crop separation outside
it. Use all sites and streams. No optimization by observed outcomes,
false-positive inference, detector change or new images.

D-358 [separation](generated/P6_arc_separation.md) leaves a gap
between raw support and the frozen score on every no-halo comparison.
Next split it into the change of representation under subtraction
and the choice of score weights after subtraction. This is a design
diagnostic. Do not confuse the linear optimum with achievable search
performance under uncertain light.

### D-359 | Separate projection loss from score weighting

For each D-358 contrast compute the maximum fixed linear separation
after source-only or joint subtraction. Freeze actual geometry and
injected variance. Verify the bound by the independent noise-weighted
orthogonal projection of the physical difference. Decompose squared
crop separation into mutually telescoping gaps from omitted support,
joint projection and final weighting plus retained squared separation.
Report component shares and largest gap within support at the same
D-358 rival indices. The source-only projection is a separate reference,
not nested. Compare the signed smooth bias and original noise under
the joint projected noise-optimal rule before advocating reweighting.
Oracle experiments only. No change of any search.

D-359 [projection budget](generated/P6_arc_projection_gap.md) favors
examining omitted pixels and the exterior map before any further
weight tuning. With truth supplied, noise-optimal weighting fails to
rank the center above the no-halo alternative throughout.

### D-360 | Where is the unused physical contrast?

On the D-358 full-crop differences split the squared optimal linear
contrast into disjoint pixel sums. Partition into target, retained
exterior, opposite sector, other sectors, and remaining optical guard
pixels. Attribute overlapping guard footprints to a shared group.
For each region outside the fit, find the subset with no optical
overlap with the retained exterior. Check support, target and crop
totals against D-358 for every rival. Use the D-358 rival indices
and summarize without changing any masks or using observations to
choose pixels. Report the capacity of the eligible unused region.
No fit on guarded pixels or decision based on an injected location.

D-360 [partition](generated/P6_arc_footprint.md) finds eligible extra
contrast roughly as large on average as the target for a no-halo
rival, with much smaller gains for nearby shifts. Test a single
geometry-only enlargement using the entire eligible set. These
fractions are before prediction and cannot guarantee a gain.

### D-361 | Use every eligible pixel in a joint local score

On every D-355 pair use the complement of the exterior blur footprint
for the scoring pixels. Do not move or refit the exterior. Include
eligible guards jointly with all original regions, using the full
joint covariance rather than treating regions as independent. Cross
original and D-355 cubic patterns with target-only and eligible pixels.
Reproduce target scores and covariance predictions. No pixels selected
by observed amplitudes, cross-view outcome or simulated position.
Treat the enlarged cubic arm as the candidate. Against each other arm
require every control maximum no higher, every nearby winner closer,
and preserved signed nearest fixed and paired responses. Show nearest
wins and distances. Report increased projected signal power separately
from rank changes. Do not rank across disks, promote or tune on failure.

D-361 failed the [paired screen](generated/P6_arc_eligible.md).
The producer completed before the account interruption and its
archive verified. Decompose the gain in response and the change in
position contrast separately before changing a score. Keep the
existing detector and the independent evaluation sealed.

### D-362 | Does the added region distinguish neighboring positions?

Use the completed D-361 archive. Treat wide minus target score
as the incremental conditional contribution. Compare original and
cubic separately with no pixel changes. For all controls decompose
the change in the maximum into the mean increment across the uniform
disk and the residual after removing that mean. Report the number
of higher peaks after centering as an algebraic diagnostic only.
On the same nearby injections split the added nearest signal into
disk mean and deviation. Compare nearest with the observed wide winner
at fixed indices and split this margin into smooth mismatch, simulated
signal, direct noise and cost. Count signs. Compute how often the
nearest beats every rival on the incremental signal plus cost alone.
Verify conditional signal and template powers and Cauchy bounds.
No rescaling, score selection, new data or detector change.

D-362 [increment audit](generated/P6_arc_increment.md) complete.
The extra pixels carried position information, but the full increment
favored the selected rival. Subtracting a constant cannot correct
that ordering. Keep the detector unchanged.

### D-363 | Ignore the common extra-pixel pattern for location only

Keep the D-361 wide cubic score intact for presence. Reconstruct the
same masks, templates and exposures. For location only, whiten the
target first, then the additional pixels conditional on it. Profile
out one free amplitude along the uniform mean conditional template
in the added pixels. Leave target contributions intact. Use no labels,
noise draw, simulation component or true location to form a score.
Verify replay of the unprojected cubic score and signed components.
Compare the new location map to wide cubic, target cubic and target
original with D-361's paired screen. Require no higher map peak in
every control, strictly closer peaks and no loss of either transfer
in every nearby view against every reference. Show nearest wins and
distances. These control peaks concern the location statistic only.
No loss-dependent choices, calibration, new galaxies or holdout access.

D-363 [paired screen](generated/P6_arc_common_mode.md) failed.
An extra view within tolerance came with lost signed transfer
relative to the wide reference. The location statistic is rejected.
No change to presence, calibration or the deployment candidate.

### D-364 | Could a partial common-pattern correction recover location?

Use only D-363 and its parents. Vary the common conditional projection
strength from absent through full. For each nearby view allow even a
separate strength. Check whether the nearest trial can strictly beat
all rivals, whether any strictly closer trial can win, and whether
a positive strength can preserve the signed term versus wide cubic.
Also check if any positive strength can avoid raising ranking maxima
in all controls. Use exact linear inequalities on stored binary values,
including ties and endpoints. Do not select a strength or retest.

D-364 [strength bound](generated/P6_arc_common_bound.md) excludes
a nearest win in these views even with a separate best strength
per view. Stop adjusting the common halo direction. A next diagnostic
should estimate smooth reconstruction uncertainty from the exterior
without defining the error using a halo template.

### D-365 | Can exterior source-grid changes predict reconstruction errors?

Reuse all D-361 development pairs and its nearby subset. Fix the same
masked fit, variance, lens, blur, prior, joint transfer and whitening.
Use D-295 origins for signed light-only refits on exterior pixels.
Do not use D-295's full-image normalization. Freeze predictions before
reading diagnostic components. Check invariance to hidden observations.

Use the span of whitened changes from the original grid. Retain singular
values above the largest times machine epsilon times the larger matrix
dimension. Report fractions of smooth, direct noise and injected residual
energy in the span. Use 256 seeded isotropic frames per disk of the same
rank and dimension, shared across scenes and streams. Show rank/dimension
and the upper empirical 95th percentile as descriptive checks. Require
smooth alignment above that reference in all controls and nearby
injections, and a smooth-minus-halo gap above zero and its corresponding
paired random reference in every nearby injection. No pooled rescue.

Also test a signed prediction, the equal-origin mean change from the
original source prediction. Compare control error against noiseless
held light and observed values using fixed D-361 whitening. Require
both to decrease in every control. Measure how applying that change
to the exterior halo alone would affect the nearest wide cubic signed
term with the fit and filter fixed. Require no decrease in every nearby
view. No detector changes during this check. On failure stop this
candidate. Otherwise require the D-361 paired screen separately before
any promotion. No new galaxies or access to the independent holdout.

D-365 [exterior prediction](generated/P6_arc_grid_error.md) failed.
The two control errors fell inconsistently and the fixed halo
response sometimes fell. The post hoc same-site comparison found no
nearby site with a qualifying smooth-minus-halo gap on both streams.
Stop this correction before any score change or location search.
Investigate noise in the exterior fit separately from noise in
the brightness values before proposing another predictor.

### D-366 | Cross frozen reconstructions and exterior counts

Adopt the [research plan](research/P6_D366_plan.md) fixed at 8286633.
Use every D-365 control pair, sorted by galaxy and disk, in A/B order.
Before crossing, verify D-365 native uncorrected risks and D-361 wide
cubic scores, terms and energies. Require identical ordered support,
optics, grid, recipe and control mean. Repeat fits with missing hidden
pixels. Stop on mismatch, missing inputs or incomplete pairs.

Archive per-site identifiers and hashes, native checks, signed AA, AB,
BA and BB residuals and mean-input residuals in common noise units.
Store the m,f,c,i coefficients, cell energies including the signed cross
term, both independent-input risks and shared-input disagreement split
by mean and variance. Use squared norms per held pixel. For each fixed
wide cubic bank record every noncentral offset minus center, projected
cells and effects, held-noise and signed half-cost contributions.
Check diagonal score reconstruction, interaction sign, vector and
balanced energy closure. Store fit scale, exterior weight summaries
and active bounds for identity checks. No model, location or cut changes.

Route by the plan's equal-site galaxy means of pixel energies and each
bank's offset RMS. Require a unique common leader across all galaxies
and metrics using the specified floating-point tolerance. Any conflict
is mixed. Record the site rankings without selecting on them. Use the
plan's branch table only to choose the next diagnostic. No inference
from repeated sites to population performance. No independent holdout.

D-366 [report](generated/P6_arc_fit_noise.md) routes to the shared mean
in every galaxy across all metrics. The full masked-state replay passed.
Keep the detector frozen. Refitting source brightness at fixed geometry
and fixed scale is the next conditional check.

### D-367 | Refit light while switching the fitted geometry

D-366 routed to the mean. Reuse its control pairs and require the
full D-366 endpoints to replay. For each stream used as an anchor hold
its peak, variance, masks and source prior fixed. For each fitted ray
mapping use that anchor to solve the signed linear light fit from
each exterior exposure and from the control mean. Do not reoptimize
the nonlinear lens. Repeat the D-366 contrasts replacing fitted state
by geometry. Compute all effects on the common pixel scale and in each
unchanged bank. Check the mean-input predictions against a separate
coefficient solve. Require restoring the native lens feedback at the
matching geometry to reproduce both counts and mean endpoints.

Save identifiers, per-anchor cells, effects, mean-input residuals and
projected equivalents, and compare the mean-input source residual at
each matching geometry with its native joint residual. Split joint
energy into source energy, feedback energy and their signed cross term.
Compare the mean-input changes with the realized table mean. Record
geometry disagreement under both anchors. Report by site and equal-site
galaxy. Use the D-366 leadership rule over all metrics and anchors.
Treat conflicts as mixed. A persistent shared mean under source-only
fits does not identify the source as the cause. Before any new prior,
test whether supplying geometry or light removes that persistent term
on the same supports. No change to detection, data or holdout access.

[D-367 results](generated/P6_arc_anchor.md) again route to the shared
mean. The effect of lens increments varies by metric and site.
Retain the original detector. Compare each fitted ingredient against
its simulator counterpart before changing either fit.

### D-368 | Separate light paths and source structure on control means

Repeat the D-367 mean-input source-only residual at each native
geometry and anchor. Freeze the exterior and held masks, penalty,
peak, variances and both trial banks. Keep the native result separate
from its counterpart with simulator sampling and padded blur. Use
the latter as the comparison baseline. Substitute simulator rays with
a signed source refit on the exterior or continuous simulator light
at fitted rays or supply both. Require the last arm to reproduce
the control mean over the entire image. Retain the fitted grid
translation for supplied rays and repeat with a source-centered grid
as a sensitivity check. For continuous light always undo the origin.
Save signed residuals and projections, including the factorial
interaction. Use mean squared residuals and mean squared projections
over noncentral contrasts separately. Average disks equally per galaxy
and anchor, retaining site rows. Compare supplied rays in each grid
frame and supplied light with the padded baseline. Call a reduction
consistent only when lower by more than the D-366 numerical tolerance
on every galaxy, anchor and metric. Route to the consistently helpful
ingredient, both or neither. Treat disagreements as evidence against
a universal substitution. This is conditional attribution with
simulator assistance, never a correction or a blind search.

[D-368 results](generated/P6_arc_supply.md) route to neither.
Keep the detector fixed. The supplied rays and light jointly recover
the simulated mean. Substituting either alone gives conflicting
results, including disagreements between trial banks. Separate the
effect of changing the trial shapes from that of changing their
weights before considering a new source prior.

### D-369 | Cross projected search patterns with covariance weights

Use the archived D-368 residuals for every control, anchor and arm.
The [protocol](research/P6_arc_filter_cross.md) separates variation
of signed projections from reversals of mean square error. Require
a replay of both native banks and agreement with a direct covariance
solve before interpreting hybrids. Report signed effects before
squaring, ordering the pattern first. Average over offsets within
each disk and weight disks equally within a galaxy. Keep the anchors
separate. Use all specified galaxy rows and require unanimity.
Any conflict is mixed. Do not select a bank or change a score.

[D-369 results](generated/P6_arc_filter_cross.md) show predictive
weighting consistently leads variation in the tested projections.
Reversals have mixed attribution and depend on the disks included.
The [post hoc omission check](research/P6_arc_filter_cross.md) changes
no decision. Retain the detector and test the additive covariance
blocks before considering a new weighting rule.

### D-370 | Split predictive weighting by uncertainty component

Follow the [crossed covariance protocol](research/P6_arc_covariance.md)
on D-369 controls. Hold residuals and raw patterns fixed. Vary the
held measurement, conditional source and additional lens covariance
blocks in all combinations. Replay every endpoint and solve each
projection independently before interpretation. Compare signed effects,
energy reversals and disk omissions separately. No new detector or
threshold, no holdout access.

[D-370 results](generated/P6_arc_covariance.md) give a split baseline
and mixed reversal attribution. Neither source nor additional lens
uncertainty consistently explains the changes. Measurement variance
does not lead the galaxy means. Keep both fit terms and the detector
unchanged. Check directional prediction error against the native
uncertainty before proposing any reweighting.

### D-371 | Directional uncertainty on the opposite exposure

Use the [fixed protocol](research/P6_arc_directional_risk.md). Evaluate both
exposure orders with the fitting operator and patterns frozen. Compare
the stated variance with observed squared errors and conditional
fresh-draw risk. Compare within-disk ranks against measurement alone
and after dividing out that reference. Require agreement across
galaxies, orders and omissions. Both exposures influenced historical
site selection. This is a development diagnostic only.

[D-371 results](generated/P6_arc_directional_risk.md) show positive
rank agreement but inconsistent gain over the measurement reference.
The conditional expected error exceeds quoted variance despite fresh
noise alone falling below it. Retain the current detector. Check whether
signed smooth mismatch transfers across fits before attempting any
correction. No new calibration or localization claim.

### D-372 | Test signed transfer of the projected mean mismatch

Use [the archive-only protocol](research/P6_arc_bias_transfer.md).
Fix one trial bank at a time across both fits. Compare shared and
differential signed error, then compare full transfer with zero
correction and the opposite sign at unchanged conditional noise.
Check every disk omission and retain all exceptions. No correction,
image generation, weight tuning or holdout access.

[D-372 results](generated/P6_arc_bias_transfer.md) pass the aggregate
direction and transfer checks, with a disk exception. The oracle uses
the underlying simulated mean. Check the risk to archived paired halo
responses next. Keep the detector and thresholds unchanged.

### D-373 | Check interference before attempting correction

Freeze the [paired replay](research/P6_arc_interference.md) before
computing it. Separate equal subtraction from re-estimating the
amplitude in each map. Keep every site and both streams, with no
tuning on injection positions.

[D-373 results](generated/P6_arc_interference.md) reject both equal
subtraction and fitted removal. Narrower gaps did not produce
nearest wins. Fitted removal frequently reduced signed responses.
Keep the original detector. The next question concerns feasibility
of equal subtraction along this direction, without choosing a weight.

### D-374 | Is a different amplitude sufficient?

Fix the [exact comparison](research/P6_arc_signed_bound.md) before
reading the outcome. Separate failure against a rival from failure
on the no-halo controls. Include a signed ranking check to distinguish
wrong polarity from the need for a different direction.

[The ranking constraints](generated/P6_arc_signed_bound.md) conflict
within every nearby pair even with either sign allowed and controls
removed. Stop adjusting the amplitude along this direction. Keep
the detector unchanged. Next check the complete wide cubic ranking
with smooth mismatch and direct noise separated.

### D-375 | Which errors displace the wide cubic winner?

Follow the [pre-run plan](research/P6_D375_plan.md) on the D-361
wide cubic maps with D-373 distances and D-374 constraints. Keep the
operator and template cost fixed. Re-rank all trials for every pair
with smooth mismatch and direct noise independently present or absent.
Use D-373 numerical ties. Keep all tied indices and give no unique
win to a tie. Distances of tied winners are undefined. Compare the
nearest margin, tolerance margin and fixed rival gaps across arms.
Check all controls. Summarize nearby views separately. If nearest
fails in isolation on any nearby pair, route first to halo amplitude
versus shape. Keep the original detector and v3 seal unchanged.

[D-375 tables](generated/P6_arc_wide_rerank.md) and
[review](audits/P6_arc_wide_rerank_review.md) agree. Removing smooth
mismatch alone puts every nearby winner inside tolerance without
any exact nearest wins. Removing noise alone leaves fewer inside.
Removing both still leaves the nearest trial behind the same rival
on both streams of one site. The old limiting rivals there all lose
to the nearest on the isolated score. Re-ranking reveals a different
competitor. Each intervention raises some control peaks.

Follow branch A of the research plan. Test whether the predicted
halo template has the wrong amplitude or direction. No new detector
or localization claim. The original search and holdout stay unchanged.

### D-376 | Test halo template strength versus alignment

Commit the [strength and alignment checks](research/P6_arc_template_strength.md)
before running. Replay D-375, preserve all controls and split observed
from isolated scores. Test exact common strength bounds and per-trial
nonnegative scaling, distinguishing location preference from preference
over no halo. Route by isolated alignment. Do not change the detector.

[D-376 results](generated/P6_arc_template_strength.md) and
[independent checks](audits/P6_arc_template_strength_review.md) support
branch B. On the previously difficult patch the competing location
has better alignment under either isolated fit. A positive shared
strength cannot restore the nearest winner there. Separate amplitude
fits increase all observed control peaks without improving nearby
nearest or tolerance counts. Keep the detector fixed. Next check
physical template fidelity on the wide support and keep exact-center
closure separate from grid ranking.

### D-377 | Cross physical ingredients on the wide cubic maps

Run the [wide physical comparison](research/P6_arc_wide_physics.md)
after checking archive identities, exposure hashes and native timing.
Use the existing development data and local bounded workers. Separate
pixel sampling and padding, then cross the source, smooth ray mapping
and halo profile. Verify center closure outside the ranked grid.
Never change the detector or access the sealed ladder.

[D-377](generated/P6_arc_wide_physics.md) identifies source light as
the consistent isolated alignment lever at the difficult site.
Observed localization still fails with fully supplied templates.
The [audit](audits/P6_arc_wide_physics_review.md) documents the tied
rival reporting fix. Retain the detector. Use the archived joint
moments to separate persistent residuals from direct noise.

## D-378 · Joint ranking under fresh direct noise

Use the [fixed-fit protocol](research/P6_arc_joint_risk.md) and
archived development moments to separate location competition from
persistent residual bias. Keep controls, repeats and supplied inputs
explicit. No model selection on these outcomes.

The [whole-grid replay](generated/P6_arc_joint_risk.md) shows mixed
effects of smooth-residual removal. Exact localization remains weak
with supplied patterns under fresh direct noise. Keep the current
detector. Compare noise-aware weighting with intrinsic separation
of nearby trial responses in the same projected measurements.

## D-379 · Conditional grid separation and noise weighting

Compare the current score with a common-covariance Gaussian rule on
the same compressed development maps. [Plan](research/P6_arc_grid_information.md).
Use ideal trial discrimination and actual off-grid rankings separately.
Keep the detector frozen.

[D-379 results](generated/P6_arc_grid_information.md) show close
ideal competitors and unchanged observed localization counts.
Keep the detector unchanged. Trace information from detector pixels
to the projected scores to locate the limiting operation.

## D-380 · Follow the same finite perturbation through each measurement

Use [nested information checks](research/P6_arc_information_path.md)
to distinguish missing pixel support, exterior prediction and score
compression. Hold the D-379 rivals and development fits fixed.

The [nested replay](generated/P6_arc_information_path.md) locates
most of the fixed-rival loss before final compression. Retain the
guard and detector. Separate exterior cancellation from imported
noise before proposing any change.

## D-381 · Cross exterior response and exterior measurement noise

[Protocol](research/P6_arc_exterior_split.md) separates response
subtraction from variability in the external prediction. Use only
the existing development fits. Preserve the physical guard.

[The replay](generated/P6_arc_exterior_split.md) identifies imported
measurement noise as the larger conditional penalty across nearby
pairs. Keep the physical guard. Check which part of the exterior
predictor propagates this noise and how their shared errors interact.

## D-382 · Separate the coupled paths of exterior noise

Use the [source-first decomposition](research/P6_arc_noise_paths.md)
on fixed development fits. Keep the same exterior draw in both
paths, including the shared covariance. Retain the original guard.

[Reported separately](generated/P6_arc_noise_paths.md), the source
path tends to cost more for neighboring positions while lens
corrections often cost more for an injection against zero. Keep
both paths. Test lower source variance with observed residuals.

## D-383 · Average matched exterior measurements inside the predictor

Use the [paired exposure protocol](research/P6_arc_paired_exterior.md)
on development images. Retain original weights, both anchor orders,
and no-halo controls. Candidate selection requires all checks.

[D-383](generated/P6_arc_paired_exterior.md) failed the development
screen. Fewer exterior fluctuations did not translate into improved
nearest localization. Control peaks rose in some scenes. Preserve
the baseline and all failed comparisons. The post hoc variance
breakdown does not alter the decision.

## D-384 · Cross matched held and exterior measurements

[Fixed-anchor protocol](research/P6_arc_paired_regions.md). Use the
same two images and scoring covariance in every comparison. Keep
held pixels out of the fit. Preserve prior development safeguards.

[D-384](generated/P6_arc_paired_regions.md) failed all advancement
requirements except fixed-fit signed transfer. Close the fixed-fit
averaging branch and retain the original detector. The next open
question is anchor-dependent reconstruction on identical mean pixels.

## D-385 · Anchor dependence at fixed measurements

[Protocol](research/P6_arc_anchor_effects.md). Replay both D-384
fits on their common mean. Cross the exterior prediction, scoring
covariance and raw response. Check all trial differences and matched
controls. Do not restart averaging or change the detector.

[D-385 results](generated/P6_arc_anchor_effects.md) reproduce both
mean-image endpoints. Fitted weighting leads all-pair changes on
nearby injections and controls, with the smooth residual leading
the input decomposition. The regional result varies by site.
Keep the detector unchanged. Separate changes between fitted
covariance components before attempting stabilization.
[Verification](audits/P6_arc_anchor_effects_review.md).

## D-386 · Trace fitted weighting to changes in conditional uncertainty

Follow the [common-pixel protocol](research/P6_arc_anchor_covariance.md).
Retain both anchors and all D-385 contexts. D-370 also exchanged
blocks. The new diagnostic uses full scores on matched injected
and no-halo measurements and reconciles the earlier C attribution.

[Results](generated/P6_arc_anchor_covariance.md) and
[review](audits/P6_arc_anchor_covariance_review.md). Conditional
source uncertainty led nearby all-pairs changes under nested
allocation on injections and controls. The lens term can lead
with a fixed predictor and template. Changing source uncertainty
alone reversed the nearby winner pairs but did not consistently
reproduce full rankings. Retain the current detector and examine
how geometry and exterior precision enter the source solve.

### Documentation following D-386

The [README](../README.md) leads with the development search and
keeps image classification separate. The generator plots nested
D-386 score differences from the reviewed report and the original
and revised ResNet validation histories from the training archives.
It checks the committed vector charts alongside the generated text.
The plots reuse existing measurements. D-387 remains proposed.

## D-387 · Separate the complete source design from exterior precision

Follow the [prospective diagnostic](research/P6_arc_source_design.md)
and preserve the D-386 allocation. Record geometry and exterior peak
scale separately in the same replay. Interpret their split under
the stated follow-up rule. No detector selection or fresh evaluation.

[Report](generated/P6_arc_source_design.md) and
[verification](audits/P6_arc_source_design_review.md). Complete design
led consistently. Proceed to the planned scale check. Leave the
detector unchanged. The archive includes all switch combinations.

## D-388 · Separate ray mapping from peak normalization

The [conditional comparison](generated/P6_arc_source_scale.md)
qualified under D-387. Fitted mapping led consistently over the
observed brightness scale. The [review](audits/P6_arc_source_scale_review.md)
identified context dependence in regional effects. Investigate it
before changing weights.

## D-389 · Test mapping sensitivity in fixed contexts

Use the [interaction plan](research/P6_arc_source_interactions.md)
before considering a change to the detector. Use existing score
arrays, keep paired controls and report sign reversals explicitly.

[Results](generated/P6_arc_source_interactions.md). The geometry
effect on original winner contrasts kept its direction at nearby
injections. The regional effect could reverse with the surrounding fit.
No peak or precision interaction rivaled the average geometry effect
there. Investigate the remaining fit inputs.

## D-390 · Trace geometry interactions to individual outer inputs

Use the [edge comparison](research/P6_arc_source_outer.md). An
independent calculation previewed nearby reversal counts while
reviewing D-389. Treat this extension as exploratory. Check all sites
and magnitudes through a separate binary expansion.

[Results](generated/P6_arc_source_outer.md). The incremental lens
covariance interacts most strongly with geometry across the nearby
grids. Regional effects disagree by site. A stabilization screen
is warranted using complete covariance estimates from both fits.

## D-391 · Test a common precision for location scores

Use the [candidate screen and bound](research/P6_arc_source_pool.md).
Both fits provide a covariance for the same pixels. Preserve complete
blocks and score every native trial, with separate evaluation of
signal transfer and control maxima.

[Screen](generated/P6_arc_source_pool.md) and [review](audits/P6_arc_source_pool_review.md).
The radius count improved, but nearest location, signal and control
criteria failed. A common rival rules out a nearest gain under any
convex blend of these scores at each fixed start. Close this branch.

## D-392 · Bound nearest wins in the archived map family

Follow the [convex mixture check](research/P6_arc_source_hull.md).
Supply the true nearest trial only in the diagnostic. Check both
directions of the margin bound. Leave detector scores unchanged.

[Upper limits](generated/P6_arc_source_hull.md). A common rival
excludes a nearest win for every nearby site even when arbitrary
mixtures of the full crossing are allowed. Stop tuning convex
blends of these scores. Proceed to fixed-fit error separation.

## D-393 · Separate errors in the attainable margin

D-392 triggered the planned [term replay](research/P6_arc_source_terms.md).
An independent reviewer computed nearby counterfactual margins in
parallel with the D-392 review. Use those for verification only.

[Results](generated/P6_arc_source_terms.md) and
[review](audits/P6_arc_source_terms_review.md). Removing smooth
mismatch opens a feasible blend at 38709/210. At 135499/114 even
removing both terms leaves a shared rival. Check whether the
penalty or the underlying pattern preserves its advantage.

## D-394 · Profile template strength after separating errors

Follow the [alignment plan](research/P6_arc_source_alignment.md)
on all existing conditional maps. Evaluate a common positive scale
and independent fitted strengths separately. No new fits to galaxy
light or decisions on the holdout.

[Report](generated/P6_arc_source_alignment.md). The penalty favors
the nearest at 135499/114 but cannot offset weaker alignment. At
38709/210 some measured maps gain nearest wins. Check those gains
under exposure exchange and matched controls. Keep the baseline.

## D-395 · Exchange the exposure fits

Use the [paired comparison](research/P6_arc_source_exchange.md).
Check each profiled win under relabeling, compare the two possible
orders of averaging and fitting strength, and require comparison
with each rule's own control. Do not choose a favored orientation.

[Exchange results](generated/P6_arc_source_exchange.md) and
[audit](audits/P6_arc_source_exchange_review.md). Individual
wins depend on fit order. Shared strength retains a subset above
controls at one site using hybrid fits. Check dependence on the
direct signal before interpreting these. No candidate selected.

## D-396 · Test direct signal dependence at fixed reconstruction

Follow the [transfer protocol](research/P6_arc_source_transfer.md).
Reoptimize strength after removing the signal term and distinguish
loss of localization from loss of control separation.

[Replay](generated/P6_arc_source_transfer.md) and
[review](audits/P6_arc_source_transfer_review.md). Each clear
win at 38709/210 requires the direct term for localization. The
nearest margin moves adversely throughout 135499/113. Screen a
fixed symmetric rule across sites and keep the detector unchanged.

## D-397 · Reject or retain one symmetric assignment for further study

Apply the [fixed screen](research/P6_arc_source_crossfit.md) to
the observed gain found during exploration. Use identical strength
optimization for the paired reference and candidate. The rule was
chosen after seeing the development data and cannot validate itself.

[Screen](generated/P6_arc_source_crossfit.md) and
[audit](audits/P6_arc_source_crossfit_review.md). Reject the crossed
assignment despite a nearer winner at 38709/210. The control and
response vetoes both apply. Stop tuning this branch.

## D-398 · Consistent local light basis

Use the [cubic reconstruction plan](research/P6_arc_source_cubic.md)
to change the local design and lens derivative together. Keep the
finite templates, fitted geometry and variance fixed. No optimization
over mixtures. The profiled screen is primary.

[Comparison](generated/P6_arc_source_cubic.md) and
[review](audits/P6_arc_source_cubic_review.md). Errors in counts
decreased throughout. Both localization screens failed and the
profile rule lost the radius win at 38709/210. Preserve native
scoring and check the signed projections of the residuals.

## D-399 · Separate signed error contributions after the basis change

Use the [fixed-fit comparison](research/P6_arc_source_residuals.md)
to distinguish improved pixel errors from changes in the location
margin. Retain all sites and both bases.

[Residual analysis](generated/P6_arc_source_residuals.md) and
[review](audits/P6_arc_source_residuals_review.md). At 38709/210
the direct halo projection is canceled by smooth mismatch in both
fits. Noise by itself also prevents nearest wins at the tested
level. Keep the holdout closed.

## D-400 · Bound the effect of partial residual suppression

Use the [feasibility plan](research/P6_arc_source_feasibility.md).
Test all trial and matched control comparisons at the same retained
fractions. Never use a truth-selected correction to score an image.

[Bounds](generated/P6_arc_source_feasibility.md) and
[review](audits/P6_arc_source_feasibility_review.md). Only the cubic
model allows a shared solution across nearby sites. Check robustness
and separation from all controls before interpreting feasibility.

## D-401 · Check the size of the possible region

Use the [region plan](research/P6_arc_source_region.md) for all
controls and reflected direct noise. Before this check the D-400
review indicated a narrow bound on retained noise. This is an
exploratory verification on reused development scenes.

[Region](generated/P6_arc_source_region.md) and
[verification](audits/P6_arc_source_region_review.md). The cubic
region vanishes against all controls. Incompatible requirements
at 135499/114 and 135499/113 against 40818/162 explain the loss.
Stop global scaling. Inspect the false peak without using the
control or injection labels to set a correction.

## D-402 · Flag misleading peaks from exterior light

Commit the [exterior warning plan](research/P6_arc_exterior_warning.md)
before calculation. Use disagreement between the positive cubic
refit and signed joint prediction along each halo template. Keep
scores untouched and screen control peaks and signal interference
in both bases. The masks come from previously studied simulations.

The [control comparison](generated/P6_arc_exterior_warning.md)
rejects this advisory rule for both reconstructions. Signed
agreement often extends across the grid but the predicted
maximum misses many control peaks. A stronger warning on some
injected nearest trials also vetoes subtraction. No automatic
rejection, score adjustment or candidate selection. Record the
additional cutoff check separately from the original screen.

## D-403 · Test for shared prediction errors

Freeze the [comparison](research/P6_arc_shared_residual.md) before
replay. Compare signed versus positive reconstructions in held
pixels and in the detector's weighted directions. Verify the
archived subtraction by a direct solve, separating explicit noise
from error against smooth light at the existing fits. Use only
previously examined development inputs.

The [replay](generated/P6_arc_shared_residual.md) finds agreement
within each basis on the common target. Comparing across bases
often moves the peak even for the same positive residual. Keep the
common-target leader count descriptive. The subtraction can reduce
paired transfer and fails the nearest-location check. Preserve the
detector. Next isolate template transfer and covariance on a common
residual before considering any change.

## D-404 · Separate the transferred halo pattern and covariance

Use the [fixed comparison](research/P6_arc_shared_transfer.md) after
D-403. Change one factor at a time with an identical positive refit
residual. Compare all crossed cells at the same trial locations. No
hybrid is a calibrated detector. Keep the localization holdout sealed.

The [crossed maps](generated/P6_arc_shared_transfer.md) favor the
weighting branch of the plan for the next diagnostic. The pattern
still matters at individual rivals. No combination recovered a
nearest win. Preserve both original methods. Use the fixed positive
residual to separate uncertainty terms before considering calibration.

## D-405 · Break down the weighting change

Follow the [D-405 protocol](research/P6_arc_shared_blocks.md) on the
same development disks. Test conditional source versus lens uncertainty
while keeping the common measurement variance visible. Preserve both
template contexts and verify closure against the D-404 weight term.

The [block comparison](generated/P6_arc_shared_blocks.md) shows
galaxy dependence. At 38709/210 fixed-rival interactions and a
moving rival both contribute. The measurement term is shared by
construction. No weight change or recalibration follows. Examine
repeatability separately from the assumed model uncertainty.

## D-406 · Check repeatability conditional on the exterior fits

Freeze the [noise comparison](research/P6_arc_shared_repeat.md).
Use the existing simulation noise law for fresh hidden measurements,
respecting the shared measurement across both fitted filters. Compare
the exact fixed-rival probabilities and bounds with full-grid noise
draws. Keep both exterior fits and all search choices unchanged.

The [conditional bounds](generated/P6_arc_shared_repeat.md)
leave little room for nearest recovery from fresh hidden noise
alone. Separate failure to produce a positive score from losing to
a competitor. Log probabilities expose tiny Gaussian tails that
round to zero. Do not infer independent performance or alter weights.

## D-407 · Repeat the exterior reconstruction

Freeze the [comparison](research/P6_arc_exterior_repeat.md) and
dedicated noise keys. A and B are new development exposures of the
same galaxy. Compare their predictions and full filters independently
with one another and with the original. The clean hidden target
separates this question from D-406.

The [fresh refits](generated/P6_arc_exterior_repeat.md) preserve
much of the ordering without stabilizing the exact peak. Swapping
the whole filter moves injected contrasts more on aggregate than
swapping the prediction. A single favorable asymmetric swap does
not justify changing the search. Check whether a symmetric combination
can resolve the missed targets and whether any common convex weights
within a disk could do so, before considering a new reconstruction.

## D-408 · Can repeat combinations recover the target?

Freeze the [blend protocol](research/P6_arc_refit_blend.md).
Compare equal averages and bound the largest possible lead
over every rival and zero. Retain the distinction between
exposure-symmetric rules and a favorable choice made with truth.
Use only the existing development refits.

The [bounds](generated/P6_arc_refit_blend.md) exclude a nearest
win for every matched full mixture and every exposure-symmetric
full mixture tested. Stop tuning averages. Check spatial offsets
under the inherited tolerance. Separate a close rival from a
distant peak and separate direct light from fitted residuals.

## D-409 · Check positional offsets and paired control overlap

Freeze the [spatial check](research/P6_arc_refit_radius.md). Preserve
the nearest criterion and inspect the older localization radius as
a separate readout on the fresh refits. Compare no-halo peaks against
the same area before interpreting any apparent regional gain.

The [spatial comparison](generated/P6_arc_refit_radius.md) found
repeatable regional agreement above separate controls for Cubic at
135499/114. The averaged control peaks at that very location.
Test angular specificity at fixed offset from each disk center,
leaving the maps and peak-strength comparisons fixed.

## D-410 · Directional specificity on the original disks

Freeze the [angle sweep](research/P6_arc_refit_angles.md).
Use a common reference angle and the actual injection radius about
each disk center. This is a geometry check on fixed peaks only.

The [sweep](generated/P6_arc_refit_angles.md) shows limited specificity
of the recurring regional match. Stop optimizing the radius and map
mixtures. Check whether the exterior response assumed in the halo
template actually approximates the positive galaxy reconstruction
at a fixed lens geometry. Preserve the current detector and all
control comparisons until the forward response is checked.

## D-411 · Positive source response at fixed geometry

Freeze the [cost pilot](research/P6_arc_positive_response.md).
Reproduce a fresh development fit before measuring how a brightness
floor changes the response to an exterior perturbation. Leave both
the lens and detector unchanged.

The [pilot](generated/P6_arc_positive_cost.md) supports local
batches. Freeze the full D-411 protocol. Use the true injection only
to measure response on controls after trial calculation. Separate
sign and magnitude from ranking, and keep the clean target fixed.

[Full results](generated/P6_arc_positive_response.md). The constrained
response changes the signal slightly, with the average direction
sensitive to the galaxy sample. It changes no injected leader relative
to the signed source-only response and increases some matched control
maxima. Do not adopt either source-only replacement. Keep the original
joint detector. The larger lens response switch warrants separating
changes in the target, the original competitor and the strongest
remaining rival on the same archived trial grid.

## D-412 · Trace the lens switch at fixed and moving competitors

Freeze the [rival comparison](research/P6_arc_lens_rivals.md).
Separate the nearest score, original rival and switching penalty.
Retain all D-411 exposure pairs and controls and evaluate both
directions of the switch. Use the original residual throughout.

The [rival audit](generated/P6_arc_lens_rivals.md) found that
switching erases the nearby mean gain against the original rival.
Much of that fixed change appears in controls as well. Smooth
residual movement dominates direct response movement on average.
Keep the joint response. Before further refitting, check whether
the smooth changes repeat at fixed positions across exposure pairs
and whether a signal derived from the visible image could identify
them without using a control or the known position.

## D-413 · Predict the lens switch across fresh exterior refits

Freeze [the repeat check](research/P6_arc_lens_repeat.md) on the
D-411 archive. Keep the first peak fixed when testing the other fit.
Compare forecasts to zero and the other map's spatial mean. Audit
a full-strength transfer separately for signal loss and moving rivals.
No new fits, thresholds, holdout or changes to the running detector.

The [primary replay](generated/P6_arc_lens_repeat.md) fails both
checks. Forecasts on nearby controls are unstable across galaxies.
The transfer reduces the nearest paired advantage even in cases
where the direct projection increases. The [single-exposure check](generated/P6_arc_lens_single.md)
also fails to preserve the advantage. These are dependent checks
with clean hidden light and new exterior noise. Keep J. Investigate
the change in fitted residual separately from the filter change
before considering another correction. No claim of blind sensitivity.

## D-414 · Separate the prediction and filter in the paired loss

Freeze the [crossed replay](research/P6_arc_lens_cross.md) before
recomputing missing cross-scene terms. Retain the original positive
predictions and entire scene-specific scoring filters. Check both
switch orders and recover D-413 at every trial before interpretation.

The [D-414 attribution](generated/P6_arc_lens_cross.md) recovers
the observed paired loss. The prediction contribution to the change
is larger on average in the nearby group in both orders and across
omissions. The filter contribution is larger for each endpoint on
its own in that group. Keep J and distinguish target score recovery
from actual localization before changing any model.

## D-415 · Check whether the lost advantage explains the wrong location

Freeze [the margin replay](research/P6_arc_lens_margin.md) before
examining the outcomes. Keep the same competitors and zero rule.
Use the control prediction in the added change only as a simulation
diagnostic, with all other terms fixed. No new exposures or fits.

The [D-415 comparison](generated/P6_arc_lens_margin.md) shows a
nearby paired advantage gain in every direction for the artificial
maps. Neither produces a nearest win. Keep J and test whether the
problem persists in the original search when a halo-free fit supplies
the prediction, the filter or both. Only simulations provide these twins.

## D-416 · Freeze the original fit across matched development scenes

[Cross the original predictions and filters](research/P6_arc_lens_freeze.md)
and rank the isolated halo response under both filters. Retain the
moving competitors, control maxima, ties and galaxy omissions.
This uses simulated twins and cannot select a detector.

In the [original-fit comparison](generated/P6_arc_lens_freeze.md),
even the matched no-halo fit misses every nearest position once its
smooth residual enters the score. The direct maps locate some nearby
targets repeatedly, but both filters prefer a neighbor on another
disk. Keep the detector unchanged. Bound the effect of reducing the
smooth residual before investing in a suppression method.

## D-417 · Bound smooth residual tolerance on the fresh exterior fits

Use the [interval protocol](research/P6_arc_lens_bound.md). Keep
the halo projection fixed and scale the smooth score in the matched
control by the same fraction. Verify feasibility with an independent
optimization. No fraction is proposed for deployment.

The [interval check](generated/P6_arc_lens_bound.md) rejects any
common fraction for the original nearby search. Conflicting rivals
on a single exposure pair suffice. Freezing both parts at the
no-halo twin permits a narrow interval. This is a simulation
diagnostic with truth labels. Keep the detector unchanged.

## D-418 · Cross the components of the residual bounds

Freeze the [conflict check](research/P6_arc_lens_conflict.md).
Keep the matched no-halo scores fixed before scaling. Separate
whole-filter substitutions from changes in the direct projection.
Use the latter only for numerical attribution.

The [component comparison](generated/P6_arc_lens_conflict.md)
shows that the full control filter can remove the conflict within
B while leaving incompatible limits between A and B. Only the
complete control fit admits a common nearby interval among the
tested combinations. Keep the original search. Trace the change
in the physical template and covariance at fixed rival positions
before considering a method that uses observed pixels alone.

## D-419 · Cross scene-specific joint patterns and pixel weights

Freeze the [matched replay](research/P6_arc_lens_factors.md) before
reconstruction. Recompute projected energies for each template and
covariance combination. Check every original endpoint, both prediction
contexts, all moving rivals and the earlier residual bounds. Keep
simulation-only interventions outside the detector.

[Results](generated/P6_arc_lens_factors.md) and
[review](audits/P6_arc_lens_factors_review.md). Pixel weighting moves
the nearby full margins more consistently than the halo pattern.
The sign varies by disk. The control weighting with the original
pattern allows a common nearby interval only under a simulation-only
reduction of the smooth residual. No unscaled swap locates the nearest
trial there. Preserve the search and separate the covariance terms
before attempting to change any weights.

## D-420 · Separate the sources of fitted pixel weighting

Freeze the [matched block experiment](research/P6_arc_lens_blocks.md).
Vary the measurement, source and lens terms across matched scene
fits, keeping D-419 map definitions and spatial checks intact. Compare
all switch orders and hold the detector fixed.

[Results](generated/P6_arc_lens_blocks.md) and
[review](audits/P6_arc_lens_blocks_review.md). Conditional source
and lens effects are close for the nearby nearest margin. The source
term leads on grid contrasts. Only swaps including both terms allow
a common nearby interval after truth-assisted scaling. No full map
wins nearest. Keep the detector unchanged. Use archived maps to
separate additive changes, interactions and changes of rival.

## D-421 · Distinguish score interaction from rival changes

Freeze the [archived comparison](research/P6_arc_lens_interaction.md).
Test additivity before maximizing over locations. Keep direct halo
response, smooth reconstruction errors and competition from other
positions separate. Preserve the original detector and all earlier runs.

The [comparison](generated/P6_arc_lens_interaction.md) finds that
additive scores suffice for the primary shared interval only with
truth-assisted residual reduction. The joint map widens that interval
but lowers some direct scores relative to baseline and leaves every
full nearest search unsuccessful. Keep the detector unchanged.
Before altering the weighting, separate changes in the projected
halo response from changes in score normalization.

## D-422 · Separate projected halo response and score normalization

Freeze the [projection audit](research/P6_arc_lens_scale.md) on
D-420. Check both replacement orders, common and endpoint-dependent
scaling, all ranks and the earlier direct and full gap changes.

[Results](generated/P6_arc_lens_scale.md) and [audit](audits/P6_arc_lens_scale_review.md).
The projection leads the nearby joint declines at physical scale.
Relative scale changes can reverse the attribution while preserving
the final scores. Keep the filter and investigate normalized responses
within individual exposures separately from exposure weights.

## D-423 · Separate normalized response and exposure weighting

Freeze the [paired score analysis](research/P6_arc_lens_pairing.md).
Use D-420 draws only. Check both orders and equal weighting with
the same aggregation applied to the no-halo reference.

The [report](generated/P6_arc_lens_pairing.md) and
[review](audits/P6_arc_lens_pairing_review.md) locate the primary
nearby declines within the exposure responses. Equal weights do
not remove them. Retain the existing combination.

## D-424 · Recover the hidden injection norm

Freeze the [length and alignment replay](research/P6_arc_lens_norm.md).
Reproduce every D-420 endpoint and augment the development record
with signal energy only. Compare individual and stacked exposures.

The [replay](generated/P6_arc_lens_norm.md) separates the amplitude
question from the location question. In the primary comparison
weighted length leads changes of the direct target in magnitude,
while weighted alignment leads changes of its competitive margin.
The nearest winners are unchanged. Preserve the detector and
separate the prediction change from the original background error.

## D-425 · Separate the control-fit residual from the prediction change

Freeze the [paired response comparison](research/P6_arc_lens_response.md)
on existing D-420 development projections. Hold the filter fixed
and compare the target and competing locations in both orders.

The [comparison](generated/P6_arc_lens_response.md) finds a larger
absolute effect from the baseline residual than from the change in
prediction. A prediction change can still reverse a close contest.
The matched control is a diagnostic. No subtraction enters the search.

## D-426 · Check native control transfer across exterior refits

Freeze the [control comparison](research/P6_arc_lens_reference.md).
Measure same-pair filter mismatch and opposite-pair variation
separately while keeping their effect on the strongest rival.

The [screen](generated/P6_arc_lens_reference.md) fails. Lower average
prediction error still leaves differences large enough to displace
the peak. Exterior refit variation dominates mean absolute margin
changes. Reject cross-pair subtraction. Diagnose the variation
using the archived prediction and filter crosses.

## D-427 · Split the native control variation

Freeze the [nested attribution](research/P6_arc_lens_refit.md).
Compare changes of control prediction and control scoring filter
while holding the receiving injection fixed.

The [control crosses](generated/P6_arc_lens_refit.md) show that a
filter change can remove every nearby starting win. Prediction
also matters and the primary magnitude ordering fails an omission
check. Split the filter while retaining both prediction contexts.
No change to the detector.

## D-428 · Separate reference patterns from weights

Freeze the [metric replay](research/P6_arc_lens_metric.md). Refit
only the original development controls. Cross the transferred bank
and fitted covariance between exterior draws under both prediction
owners. Retain both D-427 paths.

The [replay](generated/P6_arc_lens_metric.md) identifies weighting
as the larger nearby contribution within the control filter.
The full roster fails the same stability check. Test one shared
covariance within each scene without using a control to score it.

## D-429 · Test within-scene covariance pooling

Freeze the [shared covariance screen](research/P6_arc_lens_pool.md).
Use only the original development exterior refits. Keep predictions
and transferred templates fixed and change the scoring covariance.
No twin or target position is available to the scoring operation.

The [screen](generated/P6_arc_lens_pool.md) rejects pooling. The
improved mean margin reflects the smooth component. Direct target
scores fall nearby and no nearest wins appear. Check the whole
precision interpolation family before spending time on partial mixes.

## D-430 · Bound partial precision mixtures before trying more weights

Commit the [continuous-path test](research/P6_arc_lens_path.md).
Use exact comparisons on the stored D-429 products with positive
energies. Give the trial nearest the injection the benefit of any
mixture on each pair. Keep the location test separate from the
direct-response constraint.

The [interval bounds](generated/P6_arc_lens_path.md) exclude nearest
wins throughout the precision segment, even with separate choices
for each disk and pair. Retire this search. Keep the native method
as the reference and investigate a constrained filter separately.

## D-431 · Remove the direction separating two exterior predictions

Test a [constrained filter](research/P6_arc_lens_null.md) on the
D-407 development disks. Use each exposure's measured exterior
counts and joint Cubic operator. Keep the D-429 screen. The
[report](generated/P6_arc_lens_null.md) shows that the better
average nearby margin does not yield nearest wins. The direct
response, paired lift and control safeguards also fail. Reject
the change. Test partial suppression from archived products.

## D-432 · Test partial suppression separately by exposure

Allow each exposure any strength in the [specified square](research/P6_arc_lens_square.md).
Every trial in a given exposure shares its strength. The
[bound](generated/P6_arc_lens_square.md) excludes nearest recovery
throughout the square on the pinned development products. A separate
concavity check confirms the conclusion. Retire this direction and
its scalar tuning. The next experiment should test whether the
visible arcs predict source structure missing from both fits.

## D-433 · Test shared source detail on reciprocal exterior predictions

Freeze [the validation design](research/P6_arc_detail.md) and
its settings before fitting. Reconstruct on the remaining pixels,
then condition once on the opposite strip. Compare the baseline,
independent detail and shared detail under the same optical masks.
Score the entire roster, including poor matches.

The [results](generated/P6_arc_detail.md) fail both the support
and prediction requirements. Sharing explains little of the
average reduction in squared error. The sign depends on the
galaxies included. The log score favors independent detail over
shared detail under every omission. Retain the original detector
and keep the localization screen closed. Audit the geometry and
the error model before considering another source prior.

## D-434 · Retire the reused sources and check geometry before adding detail

The [diagnostic](generated/P6_arc_correspondence.md) found unstable
region matches and prediction errors far beyond the stated uncertainty. Expanding the grid did not change paired coverage. Switching
the mapping changed support in both directions. Prediction errors
relative to clean validation data dominate the expected noise scale
even on controls. Geometry was varied only in the mapping diagnostic,
so this does not attribute the prediction errors to a specific cause.

Keep the detector unchanged. Retire this roster to regression tests.
The [source inventory](generated/P6_arc_source_inventory.md) found
no verified unused galaxy in the packed development pool after
accounting for prior training. Require an [independent cohort
review](research/P6_D435_plan.md) before further method selection.
The holdout stays sealed.

## D-435 · Require new source identities before changing the detector

The [field check](generated/P6_field.md) excludes HLF GOODS-South
because its proposed area intersects the conservative Euclid
exclusion list. This does not establish a duplicate. Existing
packed train and development galaxies are also accounted for in
earlier training. Keep the detector frozen. Use the [fixed precision
plan](research/P6_field.md) for both development and evaluation.
Only separate sky fields remain eligible for a metadata screen.

## D-436 · Keep the remaining fields together and check feasibility first

All [candidate caps](generated/P6_fields.md) clear the unchanged
prior-use veto. The same galaxy observed by multiple surveys still
counts once. Use one catalogue family, check its photometric
upper bound against the frozen group requirements and stop if
it cannot meet them. Defer fitting, downloading images and detector
development until the source gate permits them.

## D-437 · Keep the optical filter fixed and screen public catalogues

Use the field-specific release schemas. Retain corrected UDS and
AEGIS tables, with no substitute passband for GOODS-N. The
[photometric ceiling](generated/P6_field_photometry.md) permits
an ambiguity audit. No individual galaxy has yet passed all checks.
Retain the original detector. Keep the final holdout sealed.

## D-438 · Do not infer physical identity from extraction flags

The [ambiguity audit](generated/P6_field_ambiguity.md) shows that
a zero-warning rule would leave too few candidates. A deblending
flag is compatible with multiple physical explanations. We do
not use the target count to set rejection thresholds. Freeze all
selection until individual position and footprint evidence is
available. Do not reuse retired sources, start new fitting or
open the holdout. The [next step](research/P6_D439_plan.md) is
conditional on obtaining the missing evidence.

## D-439 · Catalogue precision cannot calibrate position errors

The [full-field check](generated/P6_field_positions.md) found
that formatting explains the coordinate differences. No
independent positions or centroid uncertainties were established.
Keep the original flags separate and stop before mask retrieval
or assigning physical groups. Check [visit provenance](research/P6_D440_plan.md)
before proposing more data. Detector frozen and holdout sealed.

## D-440 · Require distinct observation histories

[Archive documentation](research/P6_field_visits.md) shows why
filter entries can duplicate position measurements. The original
mosaic input lists could not be verified from the reviewed sources.
Require complete exposure lineage before estimating repeatability.
A date screen alone does not replace this requirement. Keep the
position and footprint checks blocked. No further transfer, tuning
or holdout access.

## D-441 · Verify individual Hubble exposures before using repeat positions

Exclude whole parent programmes from the published detection
inventory. Require later matched-filter imaging and a raw exposure
counterpart. Collapse repeated products and check observation sets
against archived visit times. The [coverage report](generated/P6_field_exposures.md)
shows that later visits cannot give direct same-band repeats for
the full sample. This establishes a coverage limitation. No model
decision, source assignment or holdout use. The [next plan](research/P6_D442_plan.md)
assesses internal epoch splits separately from external repeats.

## D-442 · Pair CANDELS periods within each sky block

Fix observation sets from the [schedule](research/P6_field_epochs.md)
before counting positions. Exclude the failed UDS visit. The
[footprints](generated/P6_field_epochs.md) support checking frame
redundancy. The original mosaic shares these observations. Keep
external repeats separate. No admission or model decision.

## D-443 · Separate backup coverage from photometric precision

[Redundancy](generated/P6_field_redundancy.md) remains sufficient
to examine a possible external control. Nearby visits can provide
backup in some cases. Duration differences and correlated errors
still require measurement. Keep all selection rules unchanged.

## D-444 · Require the same filter for the external check

The [comparison](generated/P6_field_transfer.md) shows limited
later coverage even for the centres with internal backups. UDS has
no compatible repeat pair. Reject a cross-filter substitution.
Stop empirical calibration and check identifiability before
any request for more observations.

## D-445 · Repeated positions alone cannot calibrate the combined image

The [exact calculation](generated/P6_field_identifiability.md)
finds an unresolved variance tradeoff when both visit pairs can
share errors. An arbitrary shared displacement is also invisible.
Stop before setting any positional threshold. Require
[independent calibration evidence](research/P6_D446_plan.md).
The detector and holdout remain unchanged.

## D-446 · No verified independent position calibration in the reviewed products

[Reference review](research/P6_field_references.md) and
[independent check](audits/P6_field_references_review.md). Frame
alignment and source-specific uncertainty answer different
questions. Keep identity assignment blocked. Reopen only with
evidence for the relevant relative positions and measurement
procedure. No new input, transfer, detector change or holdout access.

## D-447 · Check relative errors directly before any grouping

The [pair calculation](research/P6_field_relative.md) gives the
range of possible true distances under explicit limits on local
distortion and remaining error. The [review](audits/P6_field_relative_review.md)
confirmed the strict exclusion rule. The helper has no connection
to the detector or source assignment. Published alignment scatter
does not establish those limits. Keep the identity screen closed
and preserve the original protocol.

## D-448 · Require an independent position for the same light

[Research and method](research/P6_field_centroid.md) ·
[Independent review](audits/P6_field_centroid_review.md).
The Webb alignment history varies by reduction. Published recovery
experiments do not establish the required extended-component position
limits in either field. Keep the interval calculation isolated from the
detector. Require [transfer evidence](research/P6_D449_plan.md) before
any use. No source assignment, new field data or holdout access.

## D-449 · Filter overlap cannot certify galaxy positions

[Report](research/P6_field_passbands.md) and [review](audits/P6_field_passbands_review.md).
SPAM offers additional spectral leverage in AEGIS. A shorter interval
between nominal Webb bands intersects the Hubble stack in both release
scenarios. The conditional checker distinguishes a brightness change
from a centre shift under supplied assumptions. No validated operator,
component match or position accuracy was established. Keep the identity
screen closed. No new observations, fitting, training or holdout access.

## D-450 · Spatial spectra help distinguish knots, pair accuracy remains open

[Field review](research/P6_field_spectroscopy.md) and [audit](audits/P6_field_spectroscopy_review.md).
The settings calculation checks wavelength margins and printed-redshift
rounding. The coordinate checker tests whether measurements preserve
the total and first moment for a fixed component. The missed-light
bound shows how to turn independent limits on omitted flux and distance
into a limit on position error. Neither field has those validated inputs
for the required pairs in the evidence reviewed. Preserve the identity
rules and [require independent bounds](research/P6_D451_plan.md).
No field acquisition, detector work or holdout access.

## D-451 · Stop the wide-image calibration route

[Field evidence](research/P6_field_outskirts.md) and [independent checks](audits/P6_field_outskirts_review.md).
The two fields have complementary studies of light recovery. Neither
provides the required individual limits through sky subtraction,
component assignment and transfer into the Hubble detection image.
The regional inequality gives a sufficient check for future calibrated
bounds. No limits were inferred from stacks or a chosen matching radius.
Preserve all results, source rules, retired scenes and sealed holdout.

The README generator now reads the archived supervised Model I rows,
checks their maximum against the saved summary and labels that comparison
post hoc. The reference paper resolves the macro averaging question.
No new detector run or performance claim. [Next scope review](research/P6_D452_plan.md).

## D-452 · Keep the stronger-model objective and separate the paper decision

[Evidence review](research/P6_D452_scope.md) and [comparison plan](research/P6_D453_plan.md).
The audited reliability results and post hoc model diagnostics answer
different questions. Retain the owner's goal of superior measured
performance. No controlled external win has been established. Keep
Stage 3 open, the D-451 stop in force and v3 sealed. A narrower paper
requires explicit review. The next task is a documentation-only check
of comparator feasibility and the evidence needed to resume.

## D-453 · Require a matched blind location win

[Comparison specification](research/P6_D453_comparison.md) and
[review](audits/P6_D453_review.md). Stop before compute. The catalogue
screen does not establish independent source groups. Preserve the
D-435 design and D-451 calibration decision. Require a reviewed
image-only Native comparison, retain nearest-location gains and
test alarm plus location on all injections at a common smooth alarm
budget. Keep the classifier and external spatial claims separate.
Reopen intake only for new qualifying evidence. No detector change,
threshold selection, v3 access or phase promotion.

## D-454 · Require evidence outside strict repeat support

[Methods review](research/P6_field_capacity.md), [capacity bounds](generated/P6_field_capacity.md)
and [independent checks](audits/P6_field_capacity_review.md).
A feasible sample from this roster alone would require both fields.
Even maximal overlap with the compatible later visit pairs leaves some
required deblended representatives outside that support. No threshold
or identity follows from this count. Reopen only for independently
validated error and correspondence evidence under D-453. Preserve the
cohort rules, detector and sealed holdout.

## D-455 · Separate evidence for distinct emitters from galaxy identity

[Evidence and algebra](research/P6_field_spectral_overlap.md) and
[independent review](audits/P6_field_spectral_overlap_review.md).
Retain every admissible joint assignment of lines to components.
A shared systemic shift must be excluded under all of them to challenge
a common host. Missing counterparts or inconsistent measurements leave
the case unresolved. Even a conditional exclusion cannot certify a
catalogue partition. No transferable validation outside strict repeat
support was established. Keep the intake stop, group rules and v3 seal.

## D-456 · Account for unequal alarm thresholds before testing superiority

[Design](research/P6_comparison_budget.md) · [Calculation](generated/P6_comparison_budget.md) ·
[Audit](audits/P6_comparison_budget_review.md). Retain D-435 and D-453.
Bound the paired alarm-plus-location gap across smooth quantile brackets
with fixed predicted positions. Allocate independent groups to reduce
the joint error bound without consulting the roster. The strict maximum
can miss genuine signals. Study [power sensitivity](research/P6_D457_plan.md)
before any adoption. No new eligibility evidence, no revised allocation,
no detector change or sealed access.

## D-457 · Keep calibration sensitivity separate from alarm control

The [power study](research/P6_comparison_power.md) compares extra controls
with equal additions to evaluation under stated assumptions. The
[illustration](generated/P6_comparison_power.md) does not validate those
assumptions. Correct hits may change across a gap that smooth examples
never occupy. [Review](audits/P6_comparison_power_review.md) accepts the
algebra only. Investigate a direct fixed-bracket check without estimating
an unsupported slope. Preserve all field, model and holdout stops.

## D-458 · Measure correct locations that can switch at fixed cutoffs

[Design](research/P6_localization_pilot.md) and [review](audits/P6_localization_pilot_review.md).
Use the adverse paired endpoint directly to assess a future fixed
comparison. Keep switch sums as a sensitivity diagnostic. Separate
and combined upper bounds can trade places. Preselect the procedure.
Require a separate budget and disjoint groups before any pilot. Stop
pending independent component and position evidence. No more assumed
sample-size sweeps, detector changes or v3 access.

## D-459 · Require independent galaxy identities before testing lens geometry

[Director’s report](research/P6_D459_director.md) · [Review](audits/P6_D459_review.md).
Stop at the [reference request](upstream/D459_reference_request.md).
The reviewed examples cannot validate both missed companions and false
splits. Separate the missing evidence from the residual errors on prior
simulations. Preserve all results, the detector and sealed v3. The
[calculator](../scripts/s3_geometry_power.py) reads the pinned D-435
design and inverts the group-win probability at the existing sample
size. The exact alternative is illustrative only. The [claims register](claims.md)
records the block. Preserve allocation, decision thresholds and phase.
After qualification, compare the same hidden smooth light under both
ray mappings. A failed coverage or precision check leaves the cause
unresolved. No detector training follows from this review.

### D-459 follow-up · Check the inspection history before using the catalogue

The [atlas evidence](research/P6_D459_source_check.md) identifies an
inspection database worth asking about. Even a complete list of review
decisions needs independent validation. Keep intake closed. Preserve
the geometry minimum, disjoint evaluation and sealed v3. No new
experiment, model claim or authorization follows. The
[question for the curator](upstream/D459_atlas_request.md) remains unsent.

## D-460 · Predict companion positions from one anchor

New owner instruction allows public measurements as supplied and rules
out contact. Keep the independent tests intact. [Protocol](research/P6_counterimage.md)
and [results](generated/P6_counterimage.md). The oval potential reduced
the set penalty but lost close matches and predicted more unmatched
images. Do not deploy. The [solver](../src/lenser/counterimage.py)
enumerates stationary images for the [runner](../scripts/s3_counterimage.py).
The [report](../scripts/s3_counterimage_report.py) checks fold summaries.
[Audit](audits/P6_counterimage_review.md). Freeze the [next objective](research/P6_counterimage_metric.md)
before testing. No independent samples or detector improvements claimed.

## D-461 · Fit the shifts in observed positions jointly

Keep the same lens family, controls and test positions. The [solver](../src/lenser/counterimage.py)
estimates the smallest coordinated movements of the observed images
that would send them to a common source under a local approximation.
The [runner](../scripts/s3_counterimage_metric.py) pairs predictions
against archived D-460 attempts. The [report](generated/P6_counterimage_metric.md)
shows close matches recovered only partly while set error and extra
predictions increased. The [locked screen](research/P6_counterimage_metric.md)
failed. Stop fitting this catalogue. Keep the detector and D-459
requirements unchanged. [Checks and replay](audits/P6_counterimage_metric_review.md).

## D-462 · Stop before image intake

[Review](research/P6_D462.md) and [calculation](generated/P6_public_sample.md).
Count unique published hosts at most once regardless of the number
of quasar sightlines. The [script](../scripts/s3_public_sample.py) checks
the component totals against the paper and tests one documented direction
against the existing sky veto. The [report](../scripts/s3_public_sample_report.py)
recomputes these checks from pinned inputs. Neither extra observations
nor a spectral extraction using the same image boundaries supplies
independent identities. Intake blocked. The parent spectroscopic survey
is an approval-dependent metadata lead only. No changes to D-459 or
the detector. [Audit](audits/P6_D462_review.md).

The reviewer identified a frame label error. The final replay uses
ICRS and records Astropy. Keep both archives. The [current report](generated/P6_public_sample.md)
checks agreement to angular roundoff and requires identical decisions.

## D-463 · Stop the parent survey before image intake

The [producer](../scripts/s3_muse_fields.py) checks directions and the
prior-use ledger, verifies public Hubble footprint responses against
separate counts, pairs products by exposure and joins fields sharing
observation IDs. The [report](../scripts/s3_muse_fields_report.py)
replays the [upper bounds](generated/P6_muse_fields.md) from committed
metadata. Even the count before field exclusions fails the geometry
minimum under intact discovery cubes. Unverified identities or permissions
cannot raise it. No source admitted or detector tested.

[Review](audits/P6_D463_review.md) identified stale-cache risk. The
reader now verifies exact field and request binding as well as response
length and checksum before reuse. The original snapshot remains intact.
Only the [finite observing-block design](research/P6_D463.md#single-alternative-for-approval)
is proposed for approval. No study or search authorized by this decision.

## D-464 · Stop at the observing frame

[Plan](research/P6_D464_plan.md) locked before counting. The
[query reader](../scripts/s3_frame_tap.py) checks separate archive
counts and binds cached files to exact requests and hashes.
[Selection](../scripts/s3_frame.py) applies prior-use vetoes, projects
sky polygons, and joins intersecting products. The [archive](../scripts/s3_frame_archive.py)
retains the graph and metadata receipts. The [report](../scripts/s3_frame_report.py)
checks the graph with a second traversal and certifies the matching
using an equal vertex cover. The polygon library was isolated from the
model environment.

[Decision](research/P6_D464.md) · [Counts](generated/P6_frame.md) ·
[Audit](audits/P6_D464_review.md). The geometry minimum is numerically
possible in the nominal graph. The independent identity, validation
and annotation rights gate fails for the records reviewed. The intact
frame also falls short of the combined study size. No population
selection or detector run. Stop until a specific existing licensed
validation record can be linked. No changes to thresholds or holdout.

The reviewers found that distinct MUSE products reuse observation
identifiers. The [link audit](../scripts/s3_frame_links.py) connects
them within the saved graph. The [replay](../scripts/s3_frame_links_report.py)
checks that closure with a second algorithm. Use the smaller
[observation-linked count](generated/P6_frame_links.md) when discussing
feasibility. This sensitivity check adds no observations or hosts.
The explicit lock check now covers the TAP reader as well.

## D-465 · Stop before assigning galaxy identities

The [extractor](../scripts/s3_identity_magnus.py) reads published
observation keys. The [matcher](../scripts/s3_identity_reference.py)
keeps the D-464 exposure graph intact and joins the original programmes
by receipt. It separates direct MUSE product hits, same-field Hubble
programme compatibility on those edges, and broader programme matches.
The [offline report](../scripts/s3_identity_reference_report.py)
checks the pinned archive and counts a connected block once across
all leads. Local receipt replay matched. The stricter continuation
check changed no extracted keys.

[Decision](research/P6_D465.md) · [Reach](generated/P6_identity_reference.md) ·
[Audit](audits/P6_D465_review.md). Even the inclusive union of the
listed keys falls short. Broader releases lack the required independent
recovery evidence. No host admitted. The unknown remainder is not a
rejection count. Stop until the licensed blind reference described
in the decision is available. Existing geometry and detector criteria
stand. No holdout or outreach.

## D-466 · Refsdal cannot certify component ownership

[Evidence, proposed falsification test and unsent question](research/P6_D466.md) ·
[Recorded lineage](generated/P6_refsdal_ancestry.md) · [Review](audits/P6_D466_review.md).

The [offline reader](../scripts/s3_refsdal_ancestry_report.py) verifies
the pinned graph and programme archive, takes the MACS1149 publication
link, and follows each shared Hubble exposure and ESO observation
until no new cubes remain. It checks the D-465 block label before
printing the identifiers. It never selects galaxies. A separate
camera supplies distinct possible inputs, while the published map
shares observational constraints and excludes difficult light.
No verified independent component labels, signed light errors or
licence covering the required failed cases. Geometry remains blocked.

Stop for owner review. A masked prediction pilot can falsify a proposed
reference only after independent provenance, physical constraints,
rights and approval. No change to source, detector or holdout rules.

## D-467 · Test a spectral measurement before using a foreground model

[Evidence and calculation](research/P6_D467.md) · [Audit](audits/P6_D467_review.md)

The OB2 spectrum shows the foreground lens between S1 and S2. Its
published extraction uses Hubble information, and the offset frames
can contain galaxy light. The priority is to learn whether independent
sky estimation, slit placement and light calibration are possible
before seeking spectra. Use the existing Hubble profile only as a
comparison after unblinding.

`foreground_share.py` bounds how much of a spectrum can come from
the foreground by checking which mixtures of line strengths could
give the observed contrast. It converts that range to a band fraction
only with bounded, positive colour conversions for the same aperture.
It uses exact fractions to preserve endpoint cases. A contradictory
mixture raises an error. The tests use algebraic examples only.

BLOCKED for measurement and geometry. Even an exact aperture sum can
hide a shift of the host centre. Keep the original block intact, the
detector frozen and the holdout sealed. No acquisition or outreach.

## D-468 · Retain the OB2 raw pairs and stop at absolute registration

[Evidence](research/P6_D468.md) · [Inventory](generated/P6_refsdal_ob2.md) ·
[Independent review](audits/P6_D468_review.md)

The metadata reader joins the science templates across UTC midnight.
It checks the night tally, traces each visible-arm calibration tree to
the same flux standard, and compares the nominal slit coordinates with
the paper. The report recomputes from the saved fields, checks the
frozen observation block and optionally verifies the local metadata.
A different OB key cannot make this a new galaxy.

Both nods targeted the object. Shared response calibration, uncertain sky
and a difference between acquisition header filters and the paper prevent
a direct foreground assignment. The simulated correction flags qualify
the automatic atmospheric setting. Relative motion is consistent while
absolute registration remains unresolved. No new data request, pixels,
training or holdout access. Further work requires separate approval.

## D-469 · Stop before fitting the Refsdal acquisition

The owner approved the acquisition and reference-star test.
[Protocol](research/P6_D469_protocol.md) fixed the geometry before the
catalogue query. The [producer](../scripts/s3_refsdal_registration.py)
checks separate counts and a mirror of the same release,
propagates the Gaia entries, projects each rectangular field and tests
for disjoint surrounding stars. The [reader](../scripts/s3_refsdal_registration_report.py)
verifies the pinned archive and derives slit-relative coordinates and
a supplementary acquisition-reference proximity check.
[Tests](../tests/test_s3_refsdal_registration.py) include altered inputs,
motion conventions, independent WCS projection and enclosure.

The [results](generated/P6_refsdal_registration.md) fail even optimistic
coverage. The same side of the detector supplies every common motion
candidate. We rejected a weaker translation-only substitute. The
[decision](research/P6_D469.md) keeps image access, spectral inference,
source admission and detector development stopped on this route.
No new threshold, holdout access or external contact.

## D-470 · Close Refsdal registration at the missing sky reference

The [producer](../scripts/s3_refsdal_calibration.py) joins instrument,
night-log, recipe and quality-control records to the D-468 exposures.
The [reader](../scripts/s3_refsdal_calibration_report.py) checks the
pinned records and exact calibration parents, then reports the
acquisition history, nod geometry and unresolved shift fields.
[Tests](../tests/test_s3_refsdal_calibration.py) include altered
calibration lists, incomplete programme queries and independent
projection arithmetic. The [audit](audits/P6_D470_review.md) records
the validation fixes.

An internal lamp can measure motion within the instrument. It cannot
observe a common sky offset shared by the science pairs. Neither the
recorded steering changes nor a separate flux standard supply the
missing sky measurement. Keep both QC readings and the unresolved
filter discrepancy. The [decision](research/P6_D470.md) closes this
route before spectra. Leave the alternative imaging question unsent.
No change to the admission criteria, holdout or detector.

D-470 replay follow-up. The Linux check exposed a platform difference
in exact replay. [Reader and independent arithmetic check](audits/P6_D470_review.md#portability-follow-up)
isolate the numerical tolerance to the nearest adjacent floating-point
value of a recalculated sine. Keep all other comparisons and the
archive hash exact. No changes to any observational acceptance criterion.

## D-471 · Ask whether false peaks transfer from a matched training control

Stay in P6 Stage 3. Preserve the D-470 stop, including the platform
replay fix on main. No new calibration record reopened Refsdal. Defer
Coma. Propose a synthetic development screen separate from every
existing real-source and evaluation allocation.

The [plan](research/P6_D471.md) addresses a repeated localization
failure. In a training pair use the smooth image to name a competing
location, then charge that location on the injected map. Exchange
smooth controls between different sources with the same foreground
to test whether matching matters. Keep one image at inference. Require
matched angular recovery and nearest wins, smooth control, lift protection
and no missing outputs against all designated controls. Stop on failure.

[Parameters](../configs/p6_s3_d471_proposal_v1.yaml) are proposed choices.
The [calculator](../scripts/s3_d471_design.py) sums exact binomial
tails and counts planned fits. [Tests](../tests/test_s3_d471_design.py)
cross-check ranks, angular coverage, budgets and execution refusal.
[Separate ancestry check](../tests/test_s3_d471_ancestry.py) pins the
historical solver metadata. [Independent review](audits/P6_D471_review.md).
No empirical result or training approval. Ask first for the excluded
fixture stage. Require separate authorization for a full screen.

### D-471 · Approve the excluded engineering check only

The owner authorized implementation, registration and a private GPU
check. [Fixture contract](research/P6_D471_fixture.md) supersedes the
proposal's CPU-only provision for this check. Keep the original duration
and scientific gates. No training approval. A negative or partial receipt
ends the check. A successful host exit only means a receipt may be available.

The renderer checks an independent mass integral and compares both the
images and their small difference with finer sampling. The historical
detector takes detached single crops. The second pass rebuilds the grid,
fields and decisions in reverse crop order. The spatial loss checks use
hand-set logits and derivatives to distinguish matched from switched
controls. The packer verifies permitted history, pins the old numerical
kernels and projects only necessary blobs into an isolated repository.
Verify the receipt against that projection before considering any further
work. [Review](audits/P6_D471_fixture_review.md).

### D-471 · Owner-directed Mac execution after queue cancellation

Both private Kaggle submissions were cancelled in queue. Neither supplied
a result. [Mac amendment](research/P6_D471_fixture.md#mac-execution-amendment-before-any-draw)
registers an explicit local CPU launch under a separate tag. The launcher
checks original input blobs before executing only the excluded check.
A separate output directory prevents overwrite. Keep draw details private.
No change to inference, tolerances or statistical gates. A local pass
would leave CUDA, training and detector performance untested.

### D-471 · Accept local engineering parity only

The independent readers agreed on [the engineering decision](audits/P6_D471_fixture_review.md#mac-receipt-review).
Keep the post-run [arithmetic control](generated/P6_D471_mac_audit.md)
separate from the predeclared check. It examines warning messages and
latencies without drawing scenes, fitting models or changing thresholds.
The receipt passed. Backend agreement and GPU costs remain open. Do
not infer trained localization, authorize training or reopen a used
fixture. Preserve the separate real-source and observational requirements.

### D-471 · Register fixed numerical prerequisite

The owner authorized a staged check subject to all scientific gates.
[Protocol](research/P6_D471_numerics.md). Compare each warning site
with scalar arithmetic. Test the real fit acceptance predicate using
known statuses and explicit optimizer return faults. Require rejection
of every failed attempt before scoring. Preserve the closed Mac checks
and cancelled jobs. Stop on a failed control before any device job,
training or scientific draw. No change to original choices or limits.

### D-471 · Stop at the numerical prerequisite

[Evidence](generated/P6_D471_numerics.md) ·
[Independent audit](audits/P6_D471_numerics_review.md).
The fixed products agreed with the scalar reference within the
registered bounds. The caller accepted deliberately failed auxiliary
fits and invalid gradients. The all-controls rule blocks device work,
training and screening. Preserve the failure record and all earlier
results. Any future guard needs a prospective review and must reject
invalid raw gradients before clipping and account for every attempted
fit. No change to the detector, scientific choices or real-source gates.

### D-471 · Register separate optimizer safety controls

After the owner reviewed the numerical stop, authorize only the
[prospective safety check](research/P6_D471_safety.md). Keep the
frozen detector unchanged. Check every optimizer attempt before reuse,
including discarded candidates on both planes. Inspect raw derivatives
before projection and each visible intermediate before consumption.
Require exact valid-path agreement and correct rejection at the injected
fault. Keep the original negative evidence. Stop before further work
even on a pass and present the bounded comparison for approval.

### D-471 · Numerical safety check passes for proposal only

[Registered evidence](generated/P6_D471_safety.md) and
[review](audits/P6_D471_safety_review.md) verified rejection before
operator construction and exact parity on the declared valid inputs.
Preserve the old failure evidence and the matrix warning inventory.
The guard adds checks around the frozen detector. Its scientific
performance and cost on unseen images remain unmeasured. Submit the
[bounded synthetic comparison](research/P6_D471_screen_request.md)
for owner review. No device launch, scientific draw or training.

### D-471 · Register isolated GPU readiness only

The owner approved the [fixed-input device check](research/P6_D471_readiness.md)
from `4f68161`. Package only inspected files. Start the conservative
wall clock at issuance and include setup and queue time inside the
internal execution limit. Verify the queue ceiling separately. Require
agreement with independent derivatives, unchanged CPU/GPU tolerances
and complete receipts. A scheduler success alone has no scientific
meaning. Stop on a failed control and before any further experiment.

### D-471 · Stop at the first hardware disagreement

Registration `679cb14`, receipt verifier `46d200e`, archive `fb4d6d4`.
[Evidence](generated/P6_D471_readiness.md) · [Independent audit](audits/P6_D471_readiness_review.md).
The service completed the job and the numerical checks rejected its
update. End readiness here. Preserve the losses, nominations and
gradient comparison including all failing rows. A separate approved
backward-path diagnostic would be needed to assign a cause. Do not
reinterpret cold timings as sustained throughput or release training.

### D-471 · Register a bounded backward diagnostic

From `78b01a1`, the owner authorized a separate [fixed-algebra diagnosis](research/P6_D471_backward.md).
Keep earlier failure evidence and all thresholds. Run the short local
integrity check first. Require its full receipt and independent review
before the sole permitted GPU probe. Measure the real gradient path
and cut operations apart with common operands. Compare against explicit
double precision, release no weights and stop on ambiguous evidence.
Measured means trace collected. No readiness attempt or science approval.

### D-471 · Close the backward investigation without attribution

[Protocol and findings](research/P6_D471_backward.md) ·
[Measurements](generated/P6_D471_backward.md) · [Audit](audits/P6_D471_backward_review.md).
Tag `d471-backward-v1` at `219d841`, read-only verifier and archive
writer `786e57e`, receipts `80a46f3`. Common operands locate the
head-bias discrepancy in a reduction. Other CUDA convolution derivatives
exceed the registered direct-sum model. A specific implementation error
is unestablished. The verifier checks the saved signatures of the sums,
the step formula, deployment and resource account. Preserve the failed
gate, close this diagnostic and make no detector or tolerance change.
Do not schedule another readiness run or any scientific work.

### D-471 · Separate execution evidence from arithmetic hypotheses

Base `bd9fb7c`, [read-only analysis](research/P6_D471_execution.md)
and [review](audits/P6_D471_execution_review.md). Reader `16e8e85`
joins each derivative to its actual receiving edge and bounds the
conditional residual from the saved local reference. The flags for
ordinary parity and conditional error occur in different rows. The
archive cannot identify the executed plans or the flagged coordinates.
No historical result is reclassified.

Register [one prospective exact primitive](research/P6_D471_primitive_plan.md)
as `d471-primitive-plan-v1` and the separate [transparent arithmetic
design](research/P6_D471_transparent_plan.md) as `d471-transparent-plan-v1`.
Both records freeze designs only. No launch permission. Require owner
approval and demonstrated instrumentability before any submission.
Stop if that evidence is unavailable. No readiness or training release.

### D-471 · Close the live capture route at the precondition

From `440be5d`, [host and instrumentation review](research/P6_D471_capture.md)
and [independent audit](audits/P6_D471_capture_review.md). The exact
hosted build has no verified observer meeting the registered requirements.
Stop the primitive without implementation or submission. Both design
tags and all historical evidence remain unchanged.

Reader `6b6d1a0` [prices the alternative](generated/P6_D471_budget.md)
by debiting prior reservations, counting auxiliary reversals, and
charging GPU wall time on both ledgers. Its additional AdamW counts
come from archived common-gradient comparisons. The cost examples
are conditional. Only the proposed isolated filter-gradient cost test
is up for owner review. No alternative code, timing, readiness or
science is approved.

### D-471 · Freeze one isolated dW cost screen

Owner approved the [bounded proposal](research/P6_D471_capture.md#one-feasibility-test-for-owner-approval-only).
Use `d471-dw-cost-v1` for this [protocol](research/P6_D471_dw.md)
and [review](audits/P6_D471_dw_review.md). The [fixed recipe](../src/lenser/d471_dw.py)
commits to bytes before execution. Separate arithmetic and indexing
checks guard the cost measurement. The private packer projects only
the reviewed calculation. A single-use supervisor alerts the operator
for cancellation. The comparison uses the joint ledger's unrounded
limit. No readiness, historical replay or training permission.

### D-471 · Close the queued version without a timing result

[Operational record](generated/P6_D471_dw.md) and [post-submission review](audits/P6_D471_dw_review.md#after-submission).
The tagged script and returned source match. Stop Session was requested
and acknowledged on time. The [receipt reader](../scripts/s3_d471_dw_report.py)
verifies the submission, ordering and empty inventory. It rejects any
measured time or performance verdict. Preserve the full project debit
independently from platform billing. No retry or alternate backend.
Keep all prior decisions and the sealed holdout intact.

### D-471 · Register an independently charged GPU cost attempt

[Protocol](research/P6_D471_dw2.md). Preserve the closed submission.
Charge the new private job separately, which tightens the affordable
wall time. Use the identical artificial operands and kernel. Check that
a GPU context exists before loading the code. Require a human-operated
stop in Active Events if waiting, and recognize the service's terminal
acknowledgement. [Tests](../tests/test_d471_dw2.py) check the schedule
boundary, projection, alerts and one-use lock offline. No model run.

### D-471 · Close the measured derivative screen

[Result](generated/P6_D471_dw2.md) · [Audit](audits/P6_D471_dw2_review.md).
The isolated calculation cleared the arithmetic controls and its share
of the time ceiling. The [reader](../scripts/s3_d471_dw2_report.py)
checks service and local provenance, the output hashes, timing and
integer budget comparison. Preserve the service size discrepancy
alongside matching repeated downloads and HTTP body lengths. Stop as
registered. No extra attempt, training decision or localization claim.

### D-471 · Close the full method after offline feasibility review

[Evidence](generated/P6_D471_close.md) · [Reasoning](research/P6_D471_close.md)
· [Review](audits/P6_D471_close_review.md). Staged FP32 rounding
reproduces each retained failing Kaggle optimizer example. The archive
cannot attribute every failure. Even the fast projection misses the
observed allocation's limit. The single-card exception depends on
unverified rates and allocation. No new readiness registration or run.
Retain the failed gate and the isolated derivative pass separately.

### D-472 · Proposed paired spatial contrasts

[Paper design only](research/P6_D472_proposal.md). Change what is
learned by using same-site contrast differences across training twins.
Test on a single anonymous image. Preserve both protected controls and
the matched learner comparisons, all original decision rules and the
observational gates. Require approval before any new implementation
or fixed-input cost study. No grant for scientific draws or training.

### D-472 · Paired arc contrasts pass fixed algebra, full screen closed on cost

[Tagged contract](research/P6_D472_cpu.md) ·
[Measurements](generated/P6_D472.md) · [Audit](audits/P6_D472_review.md).
The [streaming estimator](../src/lenser/d472.py) and independently written
[QR reference](../src/lenser/d472_reference.py) agree on the artificial
panel. The [controls](../src/lenser/d472_checks.py) expose pairing effects
and changes in the smooth penalty under different recipient masks.
Keep the [screen rules](research/P6_D472_screen.md) and
[decision arithmetic](../src/lenser/d472_decision.py) prospective.

The [wall watchdog](../scripts/s3_d472_watch.py) and
[single-use CPU supervisor](../scripts/s3_d472_cpu.py) are spent.
The [receipt reader](../scripts/s3_d472_report.py) verifies provenance
and applies the [original budget calculation](../scripts/s3_d472_budget.py).
The protected comparison exceeds the available time including replay,
stress and common overhead even if learning were free. Stop before draws.
Only a separately approved [scheduling study](research/P6_D472.md#one-alternative-for-separate-approval)
could test the alternative. No efficiency trade for a weaker baseline.

### D-473 · Schedule distinct exposures concurrently

The [registered CPU-only test](research/P6_D473_cpu.md) leaves each
reconstruction and its two mass banks together. The
[controller](../scripts/s3_d473_cpu.py) gives different images to
isolated processes. [Map and history checks](../src/lenser/d473.py)
retain exact bytes, while the [ledger](../scripts/s3_d473_account.py)
charges the slowest whole batch, full replay and stress.
The [reader](../scripts/s3_d473_report.py) checks the original receipt
against registration and the post-write clock.

[Scheduling GO](generated/P6_D473.md) on artificial inputs.
[Independent audit](audits/P6_D473_review.md) confirms the change in
projected cost. Historical estimates are preserved. Full scientific
screen NO-GO. The only proposed next action is a separately authorized
[excluded physical check](research/P6_D474_request.md). Preserve the
same decision arms, endpoints, independent-source gates and holdout.

### D-474 · Close the excluded physical check on the configuration warning

[Registered](research/P6_D474_cpu.md) before use. An uncreated private
configuration directory stopped the controller during cosmology import.
Preserve [the failure and ledger](generated/P6_D474.md), [audit](audits/P6_D474_review.md)
and [evidence table](generated/P6_D474_evidence.md). Charge the entire
reservation. No image, scoring time, recovery result or scientific release.
No retry. [Startup-only proposal](research/P6_D474.md#smallest-next-decision)
requires separate approval. Never reopen v3 or a spent attempt.

### D-475 · Close physical recovery at the protected time limit

The [isolated startup](research/P6_D475_start.md) reproduced the missing
configuration warning and verified the corrected cold environments.
The separately [registered CPU attempt](research/P6_D475_cpu.md)
completed the excluded physical controls and serial references.
The first concurrent batch exceeded the live integer limit before
acceptance. Preserve the [failed receipt](../results/p6/s3_d475_cpu_v1.json),
[full debits](generated/P6_D475.md) and [audit](audits/P6_D475_review.md).
Do not treat time at interruption as completion time. Keep both
reservations and the earlier offline charge spent. No resubmission,
replacement schedule, training or holdout access.

**Decision — keep the prospective D-472 scientific screen closed.**
Limit the [manuscript outline](research/P6_D475_outline.md) to the
[previously audited classification evidence](generated/P6_D475_evidence.md).
Retain the paired-control detector as an untested question. No claim
about the effect of the intervention follows from this engineering stop.

### D-476 · Register the external comparison design and withhold execution

The [decision package](research/P6_D476.md) separates [classifier
reliability](research/P6_D476_classification.md) from [blind localization](research/P6_D476_localization.md).
Tag `d476-external-design-v1` freezes a design only. Paired must pass
against the source exchange and physical controls. The extra comparisons
use the remaining error budget. The added upper bound asks whether even
the useful size of gain over exchange can be ruled out.

The [reader](../scripts/s3_d476.py) checks fixed historical aggregates,
calculates exact binomial rank risks and accounts for replay and timing
stress. The [ledger](generated/P6_D476.md) leaves the spent attempts
closed. A serial funding scenario gives no timing credit for sharing or
concurrency. External execution costs are unresolved. No scientific run.

The [anonymous manuscript](generated/P6_D476_manuscript.md) and
[coverage figure](generated/P6_D476_coverage.svg) draw only on historical
simulation results. The control included shape summaries. Preserve
class-specific refusal counts as post hoc. See the [independent review](audits/P6_D476_review.md).
