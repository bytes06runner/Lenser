# P0 audit (Setup), round 2

- Date: 2026-11-15
- Reviewer: independent reviewer sub-agent, round 2
- Repo commit audited: `bf23c0b3330847dae4a68757a749246d82bd52a9` (branch `main`, working tree clean, equal to `origin/main`)
- Inputs: the repo, the P0 phase goal and the round-2 checklist only. Round 1 is in `docs/audits/P0_audit_round1.md` (audited `7e564bc`).
- No repo file other than this one was changed. All adversarial experiments ran in throwaway repos under `/tmp/p0a2/` (a fresh clone of the audited commit plus `git init` repos using the project's `.gitignore`).

## How the checks were run (counts as printed)

- `make clean-clone-test`: fresh clone into `.clean_clone/`, uv venv, install, pytest. Printed **121 passed, 1 skipped** (the skipped test is the network test, skipped by design).
- `make test` in the working repo: **121 passed, 1 skipped**.
- `make test-network` (network was available): **122 passed** (live arXiv lookup of the fixture ID passed).
- `make paper`: `make_macros: wrote 0 macros`, `check_language: 3 files, 0 problems`, `verify_bib (offline): 0 entries, 0 failing`, `latexmk not installed ... PDF build skipped`. Exit 0.
- `.venv/bin/python kaggle/jobs/_template/job.py --out <tmp> --allow-dirty`: printed `done chunk000`, `done chunk001`, `done chunk002`, `wrote <tmp>/results.json`; exit 0. The file has `git_commit = bf23c0b...`, `git_dirty: false`, `entry_point = {path: kaggle/jobs/_template/job.py, tracked: true, clean: true}`, `n_total: 3000`, `mean_total: -0.02516258267827927`.
- After all runs, `git status` in the working repo shows only ignored paths (`.clean_clone/`, `.pytest_cache/`, `.venv/`, `paper/generated_macros.tex`).

## Checklist table

### A. Round-1 FAIL and UNCLEAR rows, re-checked

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| R1-8 | Unsourced Kaggle facts (12 h limit, Python 3.11 matches Kaggle) | `kaggle/jobs/_template/job.py:32-34`, `docs/decisions.md` D-001, `kaggle/jobs/README.md:54-56` | PASS (documented) | Still unverified, but now labelled as unverified ("re-check ... before the first real job"; D-001 "not yet checked"). Nothing depends on them yet. |
| R1-10 | Seal survives tamper + delete `SEAL.json` + re-seal | `src/lenser/seal.py:114-126`, `.gitignore:20-24` | PASS (fixed) | Refused: `SEAL.json differs from the copy committed at 'prereg-v1'`. Also refused when the re-sealed `SEAL.json` is committed after the tag. |
| R1-15 | Prereg and freeze on the same commit | `seal.py:146-147` | PASS (fixed) | Refused: `are the same commit; the freeze must come after`. |
| R1-16 | Tags force-moved after retraining | `docs/decisions.md` D-005 (line 36), CLAUDE.md rule 3 | PASS (accepted limitation) | Still possible; now documented honestly as a limitation, `git tag -f` forbidden by rule 3, a local-vs-GitHub tag check is planned for P4. No tooling yet (see defect 10 for a doc that speaks of it in the present tense). |
| R1-18 | A new, never-committed script cannot produce clean results | `src/lenser/provenance.py:77-100, 144-147` | PASS (fixed) | Untracked `scripts/new_eval.py` and untracked `notes/new_eval.py` (outside the code folders) are both marked dirty and refused by `write_results`. Residual gaps need deliberate misuse or hidden ignore rules (defects 4, 5). |
| R1-19 | `LENSER_GIT_COMMIT` override | `provenance.py` (no env lookup), `tests/test_provenance.py:50` | PASS (fixed) | Variable is ignored; with an edited tracked file the result is dirty and refused. The variable name appears only in the test and in the round-1 audit. |
| R1-21 | Hand-written / uncommitted results cannot reach `make_macros` | `scripts/make_macros.py:79-113`, `provenance.py:163-188`, `results/README.md:7-11` | PASS (fixed, residual documented) | Schema copy with placeholder values: refused (`provenance values are invalid`). Untracked results file: refused (`not committed`). Committed then edited: refused (`uncommitted edits`). A committed file with every field plausibly faked still passes; `results/README.md:9-11` now says so. See defect 6 for a cheap hardening. |
| R1-23 | Kaggle restore/output paths | `job.py:59-73`, `launch.py:26-28, 50-52`, `kaggle/jobs/README.md:45-56` | UNCLEAR (documented) | Code is internally consistent (`/kaggle/working/checkpoints`, restore from `/kaggle/input/*/checkpoints/*.json`). Cannot be verified without a Kaggle run; README lists it as unverified until the first smoke job. |
| R1-24 | Resume is safe after a config change | `src/lenser/checkpoint.py:50-58`, `job.py:91-107` | PASS (fixed) | Changing `n_per_chunk` and re-running into the same folder raises `StaleCheckpointError`. A different stale-chunk case is still open: see row N-1 and defect 1. |
| R1-25 | Kaggle job runs exactly the pinned commit | `launch.py:42-53`, `kaggle/jobs/README.md:8-16` | PASS (fixed) | `launch.py` holds no science code, verifies HEAD equals `PINNED_COMMIT`, and runs `job.py` from the checkout, so job code equals pinned code. Not run on Kaggle (no `kaggle_secrets` locally). |
| R1-34 | No AI product name in tracked files | `docs/brief/overview.md:1, 259`, `tests/test_repo_hygiene.py:43-44, 80-92` | PASS (fixed) | Line 259 now says "AI-assistant session". My own grep over all tracked files for vendor and product names (several vendors) found none except the allowed file name. |
| R1-35 | Hygiene test checks commit identity | `tests/test_repo_hygiene.py:103-112` | PASS (fixed) | Checks author and committer of every commit except the listed initial commit and merge commits. Note: every merge commit is skipped, whoever made it (defect 9). |
| R1-36 | HANDOFF.md / HANDOFF_LOG.md reflect the committed state | `docs/HANDOFF.md`, `docs/HANDOFF_LOG.md` | UNCLEAR (pending handoff) | Still the interim text ("Updated: (in progress)", "Last commit: (pending)", no log entries). Expected: written after this audit per the session protocol. |
| R1-37 | D-003 "no editable checkout on Kaggle" | `docs/decisions.md:25` | PASS (fixed) | Now says Kaggle jobs run from a real checkout and there is no override; matches the code. |
| R1-38 | P0_explained answers correct | `docs/learning/P0_explained.md:39-43` | PASS (fixed, one wording note) | Answer 1 now matches the code. Answer 2 now admits `git tag -f`, but says "the audit compares local tags with GitHub's" as if that check existed (defect 10). |
| R1-39 | Glossary "Git tag: a permanent name" | `docs/glossary.md:13` | PASS (fixed) | Now "stays fixed unless someone deletes or moves it". |
| R1-40 | Bibliography title match too loose | `scripts/verify_bib.py:133-191` | PASS (fixed) | Normalized equality or similarity >= 0.95, plus first-author surname check; the substring case ("Dark Matter") now fails (test and my run). Small gaps in defect 8. |
| R1-42 | `.DS_Store` breaks seals on the Mac | `seal.py:39, 63-72` | PASS (fixed) | `.DS_Store` ignored; a nested `sub/SEAL.json` is now hashed; a malformed `SEAL.json` raises `SealError`. |

### B. Round-1 defects 1-17

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| D1 | Seal anchored in git | `seal.py:114-126`, `.gitignore:21-24` | PASS | `git add -A` in a test repo stages only `data/sealed/R1/SEAL.json` and `models/FROZEN_MANIFEST.json`; data files, nested files and `models/w.pt` stay out. |
| D2 | Untracked code is dirty | `provenance.py:77-100` | PASS (residual) | See defects 4 and 5. |
| D3 | Env override removed | `provenance.py` | PASS | |
| D4 | `make_macros` refuses uncommitted / hand-written results | `make_macros.py:79-113`, `results/README.md:9-11` | PASS (residual documented) | See defect 6. |
| D5 | Token not persisted in Kaggle output | `launch.py:36-41` | FAIL | Clone is outside `/kaggle/working` and the token is not in a URL or `.git/config` (fixed), but a failed clone prints the token (base64) in the traceback, i.e. in the kernel log. Row N-2, defect 2. |
| D6 | Stale checkpoints refused | `checkpoint.py`, `job.py` | PASS for config/seed/commit changes; FAIL for dirty-code chunks | Row N-1, defect 1. |
| D7 | Job code covered by the pinned commit | `launch.py:49-53` | PASS | |
| D8 | Pull-back path | `kaggle/jobs/README.md:45-47` | UNCLEAR (documented) | Outputs now go directly to `/kaggle/working/`, so the documented local path is plausible; marked unverified in the README. The run log that `kaggle kernels output` also downloads is not mentioned (relevant to defect 2). |
| D9 | Seal hashing quirks A/B/C | `seal.py:63-82`, `tests/test_seal.py:78-93` | PASS | All three fixed and tested. |
| D10 | Same-commit tags | `seal.py:146-147` | PASS | |
| D11 | Manifest paths and model loading | `seal.py:129-132, 185-194` | PASS | `../x`, `models/../x`, `models/../../x`, `/etc/passwd`, `weights/...` all refused; `frozen_model_path` re-hashes and refuses unlisted files. Nothing forces evaluation code to use it (documented rule, CLAUDE.md rule 3). |
| D12 | Bib title match | `verify_bib.py` | PASS (residual) | Defect 8. |
| D13 | Language check line-based | `check_language.py:23-78` | PASS (residual) | Line breaks now handled; "solve" no longer flagged. LaTeX `~` still bypasses (defect 7). |
| D14 | Hygiene test identity, brittleness, product names, file names with spaces | `tests/test_repo_hygiene.py` | PASS (residual) | Identity checked; `CLAUDE.md` allowed by `(?!\.md)`; bare product word caught; `ls-files -z` used. Defect 9. |
| D15 | Brief copy product name | `docs/brief/overview.md:259` | PASS | |
| D16 | Stale or contradictory docs | `docs/decisions.md`, `docs/learning/P0_explained.md`, `docs/glossary.md`, HANDOFF files | UNCLEAR (pending handoff) | D-003, P0_explained answers and glossary fixed. HANDOFF still interim; D-008 (`decisions.md:52`) still points at "HANDOFF open question 2", which does not exist yet; D-005 (`decisions.md:36`) points at HANDOFF for the P4 tag check. Should be satisfied by the handoff. |
| D17 | Minor test and macro issues | `tests/test_scripts.py:216`, `make_macros.py:33-72` | PASS | `monkeypatch.chdir` used; `{"value": null}` raises `MacroError`; `{ } ^ ~` escaped (tested). |

### C. Round-2 checks

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | Gate: `make clean-clone-test` passes | `Makefile:47-52` | PASS | 121 passed, 1 skipped. |
| 2 | `make test`, `make test-network`, `make paper`, Kaggle job locally | `Makefile`, `job.py` | PASS | Counts above. |
| 3 | CI runs the same tests | `.github/workflows/tests.yml` | PASS (not observed) | Full-history checkout, Python 3.11, `make test PY=python`, `make paper PY=python`. I did not look at GitHub's run results. No dependency lock file; versions float (defect 11). |
| 4 | Every number in docs has a source | README, CLAUDE.md, docs/*.md, docs/learning, kaggle/jobs/README.md, data/README.md, results/README.md | PASS | No scientific numbers. "80%" (README) is an illustration; "95%" and "~5 min" are rules; "12 h" is labelled unverified. The one derived number, "12 FAIL rows" in D-011 (`decisions.md:66`), matches the round-1 table (rows 10, 18, 19, 21, 24, 25, 34, 35, 36, 37, 38, 39). |
| 5 | Citations: nothing new cited | `paper/refs.bib`, `git diff 7e564bc HEAD` | PASS | `refs.bib` holds only comments (0 entries). The only paper IDs in the diff are the existing test fixture (arXiv 1909.07346 / DOI 10.3847/1538-4357/ab7925) and the round-1 audit text. No new links in docs. |
| 6 | Pre-registration ordering: no tags, no results yet | `git tag`, `git ls-remote --tags origin`, `results/`, `data/`, `models/` | PASS | No local or remote tags. Only README/.gitkeep files under `results/`, `data/`; no `models/` folder. |
| 7 | Commit identity | `git log` | PASS | `bf23c0b` and `7e564bc`: author and committer `bytes06runner <cybrobasics@gmail.com>`. `ff8644c` (initial, made on github.com): author "Srijeet Prasad Banerjee <cybrobasics@gmail.com>", committer "GitHub <noreply@github.com>" (the documented exception). |
| 8 | No attribution lines in commit messages | `git log --all --format=%B` | PASS | None. |
| 9 | No AI vendor/product names in tracked files | all tracked files | PASS | Only the allowed file name. |
| 10 | No secrets committed | grep over tracked files | PASS | No tokens, keys or credential files. `kaggle.json`, `.env`, `*.token` ignored. |
| 11 | `.gitignore` commits `SEAL.json`, ignores data, keeps the manifest committable | `git check-ignore -v`, `git add -A` in a test repo | PASS | `data/sealed/R1/SEAL.json` not ignored (rule 24); `images.npy`, `labels.csv`, `sub/SEAL.json`, `sub/x.csv`, `data/sealed/SEAL.json` ignored; `models/FROZEN_MANIFEST.json` not ignored; `models/resnet.pt` ignored; `results/kaggle/<job>/<run>/results.json` not ignored; `.../checkpoints/*.json` ignored. Note: a Kaggle run log saved under `results/kaggle/...` is not ignored (defect 2). |
| 12 | Claims vs code across the listed docs | README.md, CLAUDE.md, docs/*.md, P0_explained, kaggle/jobs/README.md, data/README.md, results/README.md | FAIL (two statements) | "the token is never written into ... the kernel output" (`kaggle/jobs/README.md:34-35`; D-008 `decisions.md:51`; D-011 `decisions.md:67`) is false when the clone fails (N-2). "stale ones are never mixed in" (D-008 `decisions.md:51`; glossary line 27; `checkpoint.py:9-11`) is false for chunks made by uncommitted code (N-1). Smaller wording issues in defect 10. Everything else matches the code. |
| N-1 | Chunks made by uncommitted code cannot end up in a clean results file | `checkpoint.py:30-31`, `job.py:91-96, 110-119` | FAIL | Reproduced: edit `do_chunk()` (uncommitted), run with `--allow-dirty`, delete `results.json`, revert the edit, re-run without `--allow-dirty` into the same folder. All three chunks are reused; `results.json` says `git_dirty: false` and `mean_total: 42.0`, a value only the reverted code could produce. Defect 1. |
| N-2 | The GitHub token never reaches a saved file | `launch.py:36-41` | FAIL | Reproduced locally with the same `git -c <extraheader> clone` call against a bad URL: the `CalledProcessError` text contains the base64 header, which decodes to the token. On Kaggle that traceback goes to the run log. Defect 2. |
| N-3 | Seal uses the tags it checks for | `seal.py:50-55, 122, 146-153` | FAIL (low) | Reproduced: with the real `prereg-v1` tag untouched, a ref `refs/prereg-v1` pointing at a later commit with a tampered, re-sealed set makes `open_sealed_set` succeed, because existence is checked on `refs/tags/prereg-v1` but resolution and `git show` use the bare name, which git resolves to `refs/prereg-v1` first. Deliberate misuse, comparable to `git tag -f`, but the fix is one line. Defect 3. |
| N-4 | All untracked code in code folders counts as dirty (CLAUDE.md rule 7) | `provenance.py:84` | UNCLEAR (low) | Untracked `scripts/helper_local.py` hidden by `.git/info/exclude`, or `scripts/build/helper.py` hidden by the project's own `build/` pattern, gives `git_dirty: false`. Defect 4. |
| N-5 | Language check catches LaTeX spellings | `check_language.py:24-39` | UNCLEAR (low) | `state~of~the~art` and `out\-performs` give 0 problems. Defect 7. |

## Defects found

1. **Medium. Checkpoint stamp ignores whether the code was dirty, so chunks from uncommitted code reach a clean results file.** `src/lenser/checkpoint.py:30-31`, `kaggle/jobs/_template/job.py:91-96`.
   Scenario: locally, edit `do_chunk()` without committing, run `job.py --out X --allow-dirty` (chunks are saved with the HEAD commit in the stamp), revert the edit, run `job.py --out X` again. The stamp is identical, every chunk is reused, and `write_results` writes `git_dirty: false`, so `make_macros` would accept it once committed. (Reproduced: `mean_total: 42.0`.) The same reuse happens if the input data change but code and config do not (for example an unpinned Kaggle dataset version), because the dataset version is not in the stamp. This contradicts `decisions.md:51`, `docs/glossary.md:27` and `checkpoint.py:9-11`. On Kaggle the checkout is always clean, so the first case is local-only.
   Suggested fix: add `git_dirty` (and the entry-point SHA-256 and `dataset_version`) to the stamp; refuse to resume when the existing chunks were made dirty; or make `job.py` refuse `--allow-dirty` when the output folder already holds checkpoints. Add a test for the revert scenario.

2. **Medium. The GitHub token can land in the Kaggle run log.** `kaggle/jobs/_template/launch.py:36-41`.
   Scenario: the clone fails (expired token, wrong repo name, network error). `subprocess.run(..., check=True)` raises `CalledProcessError`, and the uncaught traceback prints the full command, including `AUTHORIZATION: basic <base64 of x-access-token:TOKEN>` (reproduced locally; base64 is trivially decoded). The run log is stored with the kernel version, and as far as I know `kaggle kernels output -p results/kaggle/<job>/<run_id>` also writes it there as `<slug>.log` (not checked here). That path is not gitignored, so `git add results/kaggle/...` could commit the token. This contradicts `kaggle/jobs/README.md:34-35` and D-008/D-011.
   Suggested fix: pass the header through the environment (`GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=http.https://github.com/.extraheader`, `GIT_CONFIG_VALUE_0=...`) so it never appears in argv, and/or wrap the clone in `try/except CalledProcessError` and exit with a message that leaves out the command. Ignore `results/kaggle/**/*.log`. Extend `test_kaggle_launcher_keeps_token_out_of_files` to check this.

3. **Low. Seal checks resolve bare tag names.** `src/lenser/seal.py:55, 60, 122, 146-153`.
   Scenario: in row N-3. `tag_exists` checks `refs/tags/<tag>`, but `_commit_of`, `is_ancestor` and `git show <tag>:<path>` use the bare name, which git resolves to `refs/<tag>` before `refs/tags/<tag>`. A ref named `refs/prereg-v1` (or `refs/models-frozen-v1`) silently replaces the real tag in every check except the existence check.
   Suggested fix: use `refs/tags/{tag}` everywhere (`rev-parse refs/tags/{tag}^{commit}`, `git show refs/tags/{tag}:{rel}`, `merge-base --is-ancestor refs/tags/...`). Add a test.

4. **Low. Ignored untracked code does not make the tree dirty.** `src/lenser/provenance.py:84` (`--exclude-standard`).
   Scenario: a committed script imports `scripts/helper_local.py`, which is untracked and hidden by `.git/info/exclude`, a global excludes file, or a project pattern such as `build/`. The result is stamped `git_dirty: false`. CLAUDE.md rule 7 says untracked files in the code folders make results dirty.
   Suggested fix: also list ignored files in the code folders (`git ls-files --others --ignored --exclude-standard -- <dirs>`) and treat ones with code suffixes (`.py`, `.yaml`, `.yml`, `.ipynb`, `.json`) as dirty, skipping `__pycache__`; or reword rule 7.

5. **Low. The entry point is whatever the caller says.** `src/lenser/provenance.py:126-147`.
   Scenario: an untracked script outside the repo calls `collect(entry_point="<repo>/scripts/run.py", repo_root=<repo>)`; the result is `git_dirty: false`, is written, committed and turned into a macro (reproduced). Needs deliberate misuse.
   Suggested fix: in `collect`, compare `entry_point` with `sys.modules["__main__"].__file__` when that exists and mark the result dirty if they differ (tests can pass a flag).

6. **Low (documented). `make_macros` does not cross-check the entry point against git.** `scripts/make_macros.py:79-88`.
   Scenario: a committed hand-written results file with `entry_point.path = "scripts/does_not_exist.py"`, any `sha256`, a real ancestor commit and a correct config hash is accepted (reproduced). `results/README.md:9-11` documents that a fully faked file passes.
   Suggested fix: require `entry_point.path` to exist at `git_commit` (`git cat-file -e <commit>:<path>`) and its blob SHA-256 to equal `entry_point.sha256`. This turns "fake every field" into "fake a matching script at a real commit", which the audit can see.

7. **Low. Language check misses LaTeX spellings.** `scripts/check_language.py:24-39`.
   Scenario: `state~of~the~art` or `out\-performs` in `paper/*.tex` gives 0 problems.
   Suggested fix: before scanning, replace `~` with a space and delete `\-`; consider stripping simple formatting commands such as `\emph{...}`.

8. **Low. Bibliography check gaps.** `scripts/verify_bib.py:141-152, 175, 189`.
   Scenario A: an entry without an `author` field skips the author check entirely (reproduced: no problems). Scenario B: multi-word surnames fail falsely (`Diaz Rivero, Ana` against arXiv "Ana Diaz Rivero" -> mismatch; fails closed). Year is never compared.
   Suggested fix: require `author` in `offline_problems`; compare the bib surname with the end of the remote full name (or use Crossref's `family`); optionally compare year within one.

9. **Low. Hygiene test is narrower than rule 14.** `tests/test_repo_hygiene.py:43-44, 108`.
   Scenario A: any merge commit is skipped whatever its author, so a merge made locally by another identity passes; rule 14 only exempts GitHub-made merges. Scenario B: the banned pattern covers two vendor words only; rule 14 bans any AI vendor or product name.
   Suggested fix: skip a merge commit only when its committer is `GitHub <noreply@github.com>`; add the other common vendor and product names to the pattern.

10. **Low. Small doc inaccuracies.**
    `docs/learning/P0_explained.md:40` says "the audit compares local tags with GitHub's" in the present tense; D-005 (`decisions.md:36`) says that check is only planned for P4. `docs/decisions.md:66` cites the first audit as `docs/audits/P0_audit.md`, but it is now `docs/audits/P0_audit_round1.md` (this file is round 2). D-011 says all 12 FAIL rows were fixed and "stale docs were corrected", but HANDOFF (round-1 row 36) is still interim, and D-008 (`decisions.md:52`) points at a HANDOFF open question that does not exist yet. Fix the first two now; the rest should be resolved by the handoff.

11. **Low (carried over). No lock file.** `pyproject.toml:17-25`. Dependency versions float (numpy resolved to 2.4.6, pytest 9.2.0 today), so a clean clone next month may test different versions. Suggested fix: commit `uv pip compile` output or a `requirements-lock.txt` and install from it in `make setup` and CI.

Accepted, documented limitations (not defects): exact-duplicate-only leakage check (D-004); tags can be deleted and re-created, and data can be tampered with before `prereg-v1` (D-005); a fully faked, committed results file passes `make_macros` (`results/README.md`); Kaggle paths and time limit unverified until a smoke job (`kaggle/jobs/README.md:54-56`); evaluation code must choose to call `open_sealed_set` and `frozen_model_path` (CLAUDE.md rule 3).

## Verdict

**P0 gate PASS**: `make clean-clone-test` passes on a fresh clone of `bf23c0b` (121 passed, 1 skipped by design); `make test`, `make test-network` (122 passed), `make paper` and the Kaggle template also run cleanly. All 12 round-1 FAIL rows are fixed except row 36 (HANDOFF files), which is pending the handoff. Every round-1 UNCLEAR row is fixed or honestly documented, except Kaggle paths (row 23), which stay UNCLEAR until a smoke job.

**FAIL rows remain.** Two are new and medium: N-1 (chunks from uncommitted code can be reused in a clean results file, defect 1) and N-2 (a failed clone writes the token into the Kaggle run log, defect 2). Both also make row 12 FAIL, because the docs say these things cannot happen. N-3 (bare tag names in the seal, defect 3) is FAIL with low severity. UNCLEAR rows: R1-23 / D8 (Kaggle paths, documented), R1-36 / D16 (HANDOFF.md and HANDOFF_LOG.md, pending handoff), N-4 and N-5 (low). Fix defects 1-3, or accept them explicitly in `docs/decisions.md` and correct the docs, then write the handoff before asking for approval to move to P1.
