# HANDOFF
Updated: 2026-11-16 13:45 IST | Account: B | Phase: P4: decisions closed (D-052), build plan written; coding next | Last commit: e6d64ac (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval for Kaggle GPU jobs and downloads)
- **pyHalo CDM information on the full P3 test split** (`results/p3b/p3b_information_pyhalo_v3.json`, host = SIS M200, D-046): run on the Mac (Kaggle GPU quota ran out, D-048), 5,000 CDM images. On `docs/generated/P3b_evidence.md`: oracle S/N well above detection, but after the nuisance refit almost every image is below 3 (descriptive; supports the premise of claim C2 and prediction P-4). Provenance checked: start `e54f0cf`, end `daaf422`, only an unimported addition in between (D-050).
- **Design v4** (corrected F5) committed; v3's F5 variants labelled superseded at each heading.
- **Code review** `docs/audits/QA_2026-11-16_code.md` (F1-F16) → all fixed (D-050), then an independent re-check found one new bug in the fix (block size left out of the resume stamp), fixed and tested. Runs now record provenance at the start and mark the result dirty if code changes during the run; resume stamps use a code-only fingerprint plus package versions.
- **Calibration noise floor** (`lenser.uncertainty.calibration_noise_floor`, D-049) and research note `docs/research/P4_research_U8_U11_N5.md` (not yet citable: references must go through the scripted search).
- **Proposal to close the pre-registration's §10 items**: `docs/research/P4_open_items_proposal.md`.
- EMAIL-002 sent by Srijeet (marked SENT). `make test`: 350 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running on the Mac. No code is half-finished.
- **Pre-registration open items are CLOSED (D-052, under Srijeet's delegation of 2026-11-16).** Binding text: `docs/preregistration.md` (draft v2, still not frozen). Work to do: `docs/P4_build_plan.md` (WP1-WP5). This step made decisions only; no code was written for them.
- Kaggle `lenser-p3b-information-pyhalo` (kernel version 4, duplicate of the committed Mac result) was still RUNNING at 13:10; cross-check only, do not commit a second result file without a decision entry.

## Next 3 steps (concrete commands)
1. Read `docs/preregistration.md` and `docs/P4_build_plan.md`, then build **WP1** (prior-aware information limit in `src/lenser/information.py`: `nuisance_prior_from_settings`, `snr_prior`, ideal-observer ceiling; tests listed in the plan) and **WP4** (gap statistic, intersection-union test, AUC-difference bootstrap, lensing-blind floor). These two are independent of everything else. Cycle per package: research check → code with tests → independent code check.
2. **WP2** (line of sight for all classes, R4a/R4b) and **WP3** (sealed-set generator + cost estimate script; stop and report if the projected Mac time is more than a few nights), then the design run for F6 and R4.
3. **WP5** (family config, printed Holm levels, power for the gap statistic, full dry run on a fixture ladder). Then generate the real sealed sets on the Mac, commit `SEAL.json`, audit D-046 to D-052, and ask Srijeet for the one yes needed for `prereg-v1`.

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
- Not yet audited: D-047 to D-051 as a set (planned before the tag). `make test`: 350 passed, 1 skipped.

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
