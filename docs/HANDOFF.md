# HANDOFF
Updated: 2026-11-21 11:21 IST | Account: A | Phase: P4: every pre-tag item done or in progress; only Srijeet's explanations and explicit yes remain for prereg-v1 | Last commit: see `git log -1`

## Done this session (21 Nov; Srijeet: heavy work on Kaggle CPU, light work on the Mac, GPU from 22 Nov)
- **Three independent checks, all fixed:** code QA (`docs/audits/QA_2026-11-21_code.md` -> D-082), pre-tag re-audit (`docs/audits/P4_prep_reaudit.md`, "yes after fixes" -> D-084), research pass (`docs/research/P4_pretag_research_2026-11-21.md` -> D-083). A focused re-check of D-080 to D-084 was started (`docs/audits/P4_pretag_recheck_2026-11-21.md`; see In progress).
- **P-6 added to the confirmatory family (D-083), family now 19 tests** (`configs/prereg_family_v1.yaml`, `results/p4/family_v2.json`): on F3-large the prior-aware S/N predicts the ensemble's errors better than its own confidence. This makes the paper's title question confirmatory. No overlap with the novelty claim found; closest work is an unpublished detector stress test (not citable).
- **Pre-registration text completed:** yardstick vs literature detection statistics, S/N as a noise-free upper bound, secondary families S1-S5, P-3 row set and missing-value rule, secondary metrics (failure-detection AUROC, smooth ECE).
- **Evaluation path hardened (D-082):** sealed reads require the opened seal and re-hash every file; every array carries lens ids; `evaluate.information_vectors` builds the per-row information values (R0 reuse only for byte-identical sealed files).
- **Tag guard (D-084 M2):** the sealed-set information configs refuse to run before `prereg-v1`.
- **P6 fix settings complete (D-084 L3):** `configs/p6_fixes_v1.yaml` + test.
- **Final training ready (D-080, D-081):** Kaggle reproduces the training images (render probe on Kaggle CPU, all 600 probed images match); four GPU sessions + one CPU assembly job in `kaggle/jobs/p4_final_v1*` (README there), pinned to the probe's package versions; launchers refuse without the tag.
- `make test`: 466 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
1. **Second copy of the sealed sets (D-084 M3):** `scripts/p4_fetch_sealed_copies.sh` downloads the Kaggle-held sets (gen-a, gen-f6a, gen-f6b, gen-f5x kernel outputs; genb-z dataset) into `data/cache/sealed_copies/` (gitignored). It is resumable (re-run the script; finished sources have a `.done` file). When all are down, on a CLEAN tree:
   `.venv/bin/python scripts/p4_sealed_copies.py configs/p4_ladder_v1.yaml results/p4/sealed_copies_v1.json --sources data/cache/sealed_copies --install`
   then commit the results file. It must print ALL LOCAL VERIFIED (the four real-galaxy rungs are already local).
2. **Literature search v6 (D-083):** `configs/p1_lit_search_v6.yaml` is committed; arXiv's API returned HTTP 429 all day. On a CLEAN tree run `.venv/bin/python scripts/lit_search.py configs/p1_lit_search_v6.yaml results/p1/lit_search_v6.json`, then apply the held-back screening amendment (eleven papers + 2004.01188, text in D-083; a copy was kept outside the repo, re-create it from D-083 if lost), switch `scripts/make_bib.py`, `scripts/p1_report.py`, `tests/test_p1_docs.py`, `tests/test_p1_scripts.py`, `Makefile` from v5 to v6, regenerate (`scripts/make_bib.py`, `scripts/p1_report.py`), `make verify-bib-online`, commit.
3. **Focused re-check** of D-080 to D-084 (`docs/audits/P4_pretag_recheck_2026-11-21.md`): fix any FAIL before the tag.

## Next 3 steps (concrete commands)
1. Finish items 1-3 above (all before the tag).
2. **Srijeet:** write the `_to fill_` explanations in `docs/decisions.md` (at least the decisions that shape the confirmatory plan: D-052, D-053, D-076, D-078, D-083, D-084), remove the draft banner of `docs/preregistration.md`, give an explicit yes. Then: `git tag prereg-v1 && git push origin prereg-v1`.
3. **After the tag:**
   - GPU (rule 9 estimate: about 22.75 T4 GPU-hours, `results/p4/gpu_estimate_v1.json`; needs Srijeet's approval): follow `kaggle/jobs/p4_final_v1/README.md` (same PINNED_COMMIT in all five launchers, bundle WITH the tag: `git bundle create <dir>/lenser.bundle main prereg-v1`, push s1+s2, then s3+s4, then the CPU assembly job), then `models/FROZEN_MANIFEST.json`, tag `models-frozen-v1`.
   - Information runs on the sealed sets (`configs/p4_info_sealed_v1_{a1,a2,b,c,d,e}.yaml`; guarded by the tag): D-074 found Kaggle CPU about 9 times slower per worker than the Mac for this code (planning estimate, not a committed result), and part c needs the local COSMOS files. Plan: a1, a2, b on Kaggle CPU (one job per config, split by rung if a session would exceed 12 h; first measure seconds per image with a 20-image smoke), c, d, e on the Mac overnight at 4 workers with `caffeinate -i`. Commit each result.
   - Then write the evaluation script (P5) using `open_sealed_set`, `load_sealed_rung(..., opened)`, `rows_from_rung`, `information_vectors`, `run_family` (no `allow_fewer_resamples`).

## Open questions for Srijeet
1. Explicit yes for `prereg-v1` (never created without it) after your explanations.
2. GPU approval for the final training (about 22.75 T4 GPU-hours) after the tag.
3. P-6 and D-083/D-084 were decided under your instruction to take the best decisions; overturn anything before the tag if you disagree.
4. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat; EMAIL-002 follow-up if no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-render-probe-v1` (CPU): COMPLETE, result committed (`results/p4/render_probe_kaggle_cpu_v1.json`).
- Sealed images: kernel outputs `lenser-p4-ladder-v1-gen-a`, `-gen-f6a`, `-gen-f6b`, `-gen-f5x`, datasets `lenser-ladder-cosmos-z`, `lenser-ladder-genb-z`. Never push new versions of those kernels. Second copy on the Mac in progress (above).
- `lenser-p4-final-v1-*`: prepared, NOT pushed (after the tag).
- Code bundle `srijeetbanerjee/lenser-src`: main at 2902cf6 (refresh before any new job; for training, WITH the tag).

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/QA_2026-11-21_code.md`: Q1-Q9 fixed (D-082); Q10 accepted.
- `docs/audits/P4_prep_reaudit.md`: M1-M3 and L3-L8 fixed or in progress (D-084); L1/L2 become checks in the P6 jobs (listed in `configs/p6_fixes_v1.yaml`); L9 (pass `binning="equal_mass"` and the frozen threshold in P5 code) and L10 carried to P5.
- Focused re-check of D-080 to D-084: running at handoff (see In progress).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; the tag only with Srijeet's explicit yes. The information runs on sealed lenses are confirmatory inputs (code now refuses them before the tag).
- Results scripts refuse a dirty tree: commit before running anything that writes a results file.
- Kaggle: pin every stamped package version; resume only from zipped datasets; a timed-out kernel cannot be attached; at most 2 GPU sessions at once.
- Heavy CPU work: Kaggle CPU, or the Mac at most 4 workers with `caffeinate -i` and on power.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
./scripts/p4_fetch_sealed_copies.sh    # resumable second-copy download (if not finished)
```
