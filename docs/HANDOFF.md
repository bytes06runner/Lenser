# HANDOFF
Updated: 2026-11-18 09:46 IST | Account: B | Phase: P4: sealed ladder complete (21/21) and leakage-checked; training and information configs fixed; P6 fix settings and re-audit left before the tag | Last commit: see `git log -1`

## Done this session (17-18 Nov; standing permission: Mac at moderate load, Kaggle CPU allowed, no emails)
- **Sealed ladder complete:** all 21 `SEAL.json` + generation results committed (D-066, D-064, D-071, D-073). The last three rungs were split across Kaggle jobs that each fit one session; split rendering is byte-identical to `generate` (test).
- **Leakage check passed** (`results/p4/disjoint_v1.json`, D-077): every seal verified file by file on Kaggle; no sealed image equals a final training/validation image.
- **Information-limit configs for the sealed sets** (`configs/p4_info_sealed_v1_{a1,a2,b,c,d,e}.yaml`, D-074), tested against the ladder and §4; run ONLY after `prereg-v1` (C2 and P-3 use them). Projected about 21 h on the Mac at 4 workers.
- **Final-model training config** (`configs/p4_final_models_v1.yaml`, D-076): §2 recipe; re-rendered data must reproduce the recorded hashes; no test split. GPU estimate (committed) about 22.75 T4 GPU-hours.
- Full-strength F6 design run (D-070), Kaggle lessons (D-069 zipped resume, D-073 pin stamped packages, D-075 timed-out kernels cannot be attached), `docs/learning/project_primer.md`.

## In progress (exact files/functions, what is half-finished)
- Nothing running. No uncommitted work.

## Next 3 steps (concrete commands)
1. **P6 fix settings before the tag (audit U5/U6):** write the configs for §8 fixes 3-5 (realism-augmentation draw distribution over the F1/F2 ranges; DANN target split settings from `p4_final_data_v1` split 2, never sealed sets; condition-aware temperature validation sets from registered validation seeds), record hashes of splits 2-3 and augmentation draws, extend the leakage check to them; tests like `tests/test_info_sealed_configs.py`.
2. **Independent re-audit** of D-064 to D-077 + the U5/U6 configs (verification protocol in CLAUDE.md) -> update `docs/audits/P4_prep_audit.md` and `docs/claims.md`; fix FAILs.
3. **Ask Srijeet** for: (a) the explicit yes for `prereg-v1` (remove the draft banner first); (b) approval of the GPU estimate (about 22.75 T4 GPU-hours, four sessions); (c) their own explanations in the `_to fill_` lines of the decisions. Then tag, push the tag, train (Kaggle job folder for the four sessions still to write), freeze, tag `models-frozen-v1`, then run the information configs and the evaluation.

## Open questions for Srijeet
1. Explicit yes for `prereg-v1` once steps 1-2 are done (never created without it).
2. GPU approval for the final training (rule 9): about 22.75 T4 GPU-hours, after the tag.
3. Decisions D-052 to D-077 were taken under the delegation of 2026-11-16 and can be overturned before the tag; each needs Srijeet's own explanation.
4. Carried: D-019, second-mirror check, rotate the pasted Kaggle token; EMAIL-002 follow-up after 1-2 weeks if no reply.

## Kaggle jobs (name, status, where outputs go)
- Sealed images live in: kernel outputs `lenser-p4-ladder-v1-gen-a`, `-gen-f6a`, `-gen-f6b`, `-gen-f5x` (attachable), and private zipped datasets `lenser-ladder-cosmos-z` (F4 x2, R4a, R4b) and `lenser-ladder-genb-z` (F5 0.025, 0.05). Never push new versions of those kernels. `-gen-b` (timed out) cannot be attached.
- `lenser-p4-ladder-v1-disjoint` v2: COMPLETE, committed. Nothing running. GPU quota reserved for the final training.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P4_prep_audit.md`: blockers F1-F3 fixed (D-063). Settled since: ladder cost (decided D-065), sealing and leakage (D-077), training config (D-076). Still UNCLEAR: fix settings U5/U6, Srijeet's explanations. D-064 to D-077 not yet independently re-audited.
- `make test`: 441 passed, 1 skipped on a clean tree.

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
