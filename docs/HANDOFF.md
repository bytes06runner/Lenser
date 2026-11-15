# HANDOFF
Updated: 2026-11-16 00:58 IST | Account: A | Phase: P3 (in progress: simulator job and v2 diagnostic both RUNNING on Kaggle) | Last commit: a95811f (handoff commit follows)

## Done this session
- Kaggle-copy baselines v1 pulled and committed (`results/kaggle/p3_baselines_kaggle/20261115-2133_18ba9ca/`). ResNet-18 is OUTSIDE its pre-stated tolerance (about 20 points below the published value); ViT-Tiny has no published counterpart. Weights and logits are in `models/p3/p3_baselines_kaggle_v1/` (gitignored; hashes match results.json).
- D-032 (diagnosis and options) → Srijeet chose the v2 diagnostic after a methods review → D-033.
- Methods review `docs/research/P3_methods_review.md`; 15 method papers added via `configs/p1_lit_search_v3.yaml` (66 bib entries, all pass the online check).
- Code (tests: 248 passed, 2 skipped): recipe options in `lenser.train`; `resnet18_pt` in `lenser.models`; new `lenser.uncertainty` (calibration estimators, risk-coverage areas, temperature scaling, ensembles) and `lenser.stats` (bootstrap, McNemar, Holm); baselines record these as descriptive extras; `scripts/p3_report.py` for the P3 page.
- v2 diagnostic config and job (`configs/p3_baselines_kaggle_v2.yaml`, `kaggle/jobs/p3_baselines_kaggle_v2`, pinned to `e98efc9`); code bundle on Kaggle refreshed (main at `aaa9abc`).

## In progress (exact files/functions, what is half-finished)
- `srijeetbanerjee/lenser-p3-baselines-sim` (version 2 of the kernel, pinned `18ba9ca`): RUNNING since about 21:35 IST on 2026-11-15; estimate 3.5-4 GPU-hours.
- `srijeetbanerjee/lenser-p3-baselines-kaggle-v2` (pinned `e98efc9`): **RUNNING** since about 00:45 IST on 2026-11-16 (Srijeet cancelled a duplicate first version of the simulator job that held the second GPU slot). Estimate about 2 GPU-hours.
- `scripts/p3_report.py` knows the v1 Kaggle job and the simulator job only; add the v2 job when its results exist.

## Next 3 steps (concrete commands)
**Read `docs/master_plan.md` first:** what we are building, the twelve upgrades (U1-U12), the order of work, and which items need Srijeet's decision. Srijeet (2026-11-16): no deadline; aim for the strongest honest result.
1. Simulator job: `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-sim`; when COMPLETE pull with `kaggle kernels output ... -p <scratch>`, copy `p3_baselines_sim_v1/results.json` to `results/kaggle/p3_baselines_sim/<YYYYMMDD-HHMM>_18ba9ca/p3_baselines_sim_v1/`, weights and logits to `models/p3/p3_baselines_sim_v1/`, check hashes, commit.
2. v2 job: `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-kaggle-v2`; when COMPLETE pull the same way into `results/kaggle/p3_baselines_kaggle_v2/<run_id>/p3_baselines_kaggle_v2/` and `models/p3/p3_baselines_kaggle_v2/`.
3. Extend `scripts/p3_report.py` (+ test) with the v2 job, generate `docs/generated/P3_evidence.md`, write the gate verdict (v1 outside tolerance; v2 explains it or not), propose the final simulator training run (recipe, 5 seeds, GPU estimate) for Srijeet's approval, then run the P3 audit.

## Open questions for Srijeet
000. Master plan items marked [decide]: U3 (marginalised information limit), U4 (physical subhalo populations), U7 (dose-response ladders), U11 (label-free look at real lenses). Which are in scope?
0. Which improvements from the plan below do you want in scope (items 2, 4, 5, 8 change the size of the study)?
1. After v2: approve a final 5-seed training run of the study models on the simulator (estimate to follow)?
2. D-019: was the 2026-11-15 instruction your approval of P1?
3. OK to download about 1 MB from the second mirror `dmitriizagorulia/gsoc-deeplense-common` to compare with our manifest?
4. EMAIL-002 (data links) can be sent any time; EMAIL-001 after P5 results (`docs/roadmap.md`).
5. Rotate the Kaggle API token that was pasted in chat (not stored or used).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-smoke`: COMPLETE (pass).
- `lenser-p3-baselines-kaggle`: COMPLETE; results committed (see above).
- `lenser-p3-baselines-sim`: RUNNING; outputs go to `results/kaggle/p3_baselines_sim/<run_id>/`.
- `lenser-p3-baselines-kaggle-v2`: RUNNING; outputs go to `results/kaggle/p3_baselines_kaggle_v2/<run_id>/`.
- Code dataset `srijeetbanerjee/lenser-src` (private): bundle of `main` at `aaa9abc`. Refresh before pinning a newer commit: `git bundle create <dir>/lenser.bundle main`, a `dataset-metadata.json` with `{"id": "srijeetbanerjee/lenser-src", "title": "lenser-src", "licenses": [{"name": "other"}]}`, then `uvx --with six kaggle datasets version -p <dir> -m "main at <sha>"`.
- Kaggle limit: 2 GPU batch sessions at once per account.

## Verification status (last audit file, PASS/FAIL items outstanding)
- P2 closed (D-028). P3: no audit yet (phase not finished).
- Gate status: v1 comparison on the Kaggle copy is OUTSIDE TOLERANCE; explanation pending the v2 diagnostic (post hoc, labelled as such). Simulator comparison pending.
- `make test`: 248 passed, 2 skipped. `make verify-bib-online`: 66 entries, 0 failing.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- v2 is POST HOC: never present it as the pre-stated gate test; v1 stays in the record.
- The new estimators in `lenser.uncertainty` are candidates; P4 fixes the confirmatory ones. Looking at v1 in-distribution logits is fine; no shifted test set exists yet.
- The simulator job uses the v1 ResNet recipe, so its ResNet-18 may be under-trained too; read its histories before using it.
- Literature results now live in `results/p1/lit_search_v3.json`; bib key `hendrycks2019` is now `hendrycks2019b`.
- Never edit a committed config; new sims must be registered in `configs/split_registry.yaml` first.
- Do not run two accounts in this folder at once (both would push the same jobs).

### Project position and improvement plan (Srijeet asked for this on 2026-11-16; full text: `docs/research/P3_position_and_improvements.md`)
- **What we do, simply:** DeepLense networks guess the kind of dark matter from simulated lensing images. We do not find dark matter; we test whether those networks stay accurate AND honest about their confidence as images get more realistic, whether they can say "I don't know", and whether common fixes restore honesty.
- **Honest position:** a careful measurement study, not a field-beating result; no "first"/"best" claims. Engineering discipline is strong; science results do not exist yet (no shifted evaluation; first ResNet-18 baseline below the published number, v2 diagnostic running).
- **GSoC:** emailing ml4-sci@cern.ch is fine any time (never mentors directly). Admission is separate and not guaranteed: test tasks + CV + proposal fitting an idea on their list (2027 list, tests and dates not published yet; unverified).
- **DeepLense has:** many classifiers, domain adaptation judged by accuracy/AUROC, simulators. **It lacks:** any calibration, abstention or out-of-distribution evaluation in code; working dataset links, seeds, checksums; noise in Models II/III as coded; realistic-image tests of the classification task.
- **Improvement plan, in order:** (1) sound baselines: read v2, then one final 5-seed simulator run, CNN and transformer both pretrained; (2) dose-response curves: several severities per realism factor; (3) physically grounded rungs (instrument settings with real noise, licensed real sources, pyHalo line-of-sight halos, lens multipoles); (4) shortcut audit: does the classifier use physics or simulator quirks (P2 findings H1-H5); (5) extended (NFW-type) subhalos as an extra factor; (6) evaluation fixed in P4: proper scores first, debiased calibration error, risk-coverage areas, paired statistics; (7) abstention framed as follow-up triage; (8) label-free look at real lens images (later list unless approved); (9) upstream drafts: evaluation utility, data note, reproducibility findings.
- **For the next session:** do not start any of (2)-(5), (8) without Srijeet's choice; they belong in the P4 pre-registration discussion.

### Centrepiece: physical information limit (D-034 ACCEPTED by Srijeet 2026-11-16, D-035; full text: `docs/research/P3_breakthrough_candidates.md`)
- **Idea:** for each simulated image compute the *oracle signal-to-noise* of the substructure (same seed rendered with and without substructure, noise off, divided by the noise model) and score every classifier's confidence and abstention against it. It gives "does the model know when it is wrong?" a physical ground truth.
- **Mac trials (exploratory, NOT results; scripts in `docs/research/exploratory/`):** (a) lensing-blind statistics do not separate the Kaggle-copy classes (shortcut idea not supported there); (b) in the DeepLenseSim recipe as coded the oracle signal is very large for both classes; with the subhalo slope from DeepLenseSim's own docstring the cold-dark-matter signal falls below detection for most images.
- **Claims to verify (each may fail):** C1 the task is hard because of unknown lens and source, not noise; C2 the benchmark's cold-dark-matter class is easy only because of its heavy subhalos; C3 confidence should fall and abstention rise as the oracle signal falls; C4 report every rung as a function of oracle signal.
- **Done (step 1):** `lenser.oracle`, `scripts/p3_oracle_snr.py`, `configs/p3_oracle_snr_v1.yaml` (registered pairing with the P3 simulator test split), tests; committed results `results/p3/oracle_snr_v1.json` (per-image oracle signal for the 5,000 cdm and 5,000 axion test images, in test order). They support C1: in the recipe as coded the oracle signal is far above the noise for essentially every image.
- **Remaining steps for the next session:**
  1. Add an oracle section to `scripts/p3_report.py` so the quantiles appear in `docs/generated/P3_evidence.md` (no hand-typed numbers).
  2. Scripted literature search (new versioned config) for lensing sensitivity functions and machine-learning sensitivity maps; position the claim; no "first" wording.
  3. C2 needs a properly normalised subhalo population (pyHalo), not the recipe's fixed count; do not state C2 before that.
  4. Join the oracle signal to the test logits of the finished baselines (same seeds) and plot accuracy, confidence and abstention against it, as a descriptive P3 figure; the confirmatory version goes into the P4 pre-registration.
- **Wording:** a simulation study; the oracle is an upper bound; rules 6 and 12 apply.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-sim
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-kaggle-v2
```
