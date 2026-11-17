# HANDOFF
Updated: 2026-11-18 00:05 IST | Account: B | Phase: P4: sealed ladder 18 of 21 rungs sealed; last 3 rungs running on Kaggle CPU (split jobs, D-071) | Last commit: see `git log -1` (handoff commit follows the pin of the D-071 jobs, `31696bf`)

## Done this session (17 Nov, afternoon to midnight; standing permission: Mac at moderate load, Kaggle CPU allowed, no emails)
- **Sealed rungs:** 18 of 21 committed (`data/sealed/p4_ladder_v1__*/SEAL.json` + `results/p4/ladder/`): group A (12, D-066), the 4 real-galaxy rungs from the Mac (D-064), and F5_pyhalo_0.025 / 0.05 from group B (D-071).
- **Line-of-sight subset decided** by Srijeet: 250 per class, M = 128 on F6/R4b (D-065).
- **Full-strength F6 design run** committed (`results/p4/p4_design_los_v2_full.json`, D-070): both classes pass the D-058 check; M = 128 kept as pre-stated.
- **Kaggle resume fixed** (D-069): a kernel's own output is not restored; finished blocks go in a ZIPPED dataset (folder uploads are flattened).
- **Literature v5** (D-067, 108 verified entries) and the real-data plan (D-068: HST SLACS/BELLS/BELLS GALLERY, Euclid Q1, exploratory only).
- `docs/learning/project_primer.md`: the whole project in plain words for Srijeet (no numbers).

## In progress (exact files/functions, what is half-finished)
- **Kaggle CPU, pushed about 23:55 IST 17 Nov** (pinned `7982844`; render code identical to `400fb19`, so block stamps match):
  - `lenser-p4-ladder-v1-gen-f6a` (F6_los_0.5, generate + seal, about 5 h) and `lenser-p4-ladder-v1-gen-f6b` (F6_los_1, about 7 h).
  - `lenser-p4-ladder-v1-f5x-part1` / `part2`: the ten slow cdm blocks of F5_pyhalo_0.1, five each (`kaggle/jobs/p4_ladder_v1_rungs/blocks.py`, about 7 h). No results, no seal.
- **After the two F5 parts finish:** download their `sealed/p4_ladder_v1__F5_pyhalo_0.1/` (images + block json, about 120 MB), zip the folder, create the private dataset `srijeetbanerjee/lenser-f5x-blocks-z` (zip upload, D-069), then push `kaggle/jobs/p4_ladder_v1_gen_f5x` (restores them, renders the cheap blocks, writes results, seals; under 1 h).

## Next 3 steps (concrete commands)
1. When each job completes: `uvx --with six kaggle kernels output srijeetbanerjee/<kernel> -p <dir> --file-pattern '(SEAL|block_.*|p4_ladder_v1__.*)\.json$'`; check each seal against its clean results file (as in D-066/D-071); copy `SEAL.json` to `data/sealed/<set>/` and the results file to `results/p4/ladder/`; `make test`; commit.
2. Leakage check where the images are: a small Kaggle CPU job running `p4_ladder.py disjoint configs/p4_ladder_v1.yaml --train-hashes results/p4/final_data_hashes_v1.json --out results/p4/disjoint_v1.json` with all ladder kernel outputs attached; commit the result.
3. Write the sealed-set information configs (D-065: 250 per class, M = 128 on F6/R4b), the final-model training config and the P6 fix-data settings; re-audit; then ask Srijeet for the explicit yes for `prereg-v1`.

## Open questions for Srijeet
1. Decisions D-052 to D-071 were taken under the delegation of 2026-11-16 and can be overturned before the tag.
2. Carried: D-019, second-mirror check, rotate the pasted Kaggle token; EMAIL-002 follow-up after 1-2 weeks if no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-ladder-v1-gen-f6a`, `-gen-f6b`, `-f5x-part1`, `-f5x-part2`: RUNNING (CPU) -> `data/sealed/` + `results/p4/ladder/` (parts: blocks only, for `gen-f5x`).
- `lenser-p4-ladder-v1-gen-f5x`: NOT YET PUSHED (needs the parts' blocks as a zipped dataset).
- `lenser-p4-ladder-v1-gen-a`: COMPLETE, committed. `-gen-b`: stopped at the 12-hour limit after 2 rungs, committed. Their outputs hold the sealed images: never push a new version of these two kernels (it would replace the output).
- `lenser-p4-design-los-v2-full`: COMPLETE, committed. GPU quota reserved for training.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P4_prep_audit.md`: blockers F1-F3 fixed (D-063); UNCLEAR items remain until the training config, fix-data settings and the sealed-set information configs exist. D-064 to D-071 are not yet independently re-audited.
- `make test`: 430 passed, 1 skipped on a clean tree.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; do NOT create the tag without Srijeet's explicit yes.
- Sealed images live only in Kaggle kernel outputs (gen-a, gen-b, the D-071 kernels) and on the Mac for the 4 real-galaxy rungs; never re-push those kernels.
- Do not change `src/lenser` or `scripts/p4_ladder.py` until every rung is sealed: the block stamps carry the render-code fingerprint.
- Heavy CPU work: Kaggle CPU or the Mac at moderate load (at most 4 of 10 cores); Kaggle GPU only for training.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
for k in gen-f6a gen-f6b f5x-part1 f5x-part2; do uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-ladder-v1-$k; done
```
