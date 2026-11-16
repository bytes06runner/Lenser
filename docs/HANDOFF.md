# HANDOFF
Updated: 2026-11-16 13:15 IST | Account: B | Phase: P3 done and audited (gate verdict for Srijeet, D-043) + P3b built + P4 DRAFT (open items proposed) | Last commit: 123bc15 (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval for Kaggle GPU jobs and downloads)
- **pyHalo CDM information on the full P3 test split** (`results/p3b/p3b_information_pyhalo_v3.json`, host = SIS M200, D-046): run on the Mac (Kaggle GPU quota ran out, D-048), 5,000 CDM images. On `docs/generated/P3b_evidence.md`: oracle S/N well above detection, but after the nuisance refit almost every image is below 3 (descriptive; supports the premise of claim C2 and prediction P-4). Provenance checked: start `e54f0cf`, end `daaf422`, only an unimported addition in between (D-050).
- **Design v4** (corrected F5) committed; v3's F5 variants labelled superseded at each heading.
- **Code review** `docs/audits/QA_2026-11-16_code.md` (F1-F16) → all fixed (D-050), then an independent re-check found one new bug in the fix (block size left out of the resume stamp), fixed and tested. Runs now record provenance at the start and mark the result dirty if code changes during the run; resume stamps use a code-only fingerprint plus package versions.
- **Calibration noise floor** (`lenser.uncertainty.calibration_noise_floor`, D-049) and research note `docs/research/P4_research_U8_U11_N5.md` (not yet citable: references must go through the scripted search).
- **Proposal to close the pre-registration's §10 items**: `docs/research/P4_open_items_proposal.md`.
- EMAIL-002 sent by Srijeet (marked SENT). `make test`: 350 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Mac run, started 13:13 IST:** `.venv/bin/python scripts/p3_information.py configs/p4_design_severities_v5.yaml results/p4/p4_design_severities_v5.json` (wider blur, D-051, committed at `123bc15` before running). Expected 35-60 min. Resumable: if interrupted, re-run the same command (chunks in `results/p4/p4_design_severities_v5.json.chunks/`, gitignored). Do NOT edit files under src/ scripts/ configs/ kaggle/ notebooks/ while it runs (the result would be marked dirty, D-050); docs edits are fine.
- Kaggle `lenser-p3b-information-pyhalo` (kernel version 4, same config as the Mac result) was still RUNNING at 13:10 despite the quota. If it completes, its output is a reproducibility cross-check (same seeds, so per-image numbers should be identical); do not commit it as a second result file without a decision entry.

## Next 3 steps (concrete commands)
1. When the v5 run finishes: check `git_dirty` is false in `results/p4/p4_design_severities_v5.json`, `.venv/bin/python scripts/p3b_report.py`, `make test`, commit, push. Then fill the F1 line of `docs/research/P4_open_items_proposal.md` (three widths spanning "barely changes" to "information mostly gone").
2. Close the pre-registration's §10 items with Srijeet (proposal file above; GPU budget about one week of quota), then: generate sealed test sets (CPU, Mac, resumable) → commit SEAL.json → tag `prereg-v1` (only with Srijeet's explicit approval) → train final models on Kaggle GPU → `models-frozen-v1`.
3. Enter the U8/U11/N5 references through `scripts/lit_search.py` (new dated config) before citing any of them; then a last focused audit of D-046 to D-051 before the tag.

## Open questions for Srijeet
1. P3 gate (D-043): accept the explanation for the simulator ViT comparison, require a further check, or amend the comparison?
2. Pre-registration §10 (six items, `docs/research/P4_open_items_proposal.md`) and the GPU budget for the final models.
3. Kaggle CPU sessions for sealed-set generation (D-048), or Mac only?
4. Carried: D-019 (P1 approval), second-mirror check, rotate the pasted Kaggle token. EMAIL-002 SENT 2026-11-16 (follow up politely after 1-2 weeks if no reply).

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
ls results/p4/p4_design_severities_v5.json.chunks/ | wc -l
.venv/bin/python scripts/p3_information.py configs/p4_design_severities_v5.yaml results/p4/p4_design_severities_v5.json
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3b-information-pyhalo
```
