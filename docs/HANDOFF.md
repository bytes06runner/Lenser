# HANDOFF
Updated: 2026-12-12 22:58 IST | Account: A | Phase: P6 Stage 3 development | Last commit: see `git log -1`

## Done this session
- Located the moved checkout at `~/Desktop/projects/Lenser` and repaired its editable Python install.
- Checked the Kaggle teacher, bank, and student runs. Recovered the original small and medium pilot checkpoints.
  They are partial development runs. The standalone large-bank run was cancelled.
- Reviewed the code, statistical design, lensing physics and current DeepLense work independently. Findings are
  in `docs/audits/P6_stage3_development_review.md` and the development section of `docs/research/P6_stage3_plan.md`.
- Repaired the CUDA checkpoint restore, verified bank and model identities, and prepared a bounded two-GPU
  recovery check. Pinned code is `f9939cc`. The private original-checkpoint dataset is ready and the Kaggle
  source bundle contains the pin.

## In progress (exact files/functions, what is half-finished)
- `srijeetbanerjee/lenser-p6-s3-m7-resume-check` version 1 was submitted with a half-hour Kaggle cap.
  The success condition is the verified finite-update marker and worker return code for both pilots.
- The targeted real-source teacher calibration recheck is complete in `results/p6/s3_teacher_recheck_v1.json`.
  The fitted-temperature point estimate missed the historical ECE screen. Its uncertainty bound is wide. The
  original GPU checkpoint safety check remains development work, and the teacher is held from confirmation.
- The matched teacher-on/off development pair was submitted to Kaggle. It starts from scratch and can run
  independently of the checkpoint recovery test. Its config preserves the prior and shares the same shortened
  schedule and validation set across both arms. It changes only the teacher contribution.
- The v3 preregistration, sealed ladder and freeze are pending. No v3 evaluation has started.

## Next 3 steps (concrete commands)
1. Check the recovery session with `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-resume-check`.
   Read its logs when terminal. Verify both checkpoint cursors advance and both workers pass before considering
   the capped continuations in `kaggle/jobs/p6_s3_m7_pilot5k` and `kaggle/jobs/p6_s3_m7_pilot15k`.
2. Check `srijeetbanerjee/lenser-p6-s3-m7-teacher-compare` on Kaggle. Require both complete results files at
   the configured step count. Compare scores on the common development validation set and then compare M7, M0
   and M5 on matched development scenes with nuisance-only controls. Decide bank size before scaling.
3. Finalise and review the fresh v3 comparison. Seal the ladder, tag its preregistration and freeze models in
   order, then evaluate once. Carry the audited stage-one and stage-two results forward to the paper.

## Open questions for Srijeet
- D-163 records the approved GPU use and the scientific decisions still gated by evidence. No action is needed
  for the recovery check.

## Kaggle jobs (name, status, where outputs go)
- Bank shards and teacher complete.
- Original small and medium pilots completed their allotted sessions with checkpoint-only output. The private
  backup is `srijeetbanerjee/lenser-s3-m7-pilot-checkpoints-v1`. The standalone large pilot was cancelled.
- `lenser-p6-s3-m7-resume-check` v1 submitted. Complete and inspect before scheduling full training.
- `lenser-p6-s3-m7-teacher-compare` v1 submitted, pinned at `c9b89f4`. Both Stage 3 jobs were queued at
  the last check. No full candidate training is queued. Later candidate pairs have historical pins and need
  a science and input review before reuse.

## Verification status (last audit file, PASS/FAIL items outstanding)
- Stage 2 remains audited under `docs/audits/P6_recheck.md`.
- Stage 3 development review is in `docs/audits/P6_stage3_development_review.md`. The real-source recheck is complete. The teacher
  inclusion decision, bank-size choice and v3 confirmation remain open.

## Risks / things the next session must not forget
- Push only to `bytes06runner/Lenser` with the repo's existing author identity. Leave the untracked `AGENTS.md`
  alone. Never move existing preregistration or freeze tags.
- Treat v1 and v2 results used for design as development evidence for Stage 3. Preserve the audited claims and
  existing results. Evaluate fresh v3 data under its own ordered preregistration and model freeze.
- Keep substantive local work under the Mac limits. Results must come from a clean checkout. The GPU job is
  remote and its runtime is independent of Mac sleep.

## Resume commands
```
cd ~/Desktop/projects/Lenser
git status --short --branch
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-resume-check
uvx --with six kaggle kernels logs srijeetbanerjee/lenser-p6-s3-m7-resume-check
```
