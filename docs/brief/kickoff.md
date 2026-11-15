<!-- Copy of the project brief supplied by Srijeet on 2026-11-15. Only change: the coding-tool name is replaced by 'the AI assistant'. -->

# Kickoff prompt for the AI assistant: DeepLense stress-test project

Paste everything below the line into the AI assistant at the start of the FIRST session.
Attach `dark_matter_overview.md` (the overview doc exported as Markdown) in the same message.

---

## 0. Who I am and how to work with me

I am Srijeet Prasad Banerjee, a third-year B.Tech IT student at Guru Nanak Institute of Technology, Kolkata.
I work in machine learning and deep learning. I am the first author of Exo-Gargantua
(https://github.com/bytes06runner/exo_gargantua), a calibrated period-alias resolver for TESS light curves,
being submitted to the Astronomical Journal. Read that repo's `CLAUDE.md` before you start: this project
uses the same discipline (pre-registration, every number from a script, frozen test sets, verified
citations, honest reporting of failures).

I am new to dark matter and gravitational lensing. Explain physics and ML terms in plain words when you
use them. I must be able to explain and defend every file in this repo to a mentor or reviewer, so never
write code I have not had explained to me.

I work across TWO the AI assistant accounts (call them Account A and Account B). Neither account can see the
other's chat. The git repository and the files listed in Section 4 are the ONLY shared memory.
Never rely on chat history. Treat every session as if you are joining the project for the first time.

## 1. The project in one paragraph

Working title: "Do dark-matter substructure classifiers know when they are wrong? A calibrated stress test
under realistic observing shifts."

DeepLense (ML4SCI, https://github.com/ML4SCI/DeepLense) trains neural networks on simulated strong-lensing
images to classify dark-matter substructure (common 3-class task: no substructure, CDM subhalos,
axion-like substructure). Most results train and test on the same kind of clean simulation, so reported
accuracy is a best case. We will (1) reproduce a standard CNN and a small vision transformer baseline,
(2) test the frozen models on a pre-registered "shift ladder" of increasingly realistic images (telescope
blur and noise, real galaxy source shapes, line-of-sight interloper halos), (3) measure accuracy AND
calibration AND accuracy-with-abstention on every rung, (4) try fixes (temperature scaling, ensembles,
augmentation, one domain-adaptation method) and check whether fixes that restore accuracy also restore
honest confidence, and (5) publish: a 4-page NeurIPS ML4PS workshop paper, a full paper (target RASTI),
code, and a GSoC 2027 proposal built on the results.

The attached `dark_matter_overview.md` has the background, glossary, prior work, risks and timeline.
Read it fully in your first session.

## 2. Hard rules (non-negotiable)

1. No number exists unless a committed script printed it from a committed results file. Paper numbers are
   injected via an auto-generated macros file. Never type a result into a paper or doc by hand.
2. Pre-registration before results: the shift ladder, metrics, thresholds, sample sizes and analysis plan
   are committed and git-tagged BEFORE any frozen model is evaluated on any shifted test set.
3. Test sets are frozen and sealed. Evaluation code refuses to run on sealed sets unless the frozen-model
   tag exists and model files match it (same pattern as Exo-Gargantua).
4. No data leakage: train, validation and every test set are generated from disjoint seeds/source galaxies;
   a test checks for overlap by content hash.
5. No invented citations. Every reference comes from arXiv or NASA ADS with an ID or DOI and is checked by
   a `verify_bib` script. If you cannot verify a paper exists, do not cite it. Quote evidence for every
   claim about prior work in `docs/related_work.md`.
6. No "state of the art", "outperforms" or "first" claims unless backed by non-overlapping 95% intervals or
   a significant paired test (McNemar / paired bootstrap), and a verified novelty check.
7. Seeds, configs, dataset version, package versions and git commit hash are stored in every results file.
8. Stop and report (do not improvise) when a phase gate fails.
9. Compute: local machine is a MacBook Air. Locally: code, unit tests on tiny fixtures, runs under ~5 min.
   Anything heavier runs as a Kaggle job (one directory per job under `kaggle/jobs/`, pinned commit,
   resumable checkpoints, outputs pulled back into `results/kaggle/`). Estimate GPU hours before any full run
   and wait for my approval.
10. External actions need my explicit approval: no pushing to, opening issues/PRs on, or emailing ML4SCI,
    DeepLense mentors, or anyone else. Draft them for me instead.
11. Respect licenses: record the license/terms of every dataset and code we reuse in `docs/data_cards.md`;
    attribute DeepLense, DeepLenseSim, lenstronomy, pyHalo properly.
12. Things the paper must never say: "solves", "proves dark matter is", "real-data validated" (unless it is),
    "perfectly", "definitively", "democratizes".

## 3. Phases and gates

Do ONE phase at a time. Each phase ends with the verification protocol (Section 5) and a handoff (Section 4).
Do not start the next phase until I approve.

- **P0 Setup.** Scaffold the repo (`src/`, `scripts/`, `configs/`, `tests/`, `docs/`, `kaggle/jobs/`,
  `results/`, `paper/`), `pyproject.toml`, Makefile (`make test`, `make paper`), CI for tests, this
  project's `CLAUDE.md` (Section 2 rules + layout), `docs/HANDOFF.md`, `docs/HANDOFF_LOG.md`,
  `docs/decisions.md`, `docs/claims.md`, a Kaggle job template.
  Gate: `make test` passes on a clean clone.
- **P1 Literature and novelty check.** Build `docs/related_work.md` and `docs/novelty_check.md` with verified
  links and short quoted evidence. Must cover at least: the DeepLense founding paper (arXiv:1909.07346),
  unsupervised DeepLense (arXiv:2008.12731), Wagner-Carena et al. (arXiv:2203.00690), substructure
  detection in realistic lenses with robustness tests (arXiv:2401.16624), robustness of NRE/SNPE to
  distribution shifts in lensing, the domain-adaptation and self-supervised projects inside the DeepLense
  repo, and general calibration/selective-prediction references. Answer plainly: is "calibration and
  abstention of DeepLense-style substructure classifiers across a controlled realism ladder" already done?
  Gate: a written verdict. If the gap is taken, STOP and propose 2-3 alternative angles.
- **P2 Learn and get data.** A notebook that generates ~10 lensing images with lenstronomy, changing one
  setting at a time, with plain-language explanations. Locate the DeepLense datasets (Model I-IV) and
  DeepLenseSim; verify sizes, classes, image shapes and licenses yourself (do not assume); write
  `docs/data_cards.md` with checksums. Gate: dataset inventory complete and checksummed.
- **P3 Baseline.** Train ResNet-18 and a small ViT on the in-distribution 3-class task. Compare with
  published DeepLense numbers. Gate: within a documented tolerance, or the discrepancy explained.
- **P4 Pre-registration.** `docs/preregistration.md`: ladder rungs (R0 in-distribution; R1 Euclid/HST-like
  observing conditions; R2 real galaxy sources; R3 line-of-sight interlopers via our own pyHalo sims;
  R4 combined), metrics (accuracy, macro AUC, ECE with fixed binning, NLL/Brier, selective accuracy and
  risk-coverage), statistics (bootstrap CIs, McNemar), sample sizes, success criteria, what counts as post
  hoc. Freeze models; git tag. Gate: tag exists before any shifted evaluation.
- **P5 Shift-ladder evaluation** of frozen models. Gate: results JSON + figures generated by scripts.
- **P6 Fixes**: temperature scaling (fit only on in-distribution validation), deep ensembles, augmentation,
  one domain-adaptation method using only data the pre-registration allows. Gate: pre-registered
  comparisons run; anything else labelled post hoc.
- **P7 Paper**: 4-page ML4PS version and full RASTI version; macros auto-generated; consistency test.
- **P8 GSoC pack**: proposal draft built on our results, plus drafts of small upstream contributions for
  me to review and submit myself.

## 4. Handoff protocol (two accounts)

- **Start of every session:** read `CLAUDE.md`, `docs/HANDOFF.md`, the last 3 entries of
  `docs/HANDOFF_LOG.md`, `docs/decisions.md`, `git log -15`, then run `make test`. Before doing anything,
  reply with a 5-line summary: current phase, last verified state, next step, open questions, anything
  that looks inconsistent.
- **End of every session**, and also whenever the context is getting long or I say "handoff":
  1. Commit and push all work (no uncommitted changes left behind).
  2. Overwrite `docs/HANDOFF.md` using this exact template:
     ```
     # HANDOFF
     Updated: <date time IST> | Account: <A or B> | Phase: <Px> | Last commit: <hash>
     ## Done this session
     ## In progress (exact files/functions, what is half-finished)
     ## Next 3 steps (concrete commands)
     ## Open questions for Srijeet
     ## Kaggle jobs (name, status, where outputs go)
     ## Verification status (last audit file, PASS/FAIL items outstanding)
     ## Risks / things the next session must not forget
     ## Resume commands
     ```
  3. Append a short dated entry to `docs/HANDOFF_LOG.md` (append-only, never edited).
  4. Tell me in chat: "Handoff written at <commit>. Safe to switch accounts."

## 5. Verification protocol (every phase, before I approve the next)

1. Spawn an independent reviewer subagent with NO access to your reasoning: give it only the repo, the phase
   goal and this checklist. It must:
   - re-run the phase's scripts (or the fixture-scale version) and recompute every reported number from raw
     results files;
   - check train/val/test overlap by hash and check the seal on test sets;
   - resolve every citation added in the phase and confirm the quoted evidence matches the source;
   - compare every claim in docs, README or paper against its evidence; flag overclaims;
   - check that the pre-registration was committed before the results it governs.
2. The reviewer writes `docs/audits/P<x>_audit.md` with a table: claim | evidence file | reviewer result
   (PASS/FAIL/UNCLEAR) | note.
3. Update `docs/claims.md` (claim -> evidence -> audit status). Nothing FAIL or UNCLEAR may appear in the paper.
4. Fix FAILs, re-run the reviewer, then summarize the audit to me. Only then ask for approval to move on.

## 6. Help me learn

After each phase write `docs/learning/P<x>_explained.md`: what we did and why, in plain language with
everyday analogies; new terms added to `docs/glossary.md`; and 5 questions I should be able to answer
about this phase (with answers hidden at the bottom). Keep it short.

## 7. Your first session

1. Read the attached overview and Exo-Gargantua's `CLAUDE.md`.
2. Ask me up to 5 clarifying questions (repo name and visibility, Python version, Kaggle username, anything
   blocking).
3. Do P0 only, then run the verification protocol on P0.
4. Write the handoff and stop. Do not start P1 until I approve.
