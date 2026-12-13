# HANDOFF
Updated: 2026-12-13 17:51 IST | Account: A | Phase: P6 Stage 3 development | Last commit: see `git log -1`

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
- Both bank workers completed their schedules. All matched banks missed the sizing screen. The middle
  arm reproduced its prior scores on the same scenes. See D-166 and `results/p6/s3_bank_development_v1.json`.

- D-167 finished and passed paired checks. See `results/p6/s3_familiarity_review_v1.json`.
- D-168 examined bias and physical drivers of false alarms. See `results/p6/s3_signal_v1.json`
  and the smooth-only development checks. Radius, ellipticity and shear each triggered alarms.

- D-169 submitted. Fresh paints were rendered before receiving any comparison results.

## In progress
- The private Kaggle job `lenser-p6-s3-m7-lens-groups` runs the control and intervention on separate
  GPUs. Monitor both returns, then audit the original training records and model digests.

## Next 3 steps
- Fetch both records and selected weights once complete. Check for time-limited exits and missing steps.
- Compare on fixed development scenes with `scripts/s3_lens_eval.py`. Keep raw records and scores.
- Review the paired contrasts, original sizing screen, clean performance and injection recoveries
  before any further training. Preserve the v3 seal.

## Open questions for Srijeet
- None for development diagnostics.

## Kaggle jobs
- Bank shards and teacher complete.
- Original long small and medium pilots reached their time caps. Their four-update recovery check passed.
  The standalone large long pilot was cancelled.
- `lenser-p6-s3-m7-teacher-compare` and `lenser-p6-s3-m7-resume-check` v1 complete and audited.
- `lenser-p6-s3-m7-bank-compare` v1 complete, pinned at `c9b89f4`. Later candidate pairs have historical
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
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-lens-groups
uvx --with six kaggle kernels logs srijeetbanerjee/lenser-p6-s3-m7-lens-groups/1
```
