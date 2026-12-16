# HANDOFF
Updated: 2026-12-16 21:48 IST | Account: A | Phase: P6 Stage 3 development | Last commit: see `git log -1`

## Done this session
- D-182 through D-187 implemented and checked the angular review pilot, classification
  readouts, source-light fit and paired detector control. See `docs/research/P6_source_light.md`.
  The fits are useful on these simulations. Recall and probability screens failed.
  Keep all results exploratory. No new model freeze. No GPU job launched.
- Roman background comparison functions tested. Archive product metadata checked.
  The arc itself is unlocated in sky coordinates. No science pixels retrieved.

### Earlier work
- The two-GPU checkpoint restore passed. Both original pilot checkpoints advanced through the finite-update
  check. Verified Kaggle artifacts are described in `results/kaggle/p6_s3_m7_resume_check/v1/verification.json`.
- Both teacher-on and teacher-off arms finished the matched short schedule. Teacher-off had lower worst-group
  Brier at all matched validation checkpoints. The two selected checkpoints tied on overall validation
  accuracy. The teacher-on final step and the selected checkpoint on clean images scored higher in accuracy.
- Verified both students and the seed-zero M0 and M5 baselines on matched shifted development triplets.
  Teacher-off improved probability quality relative to the other models and still had a high false-positive
  rate on smooth images. These renders exclude the original teacher/student checkpoint selection lenses and
  student memorisation scoring lenses. They reuse lens IDs from the separate teacher calibration recheck.
  See `results/p6/s3_compare_development_v1.json` and D-165. The v2 result also compares empirical false
  alarms at a common minimum injection recovery and shows weak discrimination for both student arms.
- Both bank workers completed their schedules. All matched banks missed the sizing screen. The middle
  arm reproduced its prior scores on the same scenes. See D-166 and `results/p6/s3_bank_development_v1.json`.

- D-167 finished and passed paired checks. See `results/p6/s3_familiarity_review_v1.json`.
- D-168 examined bias and physical drivers of false alarms. See `results/p6/s3_signal_v1.json`
  and the smooth-only development checks. Radius, ellipticity and shear each triggered alarms.

- D-169 completed on Kaggle. Both workers finished the matched schedules. Retrieved and verified
  both selected and final checkpoints. The original local watcher ended while the job was queued.
  The direct version check and downloads recovered the completed work without relaunching training.
- D-170 through D-172 include the threshold holdout, equal-step replay and paired response check.
  No matched-recovery improvement was established. The simultaneous control remains the reference.

- D-173 through D-175 checked independent noise, linear refits and direct subpixel ray shooting.
- D-176 through D-178 checked residual strength, pooled features and joint source contrasts.
  No model advanced. Comparisons remain exploratory. See the decision log and learning note.

- D-179 GPU training, D-180 annular probe and D-181 score comparisons finished.
  See `docs/research/P6_spatial_comparison.md` and the decision log. No candidate advanced.
  Private Kaggle outputs are in `data/cache/s3_runs_20261215/spatial-v1`.

## In progress
- Stage 3 development. No pending Kaggle job from this comparison. Keep v3 sealed.

## Next 3 steps
- Check fit-grid convergence and match detector component sizes before testing source
  light on an independent counterimage. Keep line-of-sight controls separate.
- For Roman, locate the annotated arc, verify the calibrated footprint and obtain
  specific download approval before measuring blank-sky statistics.
- For any encoder update resolve training-bank familiarity, retain a frozen control
  and screen recovery, probability quality and class recall before scaling.

## Open questions for Srijeet
- None for development diagnostics.

## Kaggle jobs
- `lenser-p6-s3-spatial` v1 complete and audited. All heads and validation files verified.
- `lenser-p6-s3-m7-lens-groups` v1 complete and audited. See D-171.
- Bank shards and teacher complete.
- Original long small and medium pilots reached their time caps. Their four-update recovery check passed.
  The standalone large long pilot was cancelled.
- `lenser-p6-s3-m7-teacher-compare` and `lenser-p6-s3-m7-resume-check` v1 complete and audited.
- `lenser-p6-s3-m7-bank-compare` v1 complete, pinned at `c9b89f4`. Later candidate pairs have historical
  teacher settings and need review before reuse.

## Verification status
- D-182, D-184 and D-185 received independent numerical checks. D-187 reuses
  D-185 and has no clear geometry advantage. The paired interval is in the public replay.
- D-179 to D-181 independently reviewed. The nonlinear score rules missed clean retention.
  The location-guided correction worsened varied-lens AUC. Keep the original student.
- Independent review checked D-173 through D-178, including the clustered contrast and the
  conditioning hooks. No blocking issue. Intervals are conditional development evidence.
  The original validation bank contributed to checkpoint selection.
- Stage 2 remains audited under `docs/audits/P6_recheck.md`.
- Stage 3 development review is in `docs/audits/P6_stage3_development_review.md`. D-165 records the
  independently checked teacher comparison, validation reuse, bank pilot, and remaining questions.

## Risks / things the next session must not forget
- Push only to `bytes06runner/Lenser` with the repo's existing author identity. Leave the untracked `AGENTS.md`
  alone. Never move existing preregistration or freeze tags.
- Treat v1 and v2 results used for design as development evidence for Stage 3. Preserve the audited claims and
  existing results. Evaluate fresh v3 data only under its own preregistration and model freeze.
- Check both workers on a dual Kaggle run. A completed Kaggle status can include a worker that hit its cap
  and saved an unfinished checkpoint.

## Resume commands
```
cd ~/Desktop/projects/Lenser
git status --short --branch
.venv/bin/python scripts/s3_review_replay.py
.venv/bin/python -m pytest -q tests/test_s3_hst*.py tests/test_s3_source_light.py tests/test_roman_background.py tests/test_s3_review_replay.py
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-spatial
.venv/bin/python -m pytest -q tests/test_s3_lens_eval.py tests/test_s3_operating_point.py tests/test_s3_final_step.py tests/test_s3_pair_response.py
.venv/bin/python -m pytest -q tests/test_s3_noise*.py tests/test_s3_ray_check.py tests/test_s3_template_distance.py tests/test_s3_multiscale.py tests/test_s3_strength_contrast.py
.venv/bin/python -m pytest -q tests/test_s3_spatial*.py tests/test_s3_annular.py tests/test_s3_score_rules.py
```
