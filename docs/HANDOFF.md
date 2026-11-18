# HANDOFF
Updated: 2026-11-18 10:35 IST | Account: B | Phase: P4: all pre-tag work done except the independent re-audit; then Srijeet's explanations and explicit yes for prereg-v1 | Last commit: see `git log -1`

## Done this session (17-18 Nov; standing permission: Mac at moderate load, Kaggle CPU allowed, no emails)
- **Fix settings decided and hashed (audit U5/U6 settled):** D-078 (settings of fixes 3-5; research note `docs/research/P4_research_fix_settings.md`), `configs/p4_fix_data_v1.yaml`, per-image observing conditions in the simulator (`draw_conditions`, `with_conditions`), `results/p4/fix_data_hashes_v1.json` (D-079).
- **Leakage check v2 passed** (`results/p4/disjoint_v2.json`): every sealed set verified; sealed images checked against each training-side set (final train/val + all fix data). `disjoint` now checks sealed vs each set (D-079).
- **Sealed ladder complete:** all 21 `SEAL.json` + generation results committed (D-066, D-064, D-071, D-073). The last three rungs were split across Kaggle jobs that each fit one session; split rendering is byte-identical to `generate` (test).
- **Leakage check passed** (`results/p4/disjoint_v1.json`, D-077): every seal verified file by file on Kaggle; no sealed image equals a final training/validation image.
- **Information-limit configs for the sealed sets** (`configs/p4_info_sealed_v1_{a1,a2,b,c,d,e}.yaml`, D-074), tested against the ladder and §4; run ONLY after `prereg-v1` (C2 and P-3 use them). Projected about 21 h on the Mac at 4 workers.
- **Final-model training config** (`configs/p4_final_models_v1.yaml`, D-076): §2 recipe; re-rendered data must reproduce the recorded hashes; no test split. GPU estimate (committed) about 22.75 T4 GPU-hours.
- Full-strength F6 design run (D-070), Kaggle lessons (D-069 zipped resume, D-073 pin stamped packages, D-075 timed-out kernels cannot be attached), `docs/learning/project_primer.md`.

## In progress (exact files/functions, what is half-finished)
- Nothing running. No uncommitted work.

## Next 3 steps (concrete commands)
1. **Independent re-audit** (verification protocol in CLAUDE.md): reviewer gets only the repo path, the P4 goal and the checklist; covers D-064 to D-079, the configs `p4_info_sealed_v1_*`, `p4_final_models_v1`, `p4_fix_data_v1`, the hash files and `disjoint_v1/v2`. Writes `docs/audits/P4_prep_reaudit.md`; update `docs/claims.md`; fix FAILs; re-run.
2. **Srijeet:** writes the `_to fill_` explanations in `docs/decisions.md`; remove the draft banner of `docs/preregistration.md`; explicit yes -> `git tag prereg-v1` + push the tag. Also approve the GPU estimate (about 22.75 T4 GPU-hours; Kaggle GPU quota resets Saturday).
3. **After the tag:** Kaggle GPU job folder for the four training sessions (resnet18; resnet18_pt; vit_tiny 0-2; vit_tiny 3-4; resume only from zipped datasets, pin stamped packages), train, `models/FROZEN_MANIFEST.json`, tag `models-frozen-v1`; in parallel the information configs on the Mac (`p3_information.py configs/p4_info_sealed_v1_<x>.yaml results/p4/info_sealed_v1_<x>.json`, about 21 h, `caffeinate -i`, 4 workers).

## Open questions for Srijeet
1. Explicit yes for `prereg-v1` once steps 1-2 are done (never created without it).
2. GPU approval for the final training (rule 9): about 22.75 T4 GPU-hours, after the tag.
3. Decisions D-052 to D-077 were taken under the delegation of 2026-11-16 and can be overturned before the tag; each needs Srijeet's own explanation.
4. Carried: D-019, second-mirror check, rotate the pasted Kaggle token; EMAIL-002 follow-up after 1-2 weeks if no reply.

## Kaggle jobs (name, status, where outputs go)
- Sealed images live in: kernel outputs `lenser-p4-ladder-v1-gen-a`, `-gen-f6a`, `-gen-f6b`, `-gen-f5x` (attachable), and private zipped datasets `lenser-ladder-cosmos-z` (F4 x2, R4a, R4b) and `lenser-ladder-genb-z` (F5 0.025, 0.05). Never push new versions of those kernels. `-gen-b` (timed out) cannot be attached.
- `lenser-p4-ladder-v1-disjoint` v2: COMPLETE, committed. Nothing running. GPU quota reserved for the final training.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P4_prep_audit.md`: blockers F1-F3 fixed (D-063). Settled since: ladder cost (decided D-065), sealing and leakage (D-077), training config (D-076). U5/U6 settled by D-078/D-079 (pending re-audit). Still UNCLEAR: Srijeet's explanations. D-064 to D-079 not yet independently re-audited.
- `make test`: 447 passed, 1 skipped on a clean tree.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`: that includes the sealed-set information runs. Do NOT create the tag without Srijeet's explicit yes.
- Kaggle: pin every package version a stamp records (astropy 8.0.3 broke a resume, D-073); resume only from zipped datasets; a timed-out kernel's output cannot be attached.
- Heavy CPU work: Kaggle CPU or the Mac at moderate load (at most 4 of 10 cores, `caffeinate -i`); Kaggle GPU only for training.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
```
