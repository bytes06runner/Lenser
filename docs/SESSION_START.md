# Session start prompt (paste into a new assistant session, either account)

I am Srijeet. This continues an existing project; you are joining it for the first time.
The attached kickoff prompt and project overview are the original brief. Their "first
session" instructions (ask questions, do P0) are ALREADY DONE: do not redo P0 or P1.

**This session: Account B.** (Change to A when using the other account.)

## Where everything is
- GitHub repo (private): https://github.com/bytes06runner/Lenser (branch `main`).
- Local clone on this Mac: `/Users/srijeetprasadbanerjee/Desktop/Lenser`. Work in this folder.
- The brief is also stored in the repo: `docs/brief/kickoff.md` and `docs/brief/overview.md`.
- The repo is the ONLY shared memory between accounts. Never rely on chat history.

## Do this first, before anything else
1. `cd /Users/srijeetprasadbanerjee/Desktop/Lenser && git status && git pull`
   (if `git status` shows uncommitted changes, STOP and tell me; another session may have left them).
2. Make sure the commit identity is set (it is per-repo):
   `git config user.name bytes06runner && git config user.email cybrobasics@gmail.com`
3. Follow the start-of-session protocol in `CLAUDE.md`: read `CLAUDE.md`, `docs/HANDOFF.md`,
   the last 3 entries of `docs/HANDOFF_LOG.md`, `docs/decisions.md`, `git log -15`, then run
   `make test` (if `.venv` is missing: `make setup && uv pip install --python .venv/bin/python -e ".[dev,lit]"`).
4. Reply with the 5-line summary: current phase, last verified state, next step, open
   questions, anything inconsistent. Then wait for my go-ahead.

## State when this prompt was written (verify against docs/HANDOFF.md; the repo wins)
- P0 (setup) done and approved. P1 (literature and novelty check) done; **awaiting my approval to start P2**.
- Novelty verdict (`docs/novelty_check.md`): our exact study was not found; gap open but narrow.
- Last audits: `docs/audits/P0_audit.md`, `docs/audits/P1_audit.md`, `docs/audits/P1_recheck.md`.
- Next phase P2: lenstronomy notebook (~10 images, one setting at a time, plain-language
  explanations); locate and verify DeepLense Model I-IV datasets and DeepLenseSim yourself;
  `docs/data_cards.md` with sizes, classes, shapes, licenses and SHA-256 checksums.

## Rules that are easy to break (all are in CLAUDE.md; these matter most)
- Commits authored and committed as `bytes06runner <cybrobasics@gmail.com>`. No
  co-author trailers, no "Generated with" lines, no AI product or vendor names in commit
  messages, PR text or repo files (the file name `CLAUDE.md` is the only allowed exception).
  `tests/test_repo_hygiene.py` fails otherwise.
- Push to `main` of bytes06runner/Lenser is allowed. Upstream ML4SCI/DeepLense is
  read-only: never push, open issues/PRs or email anyone; draft in `docs/upstream/` for me.
- No number in docs or paper unless a committed script printed it from a committed results
  file. Commit scripts and configs BEFORE running them (results from a dirty tree are refused).
- Never edit a committed run config; make a new versioned config and a new results file.
- Never hand-edit `docs/generated/` or `paper/refs.bib`; regenerate them.
- Heavy compute only on Kaggle (username `srijeetbanerjee`), with a GPU-hour estimate and my
  approval first. Local runs under ~5 minutes on this MacBook Air.
- One phase at a time; end each phase with the independent-reviewer verification protocol;
  stop and report when a gate fails. Explain physics and ML terms in plain words.
- End of session (or when I say "handoff"): commit and push everything, overwrite
  `docs/HANDOFF.md` with its template, append to `docs/HANDOFF_LOG.md`, and tell me
  "Handoff written at <commit>. Safe to switch accounts."
- Use they/them or my name for me; do not assume pronouns.
