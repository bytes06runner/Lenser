# Roadmap: where we are, what is left, and when to contact anyone

Written 2026-11-15 (Account B), at the start of P3. Update this page when a phase closes. Priority order
(Srijeet, 2026-11-15): **research first, then the paper, then outreach (email, pull requests, GSoC).**

## The project as a clinical trial (a professional analogy)

Our study tests whether *diagnostic tools* (dark-matter classifiers) stay honest when the *patients* change
(realistic telescope images instead of clean simulations). The phases map onto a trial:

| Trial step | Our phase | Status |
|---|---|---|
| Set up the lab, the rules and the record-keeping (lab notebook, audit trail) | P0 Setup | **done** |
| Literature review: has this trial been run before? | P1 Literature + novelty | **done** (gap open but narrow) |
| Prepare and validate the materials: where samples come from, are they what the label says | P2 Learn + data | **done** (official data unavailable; own simulator built; one copy checksummed) |
| Calibrate the instruments against a known standard | P3 Baseline | **in progress** |
| Register the trial protocol before seeing results | P4 Pre-registration + model freeze | next |
| Run the trial: the frozen tools on increasingly realistic patients | P5 Shift-ladder evaluation | |
| Test the treatments: do fixes restore honest confidence? | P6 Fixes | |
| Publish | P7 Paper (workshop + journal) | |
| Apply for funding / collaboration | P8 GSoC pack | |

**How much is done.** About a third of the phases, but less than a third of the effort. The foundations are the
part that makes the results trustworthy, and they are finished: rules, audit trail, literature check, a
reproducible data source, a seed registry that prevents test-set leakage. Most of the remaining effort is the science
(P3-P6: compute on Kaggle GPUs plus careful analysis) and the writing (P7). A rough split of the remaining effort:
P3 a small part, P4 a small part (thinking, little compute), **P5-P6 the largest part**, P7 a large part, P8 small.

## What each remaining phase delivers

- **P3 Baseline:** ResNet-18 and a small ViT, three seeds each, on (a) our simulator and (b) the Kaggle copy;
  compared with published numbers under tolerances fixed before training. Output: trained weights and logits.
- **P4 Pre-registration:** the ladder rungs (realism factors one at a time, then combined), the metrics and their
  exact estimators, the statistics, the sample sizes, and the success criteria. Then the git tags `prereg-v1` and
  `models-frozen-v1`, and the sealed test sets. After this point, nothing about the plan can change without
  being labelled post hoc.
- **P5 Shift-ladder evaluation:** the frozen models on every rung: accuracy, AUC, calibration, risk-coverage.
- **P6 Fixes:** temperature scaling, ensembles, augmentation, one domain-adaptation method. The key question:
  does a fix that restores accuracy also restore honest confidence?
- **P7 Paper:** a 4-page workshop version (NeurIPS ML4PS) and the full journal version (RASTI); every number
  injected from results files.
- **P8 GSoC pack:** the proposal built on our results, plus small upstream contributions.

## When to email, when to open pull requests (recommendation)

The rule stays: Srijeet sends everything; the assistant only drafts (CLAUDE.md rule 10).

| What | When | Why then |
|---|---|---|
| **EMAIL-002** (ask ML4SCI for the current Model I-IV links and the generating code version) | **Any time; now is fine** | A factual question that can only help: the answer would settle hypothesis H1 and let us compare on the official files. It reveals nothing about our results. |
| **EMAIL-001** (introduce the project and the idea) | **After P5 has first results**, ideally with a preprint draft | Mentors respond better to concrete results than to plans; by then we can show calibration-under-shift numbers nobody has. |
| **Pull requests to ML4SCI/DeepLense** (small, genuine fixes) | **After the paper draft exists, before the GSoC proposal period** | Their README asks for an email first; PRs should come from someone with credible work. Candidates: a data note for the dead links, reproducibility fixes we hit during P3. Only after the email gets a reply. |
| **GSoC proposal** | In the GSoC 2027 application window (dates not yet published; the 2026 window was in March per the project brief, unverified) | Built on our own results and preprint. |
| **Workshop paper (ML4PS)** | Its 2027 deadline (usually late summer; unverified) | Research and paper come first, as Srijeet asked. |

A preprint (arXiv) of the paper before the GSoC window is the strongest position: research done, paper written,
then outreach that points to both.

## Unverified dates

None of the external dates above has been checked (GSoC 2027, ML4PS 2027, RASTI). Check them when each becomes
relevant and record the source here.
