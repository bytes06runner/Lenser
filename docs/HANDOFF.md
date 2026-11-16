# HANDOFF
Updated: 2026-11-16 16:15 IST | Account: B | Phase: P4: WP1, WP2, WP4 built and checked (D-053 to D-056); design runs for F6/R4 running; WP3, WP5 next | Last commit: 9bae9bb (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval for Kaggle GPU jobs and downloads)
- **pyHalo CDM information on the full P3 test split** (`results/p3b/p3b_information_pyhalo_v3.json`, host = SIS M200, D-046): run on the Mac (Kaggle GPU quota ran out, D-048), 5,000 CDM images. On `docs/generated/P3b_evidence.md`: oracle S/N well above detection, but after the nuisance refit almost every image is below 3 (descriptive; supports the premise of claim C2 and prediction P-4). Provenance checked: start `e54f0cf`, end `daaf422`, only an unimported addition in between (D-050).
- **Design v4** (corrected F5) committed; v3's F5 variants labelled superseded at each heading.
- **Code review** `docs/audits/QA_2026-11-16_code.md` (F1-F16) → all fixed (D-050), then an independent re-check found one new bug in the fix (block size left out of the resume stamp), fixed and tested. Runs now record provenance at the start and mark the result dirty if code changes during the run; resume stamps use a code-only fingerprint plus package versions.
- **Calibration noise floor** (`lenser.uncertainty.calibration_noise_floor`, D-049) and research note `docs/research/P4_research_U8_U11_N5.md` (not yet citable: references must go through the scripted search).
- **Proposal to close the pre-registration's §10 items**: `docs/research/P4_open_items_proposal.md`.
- EMAIL-002 sent by Srijeet (marked SENT).
- **Pre-registration decisions** (D-052) and **WP1 + WP4 built** (D-053): `lenser.information.prior_aware_snr`, `nuisance_prior_from_settings`, `prior_linearity`, `ideal_observer_accuracy`; new module `lenser.confirmatory` (confidence gap and its tests, McNemar, intersection-union, lens-clustered AUC difference, C2 binomial test, frozen coverage threshold, worst group, flips, lensing-blind floor). Tests found that the gap must be taken over PREDICTED classes (D-053). Independent check: one high finding (P-3 bootstrap ignored that a lens appears on every rung) and several small ones, all fixed (D-054). Learning note `docs/learning/P4_explained.md`, glossary updated.
- **WP2 built** (D-055, D-056): pyHalo line-of-sight haloes for EVERY class from their own random stream (subhaloes unchanged: paired rungs); the prior-aware limit treats the line of sight as unknown clutter (`snr_prior_los`, Monte Carlo covariance from other line-of-sight draws, nested 16/32/64 with a convergence rule fixed before running); instrument rungs on the instrument grid with the R0 pyHalo cone (`instrument_rung_settings`); variant keys `instrument`, `los_samples`. Independent check: no high finding; medium/low findings fixed. Found and recorded: pyHalo results reproduce to about 1e-8 relative, not bit for bit (process-history jitter). `make test`: 397 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Mac, started 16:10 IST (expected about 3 h):** `scripts/p3_information.py configs/p4_design_los_v1.yaml results/p4/p4_design_los_v1.json`, then `configs/p4_design_r4_v1.yaml` → `results/p4/p4_design_r4_v1.json` (both committed at `9bae9bb` before running; logs in the session scratchpad `design_los.log`, `design_r4.log`). Resumable: re-run the same commands (chunks in `<out>.chunks/`). Do NOT edit files under src/ scripts/ configs/ kaggle/ notebooks/ until both finish (the result would be marked dirty, D-050); docs edits are fine.
- Kaggle `lenser-p3b-information-pyhalo` (kernel version 4, duplicate of the committed Mac result): cross-check only.

## Next 3 steps (concrete commands)
1. When both runs finish: check `git_dirty` false; show the new keys on the page (`scripts/p3b_report.py`: add the two files to the design candidates with STATUS None; render `snr_prior_los` and the `los_convergence` block); `make test`; commit. Read the convergence rule result: if NOT converged, record it and plan a larger M for the sealed-set runs.
2. **WP3**: `scripts/p4_generate_sealed.py` + cost-estimate script (per-rung fixture timings → CPU hours, disk, upload; note: information limit with line of sight takes about a minute per image, so the first-1,000-per-class subset on F6/R4b is many hours); new registered train/val/DANN/augmentation splits; seal round-trip test with fixture tags in a temporary repo; F7/R4 images resampled to the R0 grid (`lenser.sim.resample`).
3. **WP5**: family config + Holm-level script, power for the gap statistic, full dry run on a fixture ladder. Then sealed sets, audit of D-046 to D-056, Srijeet's yes for `prereg-v1`.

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
- WP1/WP4 check: fixed (D-054). WP2 check: fixed (D-056). Not yet audited as a set: D-047 to D-056 (planned before the tag). `make test`: 397 passed, 1 skipped.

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
