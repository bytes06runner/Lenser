# HANDOFF
Updated: 2026-11-16 13:55 IST | Account: B | Phase: P4: WP1 and WP4 built and checked (D-053, D-054); WP2, WP3, WP5 next | Last commit: 4a6d9bb (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval for Kaggle GPU jobs and downloads)
- **pyHalo CDM information on the full P3 test split** (`results/p3b/p3b_information_pyhalo_v3.json`, host = SIS M200, D-046): run on the Mac (Kaggle GPU quota ran out, D-048), 5,000 CDM images. On `docs/generated/P3b_evidence.md`: oracle S/N well above detection, but after the nuisance refit almost every image is below 3 (descriptive; supports the premise of claim C2 and prediction P-4). Provenance checked: start `e54f0cf`, end `daaf422`, only an unimported addition in between (D-050).
- **Design v4** (corrected F5) committed; v3's F5 variants labelled superseded at each heading.
- **Code review** `docs/audits/QA_2026-11-16_code.md` (F1-F16) → all fixed (D-050), then an independent re-check found one new bug in the fix (block size left out of the resume stamp), fixed and tested. Runs now record provenance at the start and mark the result dirty if code changes during the run; resume stamps use a code-only fingerprint plus package versions.
- **Calibration noise floor** (`lenser.uncertainty.calibration_noise_floor`, D-049) and research note `docs/research/P4_research_U8_U11_N5.md` (not yet citable: references must go through the scripted search).
- **Proposal to close the pre-registration's §10 items**: `docs/research/P4_open_items_proposal.md`.
- EMAIL-002 sent by Srijeet (marked SENT).
- **Pre-registration decisions** (D-052) and **WP1 + WP4 built** (D-053): `lenser.information.prior_aware_snr`, `nuisance_prior_from_settings`, `prior_linearity`, `ideal_observer_accuracy`; new module `lenser.confirmatory` (confidence gap and its tests, McNemar, intersection-union, lens-clustered AUC difference, C2 binomial test, frozen coverage threshold, worst group, flips, lensing-blind floor). Tests found that the gap must be taken over PREDICTED classes (D-053). Independent check: one high finding (P-3 bootstrap ignored that a lens appears on every rung) and several small ones, all fixed (D-054). Learning note `docs/learning/P4_explained.md`, glossary updated. `make test`: 380 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running on the Mac. No code is half-finished. WP1 and WP4 of `docs/P4_build_plan.md` are DONE; WP2, WP3, WP5 remain.
- Kaggle `lenser-p3b-information-pyhalo` (kernel version 4, duplicate of the committed Mac result) was still RUNNING at 13:10; cross-check only, do not commit a second result file without a decision entry.

## Next 3 steps (concrete commands)
1. **WP2** (`src/lenser/sim/deeplense_like.py`): line-of-sight haloes for all three classes when `pyhalo_los_normalization > 0` (check first whether pyHalo can draw line of sight without subhaloes; if not, record the cdm-only fallback in a decision entry), paired-image tests, Kaggle-like environment check; R4a/R4b as config overrides. Then a design run (new versioned config, Mac) for F6 and R4, with `prior_aware: true`.
2. **WP3**: `scripts/p4_generate_sealed.py` + a cost-estimate script (timings of a fixture per rung → projected CPU hours, disk, upload; stop and report if more than a few nights on the Mac); new registered train/val/DANN/augmentation splits; seal round-trip test with fixture tags in a temporary repo.
3. **WP5**: `configs/prereg_family_v1.yaml` + script printing count and Holm levels (and checking 1/(B+1) is below the smallest level), power for the gap statistic at 2,500 per class, full dry run on a fixture ladder. Then generate the real sealed sets, commit `SEAL.json`, audit D-046 to D-054, ask Srijeet for the one yes for `prereg-v1`.

## Open questions for Srijeet
1. None blocking. D-052 closed the six pre-registration items and accepted the P3 gate as reported (D-043); Srijeet can overturn any of it before the tag.
2. The `prereg-v1` tag will need one explicit yes when the sealed sets exist.
3. Carried: D-019 (P1 approval), second-mirror check, rotate the pasted Kaggle token. EMAIL-002 SENT 2026-11-16 (follow up politely after 1-2 weeks if no reply).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-baselines-sim`, `lenser-p3-baselines-kaggle-v2`: COMPLETE, committed.
- `lenser-p4-design-severities-v4`: COMPLETE, committed (`results/p4/`).
- `lenser-p3b-information-pyhalo` v4: RUNNING at 13:10 (duplicate of the committed Mac result; cross-check only).
- GPU quota for this week: exhausted; reserved for final model training from now on (D-048).

## Verification status (last audit file, PASS/FAIL items outstanding)
- P3: `docs/audits/P3_audit.md`; re-check `docs/audits/P3_recheck.md` (fixes D-046).
- Code review `docs/audits/QA_2026-11-16_code.md`: F1-F16 fixed and re-checked (D-050); F13 left (harmless).
- WP1/WP4 code check: findings fixed (D-054). Not yet audited as a set: D-047 to D-054 (planned before the tag). `make test`: 380 passed, 1 skipped.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; do NOT create the tag without Srijeet's approval.
- No code edits while a local run is writing results (D-050 marks it dirty).
- CPU-only heavy work on the Mac (resumable); Kaggle GPU only for training (D-048). The MacBook Air throttles; keep it plugged in.
- pyHalo pinned at 1.4.6; sim extra requires astropy 8 (D-047).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3b-information-pyhalo
```
