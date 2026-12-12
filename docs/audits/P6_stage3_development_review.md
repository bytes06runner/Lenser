# P6 Stage 3 development review

Date: 2026-12-12. Scope: the M7 teacher and student pilots, training inputs, CUDA recovery and the proposed
comparison. The v3 confirmation experiment remains pending.

| Check | Evidence | Review | Disposition |
|---|---|---|---|
| Earlier benchmark conclusions | `docs/audits/P5_recheck.md`, `docs/audits/P6_recheck.md`, `docs/claims.md` | PASS for the claims with their recorded scope | Retain the earlier conclusions. |
| Recovered Kaggle pilot files | `data/manifests/s3_m7_bank_inputs_v1.json`, original Kaggle checkpoint outputs | PASS for matching bytes and identity on the CPU | Both runs are partial. Their training histories are development evidence. |
| CUDA restore | `scripts/s3_train.py`, `tests/test_s3_train_script.py`, `kaggle/jobs/p6_s3_m7_resume_check` | FAIL at the historical pin. The repaired path passed focused CPU checks. | Run the bounded two-GPU restore check and verify both workers' success markers. |
| Stage 3 train and validation inputs | `configs/p6_s3_bank_v2.yaml`, `results/p6/s3_sources_train_v1.json`, `results/p6/s3_sources_val_v1.json` | PASS for distinct seed splits and the independent ID and exact stamp overlap check. | Require the committed bank content digests at launch. |
| Teacher calibration gate | `results/kaggle/p6_s3_m7_teacher/v1/s3train/teacher_s0/results.json`, historical teacher fitting code | FAIL for an independent scoring claim. The even/odd rows share lenses and sources and contributed to checkpoint selection. | The targeted recheck excluded all selected lens and source IDs. Its fitted-temperature point estimate missed the screen and the interval was too wide to certify it. See `results/p6/s3_teacher_recheck_v1.json`. |
| Teacher posterior argument | `src/lenser/s3_train.py`, `src/lenser/s3_stream.py`, D-160 | FAIL as a guarantee. The teacher's base-grid samples need not retain all the information in the student's finer instrument views. Group-DRO weighting also changes the objective. | Describe distillation as an empirical training choice. Keep the data mixture, weighting and compute fixed for a teacher-on versus teacher-off control. |
| Bank-size choice | `configs/p6_s3_m7_v1.yaml`, the original development checkpoints | UNCLEAR. No pilot has a final memorisation diagnostic. | Obtain a fresh grouped comparison before selecting a bank size. |
| Physical scope | `docs/data_cards.md`, `docs/research/P6_stage3_plan.md` | The simulation checks support controlled perturbation tests. COSMOS images provide real source morphology. The morphology labels are assigned by simulation. | Interpret class accuracy on simulations. Assess detection under observation-like conditions with injection recovery and false alarms. |
| Candidate superiority on v3 | `docs/research/P6_stage3_plan.md` | PENDING. Stage 3 has no v3 pre-registration or frozen candidate set. | Lock the test design, comparison methods and success criteria before any v3 evaluation. |

The scientific and code reviews were independent. The code review was repeated after the restore and launch
guards changed. The new controls and evidence are recorded in D-163 and the development review section of
`docs/research/P6_stage3_plan.md`.
