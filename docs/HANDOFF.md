# HANDOFF
Updated: 2026-11-15 16:17 IST | Account: B | Phase: P2 (deliverables done and audited; gate reading awaits Srijeet) | Last commit: d6f6347 (handoff commit follows)

## Done this session
- Morning: research pass, `docs/research/P2_findings.md`, source check (`results/p2/source_check.json`), evidence page `docs/generated/P2_evidence.md`, notebook, maths primer (see previous log entry).
- Srijeet chose **own simulator + one Kaggle copy** (D-024).
- **Simulator** `src/lenser/sim/deeplense_like.py`: seeded DeepLenseSim Model I re-implementation, with every constant and quirk as a switch, per-ingredient random streams (paired images), and presets `deeplensesim_model_I` and `model_I_corrected`. `scripts/p2_generate.py` writes shards, `params.jsonl`, file hashes and a disjointness check. Timing run `results/p2/generate_timing_v1.json` (E6).
- **Kaggle copy** `lumijek/deeplense` downloaded to `data/raw/kaggle_lumijek_deeplense/` (gitignored; archive and 37,500 files on this Mac only). Inventoried by `scripts/p2_inventory.py` (`python -I`, no pickle): `results/p2/inventory_kaggle_lumijek_deeplense.json`, per-file manifest `data/manifests/kaggle_lumijek_deeplense.sha256` (E7).
- **Split registry** `configs/split_registry.yaml` (append-only), enforced by `p2_generate.py`; no-overwrite guards on all P2 scripts; golden-value tripwire test.
- **Verification:** audit `docs/audits/P2_audit.md` (3 FAILs, now fixed: D-026); focused re-check `docs/audits/P2_recheck.md` (18/19 PASS; the FAIL was this stale HANDOFF); re-check defects D1-D8 fixed afterwards (D-027, tests, not re-audited).
- Docs: data cards (simulator, Kaggle copy, Model I-IV), claims C007-C010, D-019..D-027, `docs/learning/P2_simulator_walkthrough.md`, P2 glossary terms.

## In progress (exact files/functions, what is half-finished)
- Nothing half-written. P2 closes when Srijeet confirms the gate reading (D-024 / audit F1).

## Next 3 steps (concrete commands)
1. Srijeet: read `docs/audits/P2_audit.md` (verdict), `docs/learning/P2_explained.md`, `docs/learning/P2_simulator_walkthrough.md`; decide the P2 gate reading and confirm D-019; fill the "Srijeet's explanation" fields you can.
2. On P3 approval: register the P3 training/val splits in `configs/split_registry.yaml`, write `configs/p3_*` (generation inside the Kaggle job, ResNet-18 + small ViT), and estimate GPU hours before any run (rule 9). Kaggle needs the `GITHUB_TOKEN` secret (open question 3).
3. P3 comparison on the Kaggle copy: train/evaluate on `data/raw/kaggle_lumijek_deeplense/extracted/dataset` (re-download with the command in `configs/p2_inventory_kaggle_lumijek.yaml` on a new machine, and check against the manifest).

## Open questions for Srijeet
1. P2 gate: accept *simulator config + generator checksums + Kaggle-copy manifest + Model I-III documented unavailable*? Or require the P3 training-set config and checksums first?
2. D-019: was the 2026-11-15 chat instruction your approval of P1?
3. Kaggle `GITHUB_TOKEN` secret (read-only fine-grained token) for jobs on the private repo?
4. OK to download a few files (about 1 MB) from the second mirror `dmitriizagorulia/gsoc-deeplense-common` to compare with our manifest?
5. EMAIL-001 / EMAIL-002 timing; ADS token; LaTeX before P7 (carried).

## Kaggle jobs (name, status, where outputs go)
- None run. Kaggle CLI works locally via `uvx --with six kaggle` (credentials in `~/.kaggle`, never in the repo). Full simulated sets (several GB) will be generated inside the P3 Kaggle job from a committed config, not uploaded.

## Verification status (last audit file, PASS/FAIL items outstanding)
- P2: `docs/audits/P2_audit.md` (45 PASS / 3 FAIL / 10 UNCLEAR at `4243140`); FAILs fixed (D-026); `docs/audits/P2_recheck.md` (18/19 PASS at `03b6354`; the remaining FAIL is fixed by this handoff). D-027 fixes are covered by tests and not yet re-audited; the P4 audit must re-check the registry.
- `make test`: 197 passed, 1 skipped. `make clean-clone-test` at `d6f6347`: 188 passed, 10 skipped (the sim-extra tests skip without lenstronomy; the network test skips).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Every new generation run must first append its `(base_seed, split_id)` to `configs/split_registry.yaml` (never edit old entries). Pair shift rungs only with **test** splits.
- The P2 scripts refuse existing results paths: a re-run needs a new config and a new results file. The Makefile targets point at the committed paths, so they will refuse by design.
- `tests/test_sim.py::test_golden_values_tripwire` fails if lenstronomy or numpy changes the images: a new decision entry is needed, never a silent update.
- The Kaggle copy has unverified provenance and unknown licence: comparison use only, not redistributed, never sealed.
- H1-H5 are hypotheses (H5 is currently unsupported); do not state them as results.
- Do not copy code from ML4SCI/DeepLense (no licence). PyYAML: write `1.0e+12`, not `1.0e12`.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim]"
make test
make clean-clone-test
.venv/bin/python scripts/p2_report.py --check
```
