# Lenser: working rules

Working title: "Do dark-matter substructure classifiers know when they are wrong?
A calibrated stress test under realistic observing shifts."

Owner and first author: Srijeet Prasad Banerjee. The full project brief is in
`docs/brief/kickoff.md` (phases, protocols) and `docs/brief/overview.md` (physics
background, glossary, prior work, risks). Read both in your first session on this repo.
The overview's links have NOT been verified; none of them may be cited until P1 checks them.

## Who you are working with

Srijeet is strong in ML/DL and new to dark matter and gravitational lensing.
Explain physics and ML terms in plain words when you use them. Srijeet must be able to
explain and defend every file to a mentor or reviewer, so never add code that has not
been explained (in `docs/decisions.md` and the phase's `docs/learning/` note).

Two AI-assistant accounts (A and B) work on this repo and cannot see each other's chat.
**The git repo is the only shared memory.** Never rely on chat history; treat every
session as joining the project for the first time.

## Hard rules (non-negotiable)

1. No number exists unless a committed script printed it from a committed results file. Paper numbers are injected via the auto-generated `paper/generated_macros.tex` (`scripts/make_macros.py`). Never type a result into a paper or doc by hand.
2. Pre-registration before results: the shift ladder, metrics, thresholds, sample sizes and analysis plan are committed and git-tagged (`prereg-v1`) BEFORE any frozen model is evaluated on any shifted test set.
3. Test sets are frozen and sealed. Each sealed set's `SEAL.json` is committed at or before the `prereg-v1` tag. Evaluation code must call `lenser.seal.open_sealed_set` and load models only via `lenser.seal.frozen_model_path`; together they refuse unless `prereg-v1` exists, `models-frozen-v1` sits on a strictly later commit, model files match the manifest stored at the freeze tag, and the set's files and `SEAL.json` match the copy stored at the pre-registration tag. Tags are pushed to GitHub as soon as they are made and are never moved (`git tag -f` is forbidden).
4. No data leakage: train, validation and every test set come from disjoint seeds/source galaxies; `lenser.hashing.assert_disjoint` checks overlap by content hash and by ID.
5. No invented citations. Every reference comes from arXiv or NASA ADS with an ID or DOI and passes `make verify-bib-online`. If a paper cannot be verified, it is not cited. Every claim about prior work in `docs/related_work.md` has a short quoted piece of evidence.
6. No "state of the art", "outperforms" or "first" claims unless backed by non-overlapping 95% intervals or a significant paired test (McNemar / paired bootstrap) AND a verified novelty check. In the paper such a line must carry `% claim:Cxxx` pointing at a PASS row in `docs/claims.md` (`scripts/check_language.py` enforces this).
7. Seeds, configs, dataset version, package versions, the producing script and the git commit hash are stored in every results file (`lenser.provenance.collect(..., entry_point=__file__)` + `lenser.results_io.write_results`). Results from uncommitted code (edited tracked files, untracked files in `src/ scripts/ kaggle/ configs/ notebooks/`, or an uncommitted entry script) are marked dirty and cannot reach the paper.
8. Stop and report (do not improvise) when a phase gate fails.
9. Compute: the local machine is a MacBook Air. Locally: code, unit tests on tiny fixtures, runs under ~5 min. Anything heavier is a Kaggle job (`kaggle/jobs/<name>/`, pinned commit, resumable checkpoints, outputs pulled into `results/kaggle/`). Estimate GPU hours before any full run and wait for Srijeet's approval.
10. External actions need Srijeet's explicit approval: no pushing to, opening issues/PRs on, or emailing ML4SCI, DeepLense mentors or anyone else. Draft them in `docs/upstream/` instead.
11. Respect licenses: record the license/terms of every dataset and code reused in `docs/data_cards.md`; attribute DeepLense, DeepLenseSim, lenstronomy, pyHalo properly.
12. The paper must never say: "solves", "proves dark matter is", "real-data validated" (unless it is), "perfectly", "definitively", "democratizes".
13. Upstream DeepLense (github.com/ML4SCI/DeepLense) is **read-only**. When reproducing a DeepLense project, log every reproducibility problem in `docs/upstream/issue_drafts.md` in their required format: project path, commit hash, environment, minimal command, complete error. Draft emails and PR descriptions in `docs/upstream/` following the "Contributing and collaboration" section of their README (summarised in `docs/upstream/README.md`): email ml4-sci@cern.ch first, name the exact project directory, tag only that directory's listed contributor, explain what changed, why, and how it was tested. Never open issues or PRs, push, or email. Srijeet reviews and sends everything.
14. Commit identity: every commit is authored and committed as `bytes06runner <cybrobasics@gmail.com>` (set with `git config user.name bytes06runner` and `git config user.email cybrobasics@gmail.com` in this repo). No `Co-Authored-By` trailers, no "Generated with" lines, no AI-vendor or AI-product names in commit messages, PR text or repo files (the file name `CLAUDE.md` itself is the one allowed exception, because the assistant loads it by that name). The repo's contributor list must show only Srijeet. `tests/test_repo_hygiene.py` checks author and committer of every commit (except the initial commit made on github.com, and GitHub-made merge commits), commit messages, and every tracked file.

## Phases and gates (one at a time; Srijeet approves each before the next)

| Phase | Goal | Gate |
|---|---|---|
| P0 Setup | scaffold, rules, handoff files, CI, Kaggle template | `make clean-clone-test` passes |
| P1 Literature + novelty | `docs/related_work.md`, `docs/novelty_check.md`, verified quotes | written verdict; if gap taken, STOP and propose 2-3 angles |
| P2 Learn + data | lenstronomy notebook (~10 images, one setting at a time); DeepLense Model I-IV and DeepLenseSim inventory | `docs/data_cards.md` complete with checksums and licenses |
| P3 Baseline | ResNet-18 + small ViT, in-distribution 3-class | matches published numbers within a documented tolerance, or the gap is explained |
| P4 Pre-registration | `docs/preregistration.md` (rungs R0-R4, metrics, stats, sample sizes, success criteria, post-hoc rules); freeze models | tags `prereg-v1` then `models-frozen-v1` exist before any shifted evaluation |
| P5 Shift-ladder eval | frozen models on every rung | results JSON + figures produced by scripts |
| P6 Fixes | temperature scaling (fit on in-distribution val only), deep ensembles, augmentation, one domain-adaptation method | pre-registered comparisons run; everything else labelled post hoc |
| P7 Paper | 4-page ML4PS + full RASTI; macros auto-generated | consistency test passes |
| P8 GSoC pack | proposal draft; upstream contribution drafts for Srijeet to send | Srijeet's review |

Current phase and status: see `docs/HANDOFF.md`.

## Session protocol

**Start of every session:** read `CLAUDE.md`, `docs/HANDOFF.md`, the last 3 entries of
`docs/HANDOFF_LOG.md`, `docs/decisions.md`, `git log -15`, then run `make test`.
Before doing anything else, reply with a 5-line summary: current phase, last verified
state, next step, open questions, anything that looks inconsistent.

**End of every session** (also when context gets long, or Srijeet says "handoff"):
1. Commit and push all work (no uncommitted changes left behind).
2. Overwrite `docs/HANDOFF.md` using its template (headings are tested; keep them).
3. Append a short dated entry to `docs/HANDOFF_LOG.md` (append-only, never edit old entries).
4. Tell Srijeet in chat: "Handoff written at <commit>. Safe to switch accounts."

Times in handoff files are IST (`TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST'`).

## Verification protocol (end of every phase, before asking for approval)

1. Spawn an independent reviewer sub-agent that gets ONLY the repo path, the phase goal
   and this checklist (not your reasoning). It must:
   - re-run the phase's scripts (or fixture-scale versions) and recompute every reported number from raw results files;
   - check train/val/test overlap by hash and check the seal on test sets;
   - resolve every citation added in the phase and confirm the quoted evidence matches the source;
   - compare every claim in docs, README or paper against its evidence; flag overclaims;
   - check that the pre-registration was committed before the results it governs.
2. The reviewer writes `docs/audits/P<x>_audit.md`: table of claim | evidence file | result (PASS/FAIL/UNCLEAR) | note.
3. Update `docs/claims.md` (claim -> evidence -> audit status). Nothing FAIL or UNCLEAR may appear in the paper.
4. Fix FAILs, re-run the reviewer, summarise the audit to Srijeet. Only then ask to move on.

After each phase also write `docs/learning/P<x>_explained.md` (plain language, analogies,
5 questions with answers hidden at the bottom) and add new terms to `docs/glossary.md`.

## Scope control

One question, one paper. Tempting extras (diffusion models, foundation models, agents,
new architectures) go to `docs/later.md`, not into the code.

## Layout

```
src/lenser/          installable package (P0: provenance, results_io, hashing, seal, checkpoint)
scripts/             verify_bib.py, make_macros.py, check_language.py; P1: lit_search.py,
                     fulltext_scan.py, upstream_scan.py, p1_report.py, make_bib.py
configs/             one YAML per run; never edit a config a committed result used
tests/               pytest; tiny fixtures only; incl. repo-hygiene and attribution checks
data/                raw/ cache/ sealed/ (large files gitignored; checksums in docs/data_cards.md;
                     sealed/<set>/SEAL.json IS committed)
models/              model weights (gitignored) + FROZEN_MANIFEST.json (committed at freeze tag)
results/             results JSON written by scripts; results/kaggle/<job>/<run_id>/
kaggle/jobs/         one folder per heavy job (launch.py pushed to Kaggle, job.py runs from the
                     pinned checkout); _template/ to copy; README.md explains workflow
paper/               main.tex, refs.bib (generated by make_bib.py), generated_macros.tex (gitignored)
docs/                HANDOFF*, decisions, claims, glossary, later, data_cards, brief/,
                     related_work.md, novelty_check.md, generated/ (auto-written pages),
                     audits/, learning/, upstream/ (drafts only, never sent by the assistant)
```

## Commands

```
make setup               # .venv with Python 3.11 via uv, installs lenser[dev]
make test                # full test suite
make clean-clone-test    # fresh clone of HEAD -> setup -> test (P0 gate)
make paper               # macros, language check, bib format check, PDF if LaTeX exists
make verify-bib-online   # resolve every reference on arXiv / Crossref
make p1-report           # rebuild docs/generated/P1_evidence.md from results/p1/*.json
```

Literature rules (P1 onwards): new references enter only through a scripted search
(`scripts/lit_search.py`, dated config) and `scripts/make_bib.py`; in `docs/related_work.md`
and `docs/novelty_check.md` double quotes are reserved for verbatim evidence under 15 words
(checked by `tests/test_p1_docs.py`). Never edit `docs/generated/` or `paper/refs.bib` by hand.
