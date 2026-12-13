# HANDOFF
Updated: 2026-12-13 10:06 IST | Account: A | Phase: P6 Stage 3 development | Last commit: see `git log -1`

## Done this session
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
- Prepared and independently reviewed a matched teacher-off bank-size pilot. The smaller and larger banks
  run under the same configuration as the completed middle-size teacher-off arm.

## In progress
- `srijeetbanerjee/lenser-p6-s3-m7-bank-compare` v1 submitted and Kaggle reported it running.
  Require both workers to return code zero and both result histories to reach the configured step.
- Full candidate training, the v3 preregistration and model freeze remain pending.

## Next steps
1. Check the bank-size job with
   `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-bank-compare`.
   After completion, check logs and both result files. Compare the three bank sizes for memorisation and
   worst-group Brier on their shared development settings. Retain the short schedule and one-seed limitation.
2. Compare the bank-size candidates at matched sensitivity and measure the response to changes in blur
   or noise on the same scene. The existing sensitivity curves provide a development reference.
3. Finalise and review the fresh v3 comparison. Seal the ladder, tag its preregistration and freeze models in
   order, then evaluate once. Carry the audited stage-one and stage-two results forward to the paper.

## Open questions for Srijeet
- No action is needed for the current Kaggle run. The bank-size and candidate decisions depend on the
  follow-up evidence.

## Kaggle jobs
- Bank shards and teacher complete.
- Original long small and medium pilots reached their time caps. Their four-update recovery check passed.
  The standalone large long pilot was cancelled.
- `lenser-p6-s3-m7-teacher-compare` and `lenser-p6-s3-m7-resume-check` v1 complete and audited.
- `lenser-p6-s3-m7-bank-compare` v1 running, pinned at `c9b89f4`. Later candidate pairs have historical
  teacher settings and need review before reuse.

## Verification status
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
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-bank-compare
uvx --with six kaggle kernels logs srijeetbanerjee/lenser-p6-s3-m7-bank-compare
```
