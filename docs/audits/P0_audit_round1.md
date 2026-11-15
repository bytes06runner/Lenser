# P0 audit (Setup)

- Date: 2026-11-15
- Reviewer: independent reviewer sub-agent
- Repo commit audited: `7e564bc621a08a60c8b965e2fb211f181fac6887` (branch `main`, working tree clean, in sync with `origin/main`)
- Inputs: the repo, the P0 phase goal and the P0 checklist only.

## How the checks were run

- `make clean-clone-test`: fresh clone of HEAD into `.clean_clone/`, `uv` venv (CPython 3.11.16), install, `pytest`. Printed: **90 passed, 1 skipped** (the skipped test is the network test, skipped by design).
- `make test` in the working repo: **90 passed, 1 skipped**.
- `LENSER_NETWORK_TESTS=1 pytest -k real_arxiv`: **1 passed** (live arXiv lookup works).
- `make paper`: `make_macros: wrote 0 macros`, `check_language: 3 files, 0 problems`, `verify_bib (offline): 0 entries, 0 failing`, PDF skipped because `latexmk` is not installed. Exit 0.
- `.venv/bin/python kaggle/jobs/_template/run.py --local --out <scratch dir> --allow-dirty`: ran chunk000-chunk002, wrote `results.json` with full provenance (`git_commit` = audited HEAD, `git_dirty: false`, `n_total: 3000`). Exit 0. A second run without `--allow-dirty` also exited 0 (tree was clean).
- Adversarial checks were run from a script in a scratch directory against throwaway git repos (results in rows 9-24 below). No repo file other than this audit was changed.
- Upstream DeepLense README fetched from `raw.githubusercontent.com` (treated as data); upstream `main` HEAD is `0f17e80b4e8e5a720aeeea563573881ccd70adb0`, matching the commit named in `docs/upstream/README.md`.

## Checklist table

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | Gate: `make clean-clone-test` passes | `Makefile:48-52` | PASS | 90 passed, 1 skipped (network). |
| 2 | `make test` passes in working repo | `Makefile:21-23` | PASS | 90 passed, 1 skipped. |
| 3 | `make paper` runs macros, language check, bib check; PDF only if LaTeX exists | `Makefile:40-45`, D-010 | PASS | 0 macros, 0 language problems, 0 bib entries; PDF skipped as documented. |
| 4 | Kaggle template runs locally and resumes | `kaggle/jobs/_template/run.py`, `tests/test_scripts.py:169` | PASS | Local run works; resume test passes. See defects 6-8 for the Kaggle path. |
| 5 | CI runs the same thing as `make test` | `.github/workflows/tests.yml` | PASS | CI runs `make test PY=python` (same pytest) plus `make paper`. It installs with pip instead of uv and does not run `clean-clone-test`, which is acceptable because a CI checkout is itself a clean clone. No lock file: dependency versions float (numpy resolved to 2.4.6 today). |
| 6 | Required scaffold exists (src, scripts, configs, tests, docs, kaggle/jobs, results, paper, pyproject, Makefile, CI, CLAUDE.md, HANDOFF, HANDOFF_LOG, decisions, claims, Kaggle template) | `git ls-files`, `tests/test_repo_hygiene.py:10-22` | PASS | All present. `docs/audits/` exists but is empty and untracked before this file. |
| 7 | Every number in docs comes from a script/results file | README, CLAUDE.md, docs/*.md, docs/learning/P0_explained.md | PASS | No scientific numbers. Fixture values (3000, etc.) live in tests. "80% confidence" in README is an illustration, not a result. |
| 8 | Unsourced factual numbers | `run.py:37` ("Kaggle sessions end at 12 h"), D-001 ("3.11 is the safest match for Kaggle's image") | UNCLEAR | Factual statements about Kaggle with no source; not results, but should be checked against Kaggle's docs before they drive decisions. |
| 9 | Seal refuses a tampered sealed file | `src/lenser/seal.py:71-84` | PASS | Changed `labels.csv` -> `SealError: seal broken: changed=['labels.csv']`. |
| 10 | Seal stays valid after tamper + re-seal | `seal.py:59-68`, `.gitignore:20-21` | FAIL | Deleting `SEAL.json` and calling `write_seal` again after tampering lets `open_sealed_set` succeed. `SEAL.json` is gitignored, so nothing in git anchors the seal. See defect 1. |
| 11 | Seal refuses if model edited after freeze | `seal.py:109-114` | PASS | `SealError: model file differs from frozen manifest`. |
| 12 | Seal refuses if freeze tag predates prereg tag | `seal.py:98-99` | PASS | `'prereg-v1' is not an ancestor of 'models-frozen-v1'`. |
| 13 | Seal refuses with no tags / missing freeze tag | `seal.py:94-97` | PASS | Both refused. |
| 14 | Manifest is read from the tag, not the working tree | `seal.py:103-106`, `tests/test_seal.py:87` | PASS | Works with lightweight and annotated tags (checked both). |
| 15 | "prereg and freeze tags exist, in that order" (CLAUDE.md rule 3) | `seal.py:46-48, 98` | UNCLEAR | Both tags on the same commit are accepted (`merge-base --is-ancestor X X` is true). Whether that counts as "in that order" is not stated. See defect 10. |
| 16 | Tags force-moved after retraining | `seal.py`, D-005 | UNCLEAR | Retrain, recommit manifest, `git tag -f models-frozen-v1` -> opens. Known and documented in D-005; the stated defence ("the audit checks tag dates") has no tooling yet. |
| 17 | `results_io` refuses dirty-tree results | `src/lenser/results_io.py:70-74` | PASS | Modified tracked file -> `ResultsError ... uncommitted changes`; `allow_dirty=True` writes with `git_dirty: true`. |
| 18 | "A result from uncommitted code cannot reach the paper" (D-003, P0_explained answer 1) | `src/lenser/provenance.py:67-76` | FAIL | A results file produced by a brand-new, never-committed script is stamped `git_dirty: false` and accepted. See defect 2. |
| 19 | `LENSER_GIT_COMMIT` override only used on Kaggle | `provenance.py:61-63, 73-74` | FAIL | Setting the variable locally with a modified tracked file gives `git_dirty: false` and any commit string; `write_results` accepts it. See defect 3. |
| 20 | `make_macros` refuses dirty results | `scripts/make_macros.py:67-68` | PASS | `MacroError: written from a dirty git tree`. |
| 21 | `make_macros` refuses hand-written results; "Hand-written JSON fails validation and cannot reach the paper" (`results/README.md:5`) | `make_macros.py:56-76`, `results_io.py:32-45` | FAIL | A bare hand-written JSON is refused, but a hand-written JSON that copies the schema string and the nine provenance keys (any values, `git_dirty: false`) is accepted and turned into `\AccFake = 0.999`. Untracked results files are also used. See defect 4. |
| 22 | Leakage check by hash and ID | `src/lenser/hashing.py`, `tests/test_hashing.py` | PASS | Correct for exact duplicates; limitation (near-duplicates) is stated honestly in the module docstring and D-004. |
| 23 | Kaggle checkpoint restore path matches output path | `run.py:94, 119-121`, `kaggle/jobs/README.md:33-36` | UNCLEAR | Code is internally consistent (`/kaggle/working/outputs/<job>/checkpoints` written, `/kaggle/input/*/outputs/<job>/checkpoints/*.json` read). Whether Kaggle mounts a kernel's previous output at exactly `/kaggle/input/<one level>/` could not be verified without running on Kaggle. |
| 24 | Resume is safe | `run.py:89-99, 121-131`, `src/lenser/checkpoint.py` | FAIL | Changing `CONFIG["n_per_chunk"]` from 1000 to 10 and re-running into the same output folder reuses the old chunks: provenance says `n_per_chunk = 10` but results say `n_total = 3000`. See defect 6. |
| 25 | Kaggle job runs exactly the pinned commit | `run.py:67-86`, `kaggle/jobs/README.md:12-13` | FAIL | The package is installed from the pinned commit, but `do_chunk()`/`combine()` run from the pushed copy of `run.py`, which is never compared with the pinned commit. Provenance still claims the pinned commit and forces `git_dirty: false`. See defect 7. |
| 26 | No secrets committed | `git ls-files`, grep for tokens/keys, `kaggle.json`, `.env` | PASS | Nothing found. `kaggle.json`, `.env`, `*.token` are gitignored. But see defect 5 (token persisted in Kaggle output). |
| 27 | `.gitignore` keeps files that must be committed | `.gitignore` | PASS (with note) | `git check-ignore`: `models/FROZEN_MANIFEST.json` not ignored (good); `results/kaggle/<job>/<run>/results.json` not ignored (good); `results/kaggle/**/checkpoints/` ignored (good); `data/sealed/<set>/SEAL.json` **is** ignored, which is what makes row 10 possible. |
| 28 | Citations added in P0 | `paper/refs.bib` | PASS | `refs.bib` has no entries. The only reference-like IDs are test fixtures (`tests/test_scripts.py`): arXiv 1909.07346 and DOI 10.3847/1538-4357/ab7925, both resolved live to "Deep Learning the Morphology of Dark Matter Substructure" (ApJ, 2020). |
| 29 | Brief links marked unverified; none promoted | `CLAUDE.md:9-10`, `paper/refs.bib`, `docs/claims.md` | PASS | Warning present in CLAUDE.md. `overview.md` (58 links) has no warning banner of its own; nothing from it is in refs.bib or claims. README links only to the DeepLense and DeepLenseSim repos (not citations). |
| 30 | `docs/upstream/README.md` summary matches upstream "Contributing and collaboration" | upstream README at `0f17e80b...` | PASS | All points match (email first with the four items; focused reproducibility issue with path, commit, environment, command, error; no broad cleanup PRs; PR names directory, tags only the listed contributor, explains what/why/how tested; email if contributor unavailable). Small note: the licensing bullet comes from the separate "Citation and licensing" section, not "Contributing and collaboration". |
| 31 | Pre-registration ordering: no governed results exist | `results/`, `data/`, `models/`, `git tag` | PASS | Only README/.gitkeep files; `git tag` empty locally and on `origin`. |
| 32 | Commit identity | `git log` | PASS (with note) | `7e564bc` authored and committed by `bytes06runner <cybrobasics@gmail.com>`. Initial GitHub-created commit `ff8644c` is authored by "Srijeet Prasad Banerjee <cybrobasics@gmail.com>", committed by "GitHub <noreply@github.com>" (expected for a web-created commit). |
| 33 | No Co-Authored-By / "Generated with" in commit messages | `git log --all --format=%B` | PASS | None. |
| 34 | No tracked file names an AI coding tool by product name | `docs/brief/overview.md:259`, `docs/brief/overview.md:1` | FAIL | Line 259 names a specific AI assistant product ("a separate <product> session"). Line 1 says the only change to the brief was replacing the tool name, so the replacement was incomplete. The hygiene test misses it because it only searches for the two-word product phrase. See defect 15. |
| 35 | "`tests/test_repo_hygiene.py` checks this" (CLAUDE.md rule 14, commit identity) | `tests/test_repo_hygiene.py:80-84` | FAIL | The test checks commit text for three banned words but never checks author/committer name or email. A commit by any other identity passes. See defect 14. |
| 36 | HANDOFF.md / HANDOFF_LOG.md reflect the committed state | `docs/HANDOFF.md:2-4`, `docs/HANDOFF_LOG.md` | FAIL | HANDOFF says "Updated: (in progress) ... Last commit: (pending)", "P0 scaffold being written"; HANDOFF_LOG has no entries even though the work is committed and pushed. D-008 (`docs/decisions.md:52`) refers to "HANDOFF open questions" about the GitHub token, but HANDOFF lists "none yet". |
| 37 | D-003: "On Kaggle there is no editable checkout" | `docs/decisions.md:25` vs `run.py:73-85` | FAIL | `run.py` clones the full repo (with `.git`) and runs `pip install -e`, so there is an editable checkout; the env override is not needed and weakens the dirty check (defect 3). |
| 38 | P0_explained answers are correct | `docs/learning/P0_explained.md:39-40` | FAIL | Answer 1 says new untracked files "do not change the code that ran"; a new untracked script is exactly code that ran (row 18). Answer 2 says changing the tagged manifest "needs a new tag, which the audit would see"; `git tag -f` re-points the same tag name (row 16) and no tool records old tag targets. |
| 39 | Glossary: "Git tag: a permanent name" | `docs/glossary.md:13` | FAIL (minor) | Contradicts D-005, which correctly says tags can be deleted and re-created. |
| 40 | verify_bib: "must resolve ... with a matching title" (P0_explained table) | `scripts/verify_bib.py:128-130` | UNCLEAR | "Matching" is a substring test: a bib title of "Dark Matter" or even "A" matches the real title of arXiv 1909.07346. See defect 12. |
| 41 | check_language enforces rules 6 and 12 | `scripts/check_language.py` | PASS (with note) | Works as described on single lines. A gated phrase split across two lines ("state of the" / "art") is not caught; "solve" (benign) is flagged. See defect 13. |
| 42 | Seal usability on the Mac | `seal.py:51-56` | UNCLEAR | A `.DS_Store` created by Finder inside a sealed folder breaks the seal (fails closed, so safe, but will cause false alarms on the local machine). |

## Defects found

1. **Seal is not anchored in git; re-sealing defeats it.** `src/lenser/seal.py:59-68`, `.gitignore:20-21`.
   Scenario: edit `data/sealed/R1/labels.csv`, delete `data/sealed/R1/SEAL.json`, call `write_seal(dir, "R1")` -> `open_sealed_set` succeeds. Because `data/sealed/*` ignores `SEAL.json`, no committed record of the original hashes exists, so condition (d) "the exam paper has not been altered since sealing" is only as strong as an untracked local file.
   Fix: commit each `SEAL.json` (e.g. `.gitignore`: `data/sealed/*/*` plus `!data/sealed/*/SEAL.json`, without ignoring the folders themselves), or store a hash of every `SEAL.json` in a committed file, and have `open_sealed_set` compare the on-disk seal against the version stored at the `prereg-v1` tag.

2. **Untracked code produces "clean" results.** `src/lenser/provenance.py:67-76`, `src/lenser/results_io.py:70`.
   Scenario: write `scripts/new_eval.py`, never commit it, run it -> results stamped `git_dirty: false` and accepted by `write_results` and `make_macros`. This breaks rule 1 ("a committed script printed it").
   Fix: record the entry-point script path and its SHA-256 in provenance and require that the script is tracked and unmodified at `git_commit` (e.g. `git ls-files --error-unmatch` plus `git diff --quiet HEAD -- <script>`); or treat untracked `.py` files under `src/`, `scripts/`, `kaggle/` as dirty while still ignoring `results/`.

3. **`LENSER_GIT_COMMIT` disables the dirty check anywhere.** `src/lenser/provenance.py:61-63, 73-74`.
   Scenario: `export LENSER_GIT_COMMIT=000...0` on the Mac with edited tracked files -> `git_commit` is the fake value, `git_dirty: false`, `write_results` accepts.
   Fix: drop the override (the Kaggle job has a real checkout; pass `repo_root=repo_dir`), or honour it only when no `.git` exists and validate it is 40 hex characters that exist in the repo.

4. **`make_macros` accepts hand-written or uncommitted results files.** `scripts/make_macros.py:56-76`, `src/lenser/results_io.py:32-45`; overclaim in `results/README.md:5`.
   Scenario: create `results/x.json` by hand with `"schema": "lenser.results/v1"`, the nine provenance keys (values `null`, `git_dirty: false`) and a macro -> `\newcommand{\AccFake}{0.999}` is generated. Untracked results files are also used, although rule 1 says "committed results file".
   Fix: in `make_macros`, require each results file to be tracked and unmodified in git, require `git_commit` to be a real commit that is an ancestor of HEAD, and type-check provenance values (40-hex commit, int seed, `config_sha256` equal to the hash of `config`). Reword `results/README.md:5` until then.

5. **GitHub token persisted in Kaggle output.** `kaggle/jobs/_template/run.py:73-77`.
   Scenario: `git clone https://x-access-token:<token>@...` into `/kaggle/working/Lenser` stores the token in `/kaggle/working/Lenser/.git/config` (remote URL). `/kaggle/working` is saved as kernel output, so the token sits in every kernel version's output and is downloaded to the Mac by `kaggle kernels output ... -p results/kaggle/<job>/<run_id>` (README step), where `git add results/kaggle/...` would also pick up an embedded repository.
   Fix: clone outside `/kaggle/working` (e.g. `/tmp/Lenser`), or pass the token via `git -c http.extraHeader=...` and never in the URL, or `git remote set-url origin https://github.com/...` immediately after cloning.

6. **Stale checkpoints are reused after a config or commit change.** `kaggle/jobs/_template/run.py:89-99, 121-137`, `src/lenser/checkpoint.py:31-35`.
   Scenario: run once, change `CONFIG["n_per_chunk"]` to 10, run again into the same output (or attach the old output on Kaggle) -> all chunks are "done", results show `n_total: 3000` while provenance records `n_per_chunk: 10`. The results file then misdescribes its own inputs.
   Fix: save `config_sha256`, seed and commit inside each chunk (or in a checkpoint-folder manifest); refuse or recompute chunks whose stamp does not match; filter `restore_checkpoints` the same way.

7. **Job code is not covered by the pinned commit.** `kaggle/jobs/_template/run.py:67-86`, `kaggle/jobs/README.md:12-13`.
   Scenario: pin commit A, then edit `do_chunk()` in commit B and push B's `run.py` to Kaggle. The job installs the package from A but executes B's `do_chunk()`; provenance records commit A and `git_dirty: false`.
   Fix: after checkout, compare the running `run.py` with `git show <PINNED_COMMIT>:kaggle/jobs/<job>/run.py` (ignoring only the `PINNED_COMMIT` line), or have the pushed file be a thin launcher that executes the job module from the checkout.

8. **Documented pull-back path likely differs from where outputs land.** `kaggle/jobs/README.md:29, 37`, `results/README.md:8`.
   Scenario: outputs are written at `/kaggle/working/outputs/<job>/results.json`; `kaggle kernels output -p results/kaggle/<job>/<run_id>` would place them at `results/kaggle/<job>/<run_id>/outputs/<job>/results.json` (plus the `Lenser/` clone), not at `results/kaggle/<job>/<run_id>/results.json` as the README tells you to commit. (Not verified on Kaggle.)
   Fix: write outputs directly to `/kaggle/working/<job>/` or document the real path; keep the clone out of `/kaggle/working` (defect 5).

9. **Seal hashing quirks.** `src/lenser/seal.py:51-56`.
   Scenario A: a file named `SEAL.json` in any subfolder of a sealed set is skipped by the hash, so it can be added or changed freely. Scenario B: Finder writes `.DS_Store` into a sealed folder -> seal reports `extra=['.DS_Store']` (fails closed, but a false alarm on the local Mac). Scenario C: a `SEAL.json` without a `files` key raises `KeyError`, not `SealError`.
   Fix: exclude only the top-level `SEAL.json`; decide and document a policy for `.DS_Store` (ignore it explicitly or tell users not to browse sealed folders); validate the seal file structure and raise `SealError`.

10. **Prereg and freeze on the same commit are accepted.** `src/lenser/seal.py:46-48, 98`.
    Scenario: commit the pre-registration and the frozen manifest together, tag both -> `open_sealed_set` opens. The rule says "in that order".
    Fix: require `prereg-v1` to be a strict ancestor (`rev-parse` of the two tags must differ), or document that same-commit is allowed.

11. **Frozen manifest paths and model use are not constrained.** `src/lenser/seal.py:109-114`.
    Scenario A: manifest entry `../outside.pt` is accepted and a file outside the repo is hashed. Scenario B: an extra unlisted model in `models/` passes the gate; nothing ties the model that evaluation code actually loads to the manifest.
    Fix: reject absolute paths and `..`; provide a `load_frozen_model(path)` helper that checks the path is in the returned manifest and re-hashes before loading, and have evaluation code use only that.

12. **Bibliography title match is too loose.** `scripts/verify_bib.py:128-130`.
    Scenario: a bib entry with the real arXiv ID 1909.07346 and title "Dark Matter" (or "A") passes `--online`, because a substring of the remote title counts as a match. Authors and year are never compared.
    Fix: require normalized equality (or a high similarity ratio) and also compare first-author surname and year.

13. **Language check is line-based.** `scripts/check_language.py:57-68`.
    Scenario: "state of the" at the end of one line and "art" at the start of the next is not flagged; the `\bsolves?\b` pattern also flags harmless "solve".
    Fix: scan paragraphs with whitespace collapsed (keeping line numbers for messages); narrow the "solve" pattern if false positives become a nuisance.

14. **Hygiene test does not check commit identity, and is brittle.** `tests/test_repo_hygiene.py:35, 66-84`.
    Scenario A: a commit authored by any other name/email passes (no identity assertion), although CLAUDE.md rule 14 says the test checks this. Scenario B: a future commit message that mentions the file `CLAUDE.md` fails the test, because the bare word is banned. Scenario C: product mentions other than the exact two-word phrase (row 34) are not caught. Also `git ls-files` output is split on whitespace, so a file name with a space is skipped.
    Fix: assert `%an <%ae>` and `%cn <%ce>` equal the required identity for every commit except the documented initial GitHub commit (and GitHub's merge commits on PR CI runs); ban the product-name patterns rather than the bare word; use `git ls-files -z`.

15. **Brief copy still names an AI product.** `docs/brief/overview.md:259`, contradicting the note on `docs/brief/overview.md:1`.
    Fix: replace the product name with "the AI assistant" as the line-1 note promises, and extend the hygiene test so it would have caught it.

16. **Stale or contradictory docs.** `docs/HANDOFF.md:2-4`, `docs/HANDOFF_LOG.md`, `docs/decisions.md:25, 36, 52`, `docs/learning/P0_explained.md:39-40`, `docs/glossary.md:13`.
    See rows 36-39. Fix: write the real handoff and a first log entry; correct D-003; add the token question to HANDOFF or drop the cross-reference in D-008; correct P0_explained answers 1 and 2; change "permanent" to "fixed unless someone deletes or moves it".

17. **Minor test and macro issues.** `tests/test_scripts.py:163` changes the working directory for the rest of the test session (`os.chdir` without restoring; use `monkeypatch.chdir`). `scripts/make_macros.py:36-40` lets `{"value": null, "fmt": ".3f"}` raise `TypeError` instead of `MacroError`; `scripts/make_macros.py:50-53` does not escape `{`, `}`, `^`, `~`, so a string macro like `a{b}^c~` will break LaTeX.

## Verdict

**P0 gate PASS**: `make clean-clone-test` passes on a fresh clone of `7e564bc` (90 passed, 1 skipped by design), and `make paper` and the Kaggle template run locally. However, the phase is not ready for approval under the verification protocol: rows 10, 18, 19, 21, 24, 25, 34, 35, 36, 37, 38 and 39 are FAIL (several guards are weaker than the docs say, the brief copy still names an AI product, and the handoff files are stale), and rows 8, 15, 16, 23, 40 and 42 are UNCLEAR. These should be fixed or explicitly accepted, and this audit re-run, before moving to P1.
