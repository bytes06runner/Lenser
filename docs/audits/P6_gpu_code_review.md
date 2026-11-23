# P6 GPU code review (fixes 3 and 4), 2026-11-23, before any GPU run

Independent reviewer (a sub-agent given only the repository, the staged changes and the registered specification);
it edited nothing. Scope: `src/lenser/dann.py`, the `prepare_sim` extensions in `src/lenser/baselines.py`, the
fix-3/fix-4 configs, jobs, launchers and tests, D-120. Tests re-run by the reviewer: test_dann, test_p6_fix3,
test_p6_jobs, test_p3, test_repo_hygiene (all pass); the new hash precheck also passes on the unchanged final config.

| Item | Finding | Result | Action |
|---|---|---|---|
| DANN maths | gradient reversal only on the domain path, Ganin lambda with p = step/total, CE on source rows + BCE on all, head 512-1024-1024-1 in the model's AdamW groups, per-step warm-up/cosine identical to `train_model`, AMP, symmetries, mixed-batch batch norm, kept epoch among epochs 24-49 | PASS | none |
| Target handling | labels never read; selection by position; file SHA-256 and hash list checked | PASS | none |
| Leakage checks | `aug_train_vs_aug_val` and `dann_target_vs_val` are real checks in the same hash space | PASS | none |
| Fix 3 data | augmented first images reproduce the record; final config unchanged | PASS | none |
| Resume, launchers | stamps, restore, guards, pins, metadata | PASS | none |
| S1 time guard | a chunk could start too late to finish inside Kaggle's 12 h | should-fix | fixed: `time_left_for_chunk` (longest finished chunk x 1.1); projected time per seed logged after epoch 0 |
| S2 launcher test | fix 4's pinned commit must hold the render record | should-fix | fixed in `tests/test_p6_jobs.py` |
| N1 | autograd Function re-defined every step | nit | fixed: defined once |
| N2 | a partial last target batch is dropped before reshuffling | nit | stated in D-120 and in the code |
| N3 | torch imported before the render workers fork | nit | fixed: imported after `prepare_sim` |
| N4 | `timm` missing from the DANN provenance packages | nit | fixed |
| N5 | precheck message misleading if the config's split size differs from the record | nit | fixed: explicit check |
| N6 | peak RAM about 22 GB of 30 GB (full float32 copy for mean/std) | nit | accepted: same pattern as the final run |
| N7 | DANN chunk names `dann_resnet18_pt__s*` | nit | noted for the freeze and evaluation code |
