# Handoff log (append-only)

Never edit or delete an entry. Add new entries at the bottom.
Format: `## <YYYY-MM-DD HH:MM IST> | Account <A/B> | Phase <Px> | <commit>` then 2-5 bullets.

## 2026-11-15 12:28 IST | Account A | Phase P0 | 18355d6
- P0 scaffold built: discipline utilities, scripts, tests, CI, Kaggle template, rules and docs.
- Gate passed: `make clean-clone-test` 129 passed, 1 skipped (network test).
- Three independent audit rounds; all FAIL items fixed; round 3 PASS (`docs/audits/P0_audit.md`).
- Waiting for Srijeet: approval of P0, decision explanations in `docs/decisions.md`, Kaggle token question.

## 2026-11-15 14:59 IST | Account A | Phase P1 | d0d54c3
- P1 literature and novelty check done: scripted arXiv search, full-text and upstream scans, generated evidence page, generated and online-verified bibliography.
- Verdict: calibration + abstention of substructure classifiers across a realism ladder not found; gap open but narrow (`docs/novelty_check.md`).
- Independent P1 audit PASS; fixes via v2 configs; focused re-check's 3 low wording FAILs fixed.
- Waiting for Srijeet: P2 approval, EMAIL-001 timing, Kaggle token, optional ADS token.

## 2026-11-15 15:31 IST | Account B | Phase P2 | 7aa9bdd
- P2 started on Srijeet's instruction (D-019); wide research pass; upstream unchanged, novelty verdict unchanged.
- All official DeepLense Model I-III links dead; DeepLenseSim code differs from its READMEs (no noise in Models II/III, fixed lens shape and subhalo count, slope, Einstein-radius distances, Model IV source leakage); hypotheses H1-H4 for P4.
- Added source-check script/results, generated P2 evidence page, `sim` extra, 11-image lenstronomy notebook, maths primer, data cards, D-019..D-023, EMAIL-002/ISSUE-001 drafts.
- Waiting for Srijeet: D-021 data strategy (own simulator / Kaggle mirror / email), P2 gate amendment.

## 2026-11-15 16:17 IST | Account B | Phase P2 | d6f6347
- Srijeet chose own simulator + one Kaggle copy (D-024). Built the seeded `lenser.sim.deeplense_like` simulator, generator, split registry and timing run.
- Downloaded and inventoried the Kaggle copy `lumijek/deeplense`: 37,500 files, per-file SHA-256 manifest committed, no duplicates across splits.
- P2 audit (3 FAILs fixed, D-026) and focused re-check (18/19 PASS; registry defects fixed, D-027).
- Waiting for Srijeet: P2 gate reading, D-019, Kaggle token, second-mirror sample download.

## 2026-11-15 16:18 IST | Account B | Phase P2 | 1e457bc
- Srijeet closed P2 under the amended gate reading (D-028): simulator checksums + Kaggle-copy manifest + official Model I-IV documented unavailable.
- Waiting for Srijeet: P3 approval, D-019, Kaggle `GITHUB_TOKEN` secret, second-mirror sample download.

## 2026-11-15 19:33 IST | Account B | Phase P3 | b5cb51c
- P3 started on Srijeet's approval; standing approval for Kaggle GPU jobs (never Kaggle CPU) recorded in D-029.
- P3 code, configs with pre-stated tolerances, published numbers by script; Python 3.13 support for the Kaggle image (D-031).
- Kaggle smoke run passed on a T4; full baseline jobs pushed (Kaggle copy RUNNING, simulator QUEUED), pinned to 18ba9ca.

## 2026-11-16 00:45 IST | Account A | Phase P3 | 9042007
- Kaggle-copy v1 baselines committed: ResNet-18 outside its pre-stated tolerance (D-032); Srijeet chose a methods review then the v2 diagnostic (D-033).
- Review done (`docs/research/P3_methods_review.md`); recipe options, pretrained ResNet-18, candidate calibration/abstention/statistics library with tests; 15 method papers via the v3 search.
- v2 diagnostic job ready and pinned (`e98efc9`) but not pushed yet: Kaggle allows 2 GPU sessions; simulator job still running.

## 2026-11-16 00:55 IST | Account A | Phase P3 | a927a3b
- v2 diagnostic launched after Srijeet cancelled a duplicate simulator session; both Kaggle jobs RUNNING.
- Position and improvement plan written (`docs/research/P3_position_and_improvements.md`) and summarised in HANDOFF; upstream repos unchanged; no new overlapping paper found.

## 2026-11-16 01:10 IST | Account A | Phase P3 | 61cc4b4
- High-upside directions examined with Mac trials (exploratory): shortcut audit not supported on the Kaggle copy; oracle signal-to-noise per image looks promising and unprecedented in our search (D-034, proposed).
- Plan and claims C1-C4 written to HANDOFF; nothing claimed as a result.

## 2026-11-16 01:35 IST | Account A | Phase P3 | a95811f
- Srijeet accepted D-034 (physical information limit as centrepiece); D-035 records it.
- Oracle signal-to-noise implemented with tests and a registered pairing; results committed for the simulator test split (supports claim C1). C2-C4 remain.
- Both Kaggle jobs still running at handoff.

## 2026-11-16 00:58 IST | Account A | Phase P3 | 5ceed0d
- Correction: the three entries above dated 00:55, 01:10 and 01:35 IST were written with estimated times; they were made between about 00:45 and 00:58 IST on 2026-11-16.

## 2026-11-16 01:00 IST | Account A | Phase P3 | 4946fe0
- Master plan written (`docs/master_plan.md`): upgrades U1-U12, order of work, decisions needed. Srijeet: no deadline, strongest honest result.

## 2026-11-16 01:01 IST | Account A | Phase P3 | 1ae7e0f
- Srijeet put U3, U4, U7, U11 in scope (D-036). Both Kaggle jobs still running.

## 2026-11-16 02:52 IST | Account B | Phase P3/P3b/P4-draft | 28fb1ee
- Simulator baselines pulled and verified (ViT comparison outside tolerance, above); descriptive join shows the vortex shortcut pattern; predictions P-1..P-5 committed before any shifted evaluation.
- U3 information limit (linear + refit) done with results; U4 pyHalo, U5 instruments, U6 COSMOS sources built and tested; v4 literature search and positioning (D-037..D-042).
- P4 sample sizes by script; pre-registration DRAFT for Srijeet (no tag). Kaggle: v2 and pyHalo-information jobs running, design-severities job waiting for a slot.

## 2026-11-16 03:41 IST | Account B | Phase P3 (audited) / P3b / P4-draft | 8b01da5
- P3 complete: v2 diagnostic and simulator baselines verified; evidence page generated; gate verdict D-043 for Srijeet.
- Independent P3 audit (41/8/6); all defects fixed or recorded in D-044, incl. the pyHalo host-mass error (affected runs superseded, v2 re-queued).
- Added: COSMOS download and inventory, resampling to the R0 grid, per-class sample sizes, GPU estimate for the final run (about one week of quota).

## 2026-11-16 06:40 IST | Account B | Phase P3 (re-checked) / P3b | 0a6b553
- Two Kaggle runs crashed on a colossus cache race (fixed, D-045); design jobs consolidated.
- Focused re-check (24/2/3): D-044's pyHalo host fix was wrong (host is now the SIS M200 of each lens); resample margin, truncated matched twins, superseded-result labels, draft wording fixed (D-046).
- Kaggle: superseded pyHalo v2 and design v3 running; corrected pyHalo v3 and design v4 queued by a Mac loop.

## 2026-11-16 08:01 IST | Account B | Phase P3b / P4-design | 188a79c
- Corrected pyHalo run failed on Kaggle (astropy 7 vs 8); fixed by requiring astropy 8 and a version-safe helper, tested in a Kaggle-like environment (D-047). pyHalo v3 and design v4 now running.
- Design v3 committed: noise moves the information limit across 3, blur up to 0.2 arcsec barely does; lens diversity leaves the information unchanged.

## 2026-11-16 13:15 IST | Account B | Phase P3b / P4-design | 123bc15
- pyHalo CDM information on the full test split committed (Mac run, host = SIS M200): refit S/N below 3 for almost every image.
- Code review F1-F16 fixed and independently re-checked (one new bug found and fixed, D-050); calibration noise floor (D-049).
- Wider-blur design run (D-051) started on the Mac at 13:13; Kaggle GPU quota reserved for training.

## 2026-11-16 13:20 IST | Account B | Phase P4-design | d6e1f8f
- Wider-blur design v5 committed: smooth dose-response with PSF width; F1 rungs proposed as 0.2 / 0.45 / 0.6 arcsec. Nothing running locally.

## 2026-11-16 13:45 IST | Account B | Phase P4 | e6d64ac
- Pre-registration open items closed under Srijeet's delegation (D-052): fixed training budget, final severities, R4a/R4b, 16-test Holm family, controls; new prior-aware information limit specified.
- `docs/preregistration.md` rewritten as draft v2; `docs/P4_build_plan.md` (WP1-WP5) written for the coding session. No code in this step.

## 2026-11-16 14:40 IST | Account B | Phase P4 (coding) | 4a6d9bb
- WP1 (prior-aware information limit, linearity diagnostic) and WP4 (confirmatory statistics, lensing-blind floor) built with tests.
- Tests corrected the gap definition (predicted class, D-053); independent check found the P-3 bootstrap ignoring lens pairing across rungs, fixed with the other findings (D-054). 380 tests pass.
- Correction: the entry above is stamped 14:40 IST by mistake; it was written at 13:55 IST.

## 2026-11-16 16:15 IST | Account B | Phase P4 (coding) | 9bae9bb
- WP2 built: line-of-sight haloes for every class from their own stream; unknown line of sight counted in the prior-aware limit (a probe showed treating it as known made F6 look harmless); instrument rungs paired with R0.
- Independent check: no high finding; convergence rule for the line-of-sight samples fixed before running (D-056). pyHalo results reproduce to about 1e-8 relative (recorded).
- Design runs for F6 and R4 started on the Mac at 16:10 IST.

## 2026-11-17 12:10 IST | Account B | Phase P4 (coding, overnight) | pin of the ladder jobs
- Line-of-sight estimator corrected (t* inflation, cross-fit) after the first convergence rule failed honestly; F6 gate: vortex converged, cdm narrowly not -> M = 128 for sealed F6/R4b information runs.
- WP3 sealed ladder and WP5 confirmatory machinery built; each package independently checked and fixed (D-057 to D-061); flawed intermediate outputs discarded, never committed.
- Independent audit of the whole P4 preparation: three blockers fixed (D-063); one cost decision left for Srijeet.
- Sealed ladder generation started (Kaggle CPU groups A and B, real-galaxy rungs on the Mac); full-strength line-of-sight design resumed on Kaggle.

## 2026-11-18 00:05 IST | Account B | Phase P4 (sealed ladder) | after 31696bf
- Line-of-sight subset decided by Srijeet (250 per class, M = 128); full-strength F6 design run committed, both classes pass the corrected check (D-070).
- Kaggle self-resume restores nothing; resume from a zipped dataset instead (D-069). 18 of 21 rungs sealed and committed.
- Last 3 rungs split into four Kaggle CPU jobs that each fit one session (D-071), running; F5_pyhalo_0.1 needs one short sealing job after its two parts.

## 2026-11-18 11:30 IST | Account B | Phase P4 (pre-tag) | after 14ed314
- Sealed ladder complete (21/21) and leakage-checked on Kaggle: no sealed image equals a training or validation image (D-077).
- Information configs for the sealed sets (run after the tag) and the final-model training config with a hash-reproduction guard committed (D-074, D-076).
- Kaggle lessons recorded: pin stamped package versions (D-073), timed-out kernels cannot be attached (D-075).
- Correction: the entry above is stamped 11:30 IST by mistake; it was written at 09:46 IST.

## 2026-11-18 10:35 IST | Account B | Phase P4 (pre-tag) | after disjoint v2
- Fix settings 3-5 decided (D-078), coded with tests, their training-side images hashed (D-079).
- Leakage check v2 passed against the final and fix data. Only the independent re-audit is left before Srijeet's explanations and yes for prereg-v1.

## 2026-11-21 11:21 IST | Account A | Phase P4 (pre-tag) | after 522330c
- Code QA (D-082), re-audit (D-084) and research pass (D-083) done; all findings fixed or in progress. P-6 added: family now 19 tests.
- Final GPU training prepared and the Kaggle environment verified to reproduce the training data (D-080, D-081); nothing trained.
- Running at handoff: second copy of the sealed sets (download), literature search v6 (waiting for arXiv), focused re-check. Then Srijeet: explanations and yes for prereg-v1.

## 2026-11-21 16:45 IST | Account A | Phase P4 (tagged) | after 8777358
- Check of D-085 passed; its seven low items fixed (D-088). Second copy of the real-galaxy rungs verified; every sealed set now has two verified copies.
- Fresh-clone test and GitHub CI repaired (D-090; CI had failed since 15 Nov).
- prereg-v1 tagged on a173c27 and pushed, under Srijeet's standing delegation (D-089).
- Information runs on the sealed lenses started: Kaggle CPU a1, a2, b, d; Mac c then e (D-087). P5 evaluation script written and tested (D-091). Final GPU training waits for Kaggle GPU quota (22 Nov).

## 2026-11-21 17:15 IST | Account A | Phase P4 (tagged) | after 02ab7e3
- Independent QA of the P5 evaluation code: 2 high, 2 medium defects fixed and tested (D-094).
- Secondary families S1-S4 coded (D-095); S1 could never pass Holm with the planned resamples: amendment A1 (10,000), tagged prereg-v1-a1 before any model exists.
- Smooth ECE and failure-detection AUROC added (D-092). CI now also runs the physics tests on Linux; all pass (D-096).
- Run c committed clean via the frozen run clone (D-093); run e and Kaggle a1, a2, b, d running. GPU training on 22 Nov.

## 2026-11-21 17:40 IST | Account A | Phase P4 (tagged) | after 29ef423
- Second independent code QA (secondary families, smooth ECE, input checks): no high defect; all items fixed (D-097).
- Amendment A2 tagged (prereg-v1-a2): direction of S3/S4 recorded; S1 accuracy by exact McNemar as §6 says. Still before any model exists.

## 2026-11-21 21:25 IST | Account A | Phase P4 (training queued) | after 1b85ee4
- Srijeet: explanations need not come from him (drafted for all decisions, D-098); real data wanted; downloads approved; GPU quota back.
- Final GPU training pushed (ResNet sessions, queued). Euclid Q1 and SLACS HST real lens images downloading by scripts with checksums.
- Amendment A3 tagged: the full real-image protocol fixed before any frozen model sees a real image (D-099); U11 code tested (D-100). Information run b committed.

## 2026-11-21 21:55 IST | Account A | Phase P4 (training queued) | after 0c55fae
- Real lens images downloaded, verified and prepared (Euclid Q1, SLACS HST incl. non-lens controls); U11 inference and analysis scripts tested; A4 fixed a syntax error in the tagged A3 file (words unchanged).
- GPU sessions still queued on Kaggle (no GPU hours used).

## 2026-11-22 02:10 IST | Account A | Phase P4 (training running) | after 72fd99a
- Information runs a1 (Kaggle) and e (Mac) committed, clean; a2 and d still running.
- Both ResNet GPU sessions left Kaggle's queue at about 01:44 IST and are training; ViT sessions follow when they finish.

## 2026-11-22 09:30 IST | Account A | Phase P4 (training) | after f1a43a5
- ResNet training complete on Kaggle GPU (about 12.5 GPU-hours); all five ViT seeds started (D-106).
- a2 and d had hit Kaggle's 12-hour limit; a2 resumes on Kaggle from its saved blocks, d reruns on the Mac.

## 2026-11-22 10:47 IST | Account A | Phase P4 (training) | after a1f5a30
- Run d (Mac) restarted detached with nohup after its 5th block, so it survives an account switch; 15 blocks left, about 4 hours.
- ViT sessions s3, s4 and Kaggle a2 still running; handoff rewritten (its header had been stale since 21 Nov).

## 2026-11-22 13:30 IST | Account A | Phase P4 (training) | after 9640dd4
- ViT session s4 (seeds 3, 4) complete and downloaded; ViT s3 (seeds 0-2) and Kaggle a2 still running; Mac run d at 14 of 20 blocks.
- Descriptive script (D-107, D-108) committed and QA'd. Next account: download s3, assemble, freeze, tag models-frozen-v1, then P5.

## 2026-11-22 15:35 IST | Account A | Phase P4 (training) | after 331993f
- Correction: run d has two variants (40 blocks); F6_los_0.5 finished at 15:20, F6_los_1 runs until about 21:00 IST.

## 2026-11-22 17:30 IST | Account A | Phase P4 (assembly) | after df87a6e
- All 15 final models trained (ViT s3 complete and downloaded); assembly job pushed to Kaggle CPU at 17:08 IST.
- Run d: F6_los_1 blocks take about 33 minutes (more line-of-sight haloes), so it finishes about 02:30 IST on 23 Nov; the Mac is back on power.

## 2026-11-22 21:20 IST | Account A | Phase P5 (started) | after d8f044d
- Assembly complete; 15 models frozen (D-109), tag models-frozen-v1 on 9b66269 pushed.
- P5 step 1: frozen-model logits on all 21 sealed rungs committed (clean). Tests wait for a2 (Kaggle) and d (Mac, about 02:30 IST).

## 2026-11-22 23:40 IST | Account A | Phase P5 (waiting for information runs) | after abc640c
- a2 version 2 timed out at 22 of 30 blocks; resumed as version 3 from the updated zipped dataset (D-110); a version 4 will be needed, a2 expected about 18:00 IST on 23 Nov.
- Run d at 34 of 40 blocks; U11 runs after it; the P5 tests wait for a2.

## 2026-11-23 06:15 IST | Account A | Phase P5 (waiting for a2) | after cd9c8cf
- Run d finished and committed; U11 inference and analysis done (v2 after the audit, D-111, D-112).
- Independent audit of freeze, predictions and U11: no high item; medium gaps fixed; re-check requested. The 19 tests wait for a2 (Kaggle v3, then v4; about 18:00 IST).

## 2026-11-23 11:40 IST | Account A | Phase P5 (waiting for a2) | after 6fcdbb0
- U11 finished (analysis v3) after the audit re-check (D-113); glossary has the P5 terms.
- a2 version 3 timed out at 28 of 30 blocks; version 4 runs the last two (D-114), expected about 15:40 IST; then the 19 tests.

## 2026-11-23 18:30 IST | Account A | Phase P5 (complete, audited) | after cb947c6
- a2 finished; the 19 tests, secondary, descriptive and post hoc analyses ran clean; independent audit and re-check: every number reproduces.
- Reading rules D-115/D-116: P-6 holds only pooled across classes; brightness-only floor far above chance on R0; realistic CDM lenses are all called "no substructure" with near-certain confidence (post hoc). Waiting for Srijeet's approval of P5 before P6.

## 2026-11-23 22:14 IST | Account A | Phase P6 (in progress) | after dc04ad1
- P5 approved; amendment A5; fixes 1, 2 and 5 computed (S5 clean). Fix 5 helps on blur/noise and hurts every other shift (D-122).
- Fix-3/4 GPU code reviewed and launched; GPU quota short (6.5 h left): fix 4 running, fix 3 after the weekly reset (D-123). Freeze and evaluation code for fixes 3-4 ready (D-124).

## 2026-11-24 11:38 IST | Account A | Phase P6 (waiting for the GPU reset) | after e52f261
- Fix 4 (DANN) trained: 3 seeds, clean (D-125). Partial P6 audit: no FAIL; corrections to D-122/D-125 in D-126; claims C019-C021 PASS.
- Fix 3 waits for the Kaggle weekly GPU reset (Srijeet's choice); then freeze, sealed predictions, S5 for fixes 3-4, final audit.

## 2026-11-24 15:46 IST | Account A | Phase P6 (stage 2 design) | after 0678f01
- Post-hoc re-reading of stage 1 (C022: Brier at or above a uniform guess on nearly every shift); feature and pixel diagnostics; DANN probe.
- Stage 2 decided (D-127); its draft was independently reviewed and rewritten (v0.2, D-133). Next: stage-2 code, data renders, second review, then tag prereg-v2.

## 2026-11-24 16:49 IST | Account A | Phase P6 (stage 2 build) | after 0f9b14d
- Stage-2 code D-134 to D-138 committed and tested. Fresh data hash records committed. Dev run of the post-hoc methods running on the Mac; four Kaggle CPU jobs render the slow training sets and the v2 ladder.

## 2026-11-24 17:31 IST | Account A | Phase P6 (stage 2 build) | after 1fdedec
- The session ended and stopped the Mac jobs. Three v2 real-galaxy rungs are sealed and committed; R4b, the dev run and the gen_a download need restarting (exact commands in HANDOFF.md). K2 and gen_b keep running on Kaggle; K1 needs the COSMOS fix (dataset uploaded).

## 2026-11-28 10:09 IST | Account A | Phase P6 (stage 2 build) | after 0c11d56
- GPU quota reset: fix 3 training. All stage-2 analysis code committed (D-139 to D-144). v2 ladder 22/25 sealed. Mac queue (frozen clone) renders K2, K1-real, the last 3 v2 rungs, then the dev run.

## 2026-11-28 11:38 IST | Account A | Phase P6 (stage 2 build) | after 6909c9c
- Session restart: the K2 render survived; the Mac queue was restarted detached (nohup). gen_e failed on a transient colossus cache error and was re-pushed. Fix 3 is still training.

## 2026-11-28 15:41 IST | Account A | P6
- Fix 3 COMPLETE (clean, 5 seeds); fixes 3-4 frozen (FIXES_MANIFEST, D-147), tag fixes-frozen-v1. No fix model sees a sealed set before prereg-v2 (D-146).
- D-146: head-to-head pick/test and H-M5c (M5 vs fix 3) coded and tested before the tag; scripts/p6_freeze_v2.py; dev-run dry run and early leakage check pass. P6 learning note drafted.
- Running: K2 render (Mac queue 3, then K1-real, then dev run); v2 rungs gen_c/d/e on Kaggle CPU.

## 2026-11-29 03:29 IST | Account A | P6
- v2 ladder complete (25/25 sealed), leakage check clean, K1/K2 data rendered and uploaded. Two independent reviews of the stage-2 plan; all blocking items fixed (D-148 to D-151). Development run (after a NaN write failure, D-149), statistics (B = 20,000) and power committed. Tag `prereg-v2` on the commit that holds this entry. Next: GPU training (M5, K1, K2) and the fix-3/4 sealed v1 evaluation.

## 2026-11-29 14:45 IST | Account A | P6
- Fix-3/4 S5 on sealed v1 committed. Stage-2 GPU training complete (M5, K1, K2; no cut); manifest committed and tag `models-frozen-v2` on f6d5c50 (D-153). README rebuilt from verified results by script (D-152). Confirm run started on the Mac in the run clone.

## 2026-11-29 23:59 IST | Account A | P6
- Stage-2 confirm run complete; statistics re-run after a writer crash (D-154). P6 audit (44 PASS, 3 FAIL, 3 UNCLEAR) and re-check: all resolved (D-156, D-157); claims C019-C029 PASS; README regenerated. Post hoc diagnosis (D-155). Stage-3 proposal written (D-158), waiting for Srijeet's approval.

## 2026-11-29 23:08 IST | Account A | P6
- Correction: the previous entry's time should read 23:07 IST, not 23:59.

## 2026-12-05 11:20 IST | Account A | P6 stage 3 (M7 build)
- Stage-3 painter (exact parts, D-161; foreground map, amendment 2), training pipeline and GPU job (D-162) committed and tested; independent code review fixes applied. Foreground banks built on the Mac; triplet train bank on 4 Kaggle CPU sessions; GPU timing run queued. Next: timing projection for Srijeet's approval, then teacher and pilot.

## 2026-12-05 20:48 IST | Account A | P6 stage 3 (M7 build)
- Train bank complete. Two painter fixes found on the first GPU sessions: float64 SIE for needle lenses and bank folders behind symlinks. Teacher seed 0 complete (no skipped steps, ECE bound passed); results committed. Timing run dropped (the teacher measured the speed). Pilot 5k pushed; 15k and 30k push as GPU slots free.

## 2026-12-06 09:55 IST | Account A | P6 stage 3 (M7 build)
- Pilots 5k and 15k running; student steps are more than twice as slow as teacher steps, so each run needs a resume session and the plan exceeded the weekly quota. Added two runs per session, one per GPU, with a shared memory-mapped bank (D-162 "Two runs per session"); four pair launchers committed (9f80d19), not pushed. pilot30k single run to be cancelled.

## 2026-12-12 22:49 IST | Account A | P6 Stage 3 development
- Verified the completed Kaggle teacher and bank jobs. Both original student sessions saved partial
  checkpoints. The standalone large-bank pilot was cancelled.
- Independent survey found the CUDA restore failure, the dependent teacher calibration split and
  physical limits of the clean-view distillation argument. Repaired checkpoint restore and bank
  verification, published the audited code to main, and submitted the bounded two-GPU check.
- Documented matched external baselines and reserved a targeted development check of teacher calibration
  on unused real-source lens simulations. No v3 data were opened.

## 2026-12-12 22:55 IST | Account A | P6 Stage 3 development
- Completed the targeted teacher recheck on disjoint unused lens and real-source IDs with the original
  Kaggle validation bank. The newly fitted temperature missed the historical calibration screen on the
  scoring set. D-164 records the limits and the matched teacher control needed before scaling.

## 2026-12-12 22:58 IST | Account A | P6 Stage 3 development
- The independently reviewed teacher-on versus teacher-off development pair was submitted on Kaggle.
  At handoff, it and the recovery check were queued. The source pins remain available in the private bundle.

## 2026-12-13 10:04 IST | Account A | P6 Stage 3 development
- Verified the two-GPU recovery check and both completed M7 student schedules. The matched development
  evaluation favoured teacher-off for probability quality and showed high smooth-lens false alarms.
- Submitted the matched teacher-off bank-size pilot using the same pin and schedule as the completed
  middle-size arm. Kaggle reported it running. Decisions and remaining checks are in D-165.

## 2026-12-13 14:55 IST | Account A | P6 Stage 3 development
- Verified the completed teacher-off bank comparison, saved the matched instrument checks and independently
  reviewed the sizing results. No bank passed. Hold full training pending the diagnosis in D-166.

## 2026-12-13 15:13 IST | Account A | P6 Stage 3 development
- The matched familiarity diagnostic passed the local identical-lens check on saved students and
  Kaggle reported it running. The paired review and limitations are in D-167.

## 2026-12-13 17:39 IST | Account A | P6 Stage 3 development
- Kaggle familiarity job complete and audited. Verified the paired lens results, ran the class bias
  check and isolated smooth macro changes on development images. D-168 records limitations and
  the proposed controlled training comparison.

## 2026-12-13 17:51 IST | Account A | P6 Stage 3 development
- D-169 sent to Kaggle. The comparison uses the same held development triplets for both arms.
  The previous sizing misses and limitations remain in force.

## 2026-12-14 22:28 IST | Account A | P6 Stage 3 development
- Verified both completed Kaggle workers, scored the selected and terminal models and cross-checked
  the control. Hold the intervention. See D-171 and D-172 for the paired evidence and limits.

## 2026-12-15 17:48 IST | Account A | Phase P6 | ec015c6
- Verified the direct-ray result and the completed Kaggle comparison. No new GPU job submitted.
- D-173 through D-178 document the noise, refit, native detector, spatial pooling and contrast
  results. The varied-lens pooling comparison did not support advancement.
- Keep v3 sealed. The next development question concerns the spatial pattern of local responses.

## 2026-12-15 18:39 IST | Account A | Phase P6 | 015c63c
- Retrieved the completed Kaggle spatial pilot, checked the head files and verified the
  matched comparisons. Recorded the annular and score-rule evaluations.
- No model advanced. Keep v3 sealed and retain the original student. See D-179 through D-181.

## 2026-12-16 21:48 IST | Account A | Phase P6 | f4371f8
- D-182 through D-187 remain exploratory. The image-fit comparison improved accuracy
  but missed recall. The matched control leaves the value of ray tracing unresolved.
- Use the public replay and research note for results, limitations and the next checks.
- Roman metadata only. No active GPU job from this development work. Keep v3 sealed.

## 2026-12-17 21:34 IST | Account A | Phase P6 | a44da75
- D-188 through D-203 recorded classification, location and matched calibration
  experiments. Numerical review reproduced the new group comparisons.
- The matched cutoff helps on smooth sources at the larger mass. Clumpy sources
  and the lower mass still need a better location estimator. No model advanced.
- The research note links the figures and public replays. No new GPU job.

## 2026-12-17 23:04 IST | Account A | Phase P6 | ba18e8a
- D-204 through D-209 covered joint fitting, transfer and image mismatch.
- D-210 through D-213 tested flexible light and the gradient update on separate
  galaxies. Independent checks reproduced the comparisons. The lower-mass
  goal remains open. Keep v3 sealed. No new GPU run.
- Next compare nonlinear refits under both hypotheses with separate calibration.

## 2026-12-18 11:20 IST | Account A | Phase P6 | c43cc68
- D-214 through D-223 tested nonnegative light and corrected the shared
  no-halo fit. The searches still missed the lower-mass injections.
- D-224 and D-225 tested the effect of independent noise. Independent review
  reproduced the archived comparisons. All related CPU jobs finished.
- Next map sensitivity by position and verify single-image recovery on
  separate new galaxies. Keep v3 sealed.

## 2026-12-18 13:03 IST | Account A | Phase P6 | f9a189e
- D-226 through D-229 finished on CPU. Location improved near selected
  sharp features versus negative companions. Detection still failed.
- Recomputed observation hashes and reviewed counts independently.
  Keep v3 sealed. Next investigate consistency across multiple arcs.

## 2026-12-18 13:38 IST | Account A | Phase P6 | 7c152cc
- D-230 through D-233 compared multiple-image differences and a complete
  pair basis. Detection missed the goal. See P6_conjugate and its review.
- All runs concluded. No active Kaggle work. Next separate template
  direction from search-grid error on spent galaxies. Keep v3 sealed.

## 2026-12-18 17:00 IST | Account A | Phase P6 | a11a147
- D-234 through D-240 checked exact coordinates, penalised scoring,
  signal attenuation, distant predictors and hidden apertures.
  See P6_direction and its development audit. No detection promotion.
- Mac GPU optical checks finished. No new Kaggle job. Keep v3 sealed.
  Next diagnose how much of a hidden source is visible in other arcs.

## 2026-12-18 23:20 IST | Account A | Phase P6 | e841097
- D-241 through D-245 tested joint arc prediction and bounded fits.
- D-246 through D-252 traced negative peaks, widened the source and
  compared known and reconstructed galaxy light and deflection.
- The private Kaggle CPU replay completed and was verified. No job pending.
- Validate D-254 symmetric source refitting on spent examples before
  a full search. The reference passed fixture tests only.
  See P6_arc_origins and its review. No sealed evaluation or paper claims.

## 2026-12-19 12:14 IST | Account A | Phase P6 | 2b40fe0
- D-255 verified a complete per-candidate light scan on a spent pair.
  Both methods missed. Private CPU worker complete. No job pending.
- D-256 replayed review rules across simulated angular structures.
  The class mix accounts for most of the gain. No promotion.
- D-257 found repeated wrong peaks in the earlier paired maps.
  The simulated negative is unavailable to an observer. D-258 tested
  local contrast without a companion. No located alarms.
- See docs/research/P6_arc_origins.md and docs/audits/P6_arc_origins_review.md.
  Keep v3 sealed. No new paper claims.

## 2026-12-19 12:46 IST | Account A | Phase P6 | 281d5c7
- D-259 through D-261 corrected the smooth response and learned
  background peaks. Lower average error did not ensure good locations.
- D-262 froze an explicit no-halo option. The improvement check failed.
  D-263 and D-264 traced most losses to wrong locations. The small
  hit was shared and consistent with random positional agreement.
- D-265 counts the remaining development sources after all exclusions.
  D-266 confirms geometric reach on the trial. No new paper claims.
- See docs/research/P6_arc_null.md and docs/audits/P6_arc_null_review.md.
  Short local runs only. No new Kaggle job. Keep v3 sealed.

## 2026-12-19 13:27 IST | Account new session | Phase P6 | a8e3015
- D-267 replayed the earlier location trial with physical halo scales and
  a finer grid. Both scores matched on the original grid. No increase
  in small located alarms for the primary combined search.
- D-268 and D-270 verified selected full-size constrained fits on the
  original private worker. The Mac pixel mismatch stopped the local
  attempt. The independent fit retained the wrong winner over the best
  nearby template on that pair. No pending job.
- D-269 measured local penalized signal retention on known injections.
  Allowing light and lens changes together leaves little signal. The
  blind winners align poorly. These are simulation-only diagnostics.
- D-271 and D-272 integrated location odds over the scoring disk. Fewer
  observed false alarms, uncertain benefit, same primary small hit.
  See docs/research/P6_arc_scale.md and docs/audits/P6_arc_scale_review.md.
  No new galaxies, sealed evaluation, training or paper claims.

## 2026-12-19 17:06 IST | Account new session | Phase P6 | 3d7b98b

- D-273 through D-275 tested disjoint counterimages on spent D-269
  pairs. Prediction improved in both directions with supplied geometry.
  More source flexibility reduced known conditional energy. Control
  errors remain large on the final galaxy. No blind improvement claim.
- D-276 verified historical producer code and report reproduction.
  See docs/research/P6_arc_donor.md and docs/audits/P6_arc_donor_review.md.
  Local only. No active job, new galaxy, holdout access or publication.

## 2026-12-19 17:24 IST | Account new session | Phase P6 | 430346f

- D-277 through D-281 estimated the lens outside opposite windows,
  propagated lens and source uncertainty and scanned the earlier fine
  physical grid. The matched search missed on the fixed pairs.
  Full annulus coverage and window scale changes did not fix location.
- The smooth baseline term favoured distant peaks in both layouts.
  Subtracting a fitted proxy lowered mean control errors and left
  injected location errors unchanged. No promotion or alarm calibration.
  See docs/research/P6_arc_context.md and docs/audits/P6_arc_context_review.md.
  Local only. No pending run. Pilot remains private. Keep v3 sealed.

## 2026-12-19 17:48 IST | Account new session | Phase P6 | d21ded9

- D-282 through D-287 separated noise and reconstruction on the
  same development scenes. Smooth model errors hurt the location
  ranking more. Supplying true deflections helped more consistently
  than changing pixel integration. Even the noiseless refit missed.
- Restricted lens fits and adaptive light smoothing improved prediction
  without nearby winners. The crossed experiment passed the original
  numerical checks after a scaled solve on the last pair. No promotion.
  See docs/research/P6_arc_factor.md and docs/audits/P6_arc_factor_review.md.
  Local only. No pending job, new galaxies or sealed access.

## 2026-12-19 18:21 IST | Account new session | Phase P6 | d101bb9

- D-288 through D-296 completed the supplied-model search on the
  same development pairs. Every full-crop oracle winner was nearby.
  Refitting the galaxy to the injection reduced the nearby advantage
  in each matched intervention. No promotion of any new estimator.
- The response model matched the injected change closely. Suppressing
  smooth lens directions produced a nearby positive peak with an
  even stronger peak elsewhere on the companion control. Changing
  noise or grid placement destabilized the recovery. The angular
  approximation left most of the strongest control contribution.
  See docs/research/P6_arc_oracle.md and docs/audits/P6_arc_oracle_review.md.
  Local only. No pending jobs or new galaxies. Holdout remains sealed.

## 2026-12-19 18:46 IST | Account new session | Phase P6 | 3cc1081

- D-297 separated host and angular approximations at fixed control
  peaks. The dominant contribution varied across development scenes.
- D-298 through D-300 checked expanded angular freedom on disjoint
  groups of previously studied development galaxies. The added hit
  kept the same site and depended on the lower cutoff. Nearby winners
  decreased and false alarms increased. The advancement rule failed.
  Keep the original reference. No tuning or independent validation.
  See docs/research/P6_arc_modes.md and docs/audits/P6_arc_modes_review.md.
  Local only. No pending jobs, fresh galaxies or sealed access.

## 2026-12-19 23:33 IST | Account new session | Phase P6 | 0aff57d

- D-301 and D-302 traced the strongest shared negative calibration
  peaks to the difference between inferred and projected mappings.
  Grid extent had little effect. Brightness loss ranks were post hoc.
- D-303 reduced the prior alarm maxima by selecting the least costly
  image-only reconstruction across starts. A boundary peak worsened.
  D-304 through D-306 found no nearby recovery gain on the existing
  design pairs. Stream changes moved the nearby guess between galaxies.
  Keep the original reference and cutoffs. No independent validation.
  See docs/research/P6_arc_tail.md and docs/audits/P6_arc_tail_review.md.
  Local only. No pending jobs, new galaxies or sealed access.

## 2026-12-20 09:24 IST | Account new session | Phase P6 | 33ecb97

- D-307 through D-309 found better predictions with matched
  opposite-orientation pixels, yet all annular searches missed.
  Wider masks revealed possible partners at a previously missed site.
- D-310 showed a positive paired score response at fixed small templates.
  D-311 reduced exact site repeats but missed every location. Keep the
  original reference and thresholds. Independent recounts agreed.
- D-312 implements a common half-ring exclusion for the same patches.
  Inputs verified and synthetic tests passed. Development replay pending
  external power. No active jobs, new galaxies, publication or seal access.
  See docs/research/P6_arc_partner.md and docs/audits/P6_arc_partner_review.md.

## 2026-12-20 10:07 IST | Account new session | Phase P6 | ff814b1

- D-312 replay complete on battery with sleep prevention. Preserved
  the failed first attempt. Source projection and QR restored stable
  calculations. The wider exclusion hurt every patch and every lens
  fit reached a bound. D-313 fixed active coordinates as a diagnostic.
- D-314 improved average prediction across galaxies but strengthened
  the persistent control peak. No whole-ring advancement. D-315
  covered the missing angular edges. D-316 separated exterior changes
  from donor updates. Keep the original detector and thresholds.
- Independent checks and reproduction in docs/research/P6_arc_partner.md
  and docs/audits/P6_arc_partner_review.md. No pending jobs, fresh
  galaxies, publication or sealed access. Local battery runs authorized.

## 2026-12-20 10:28 IST | Account new session | Phase P6 | 2dc1988

- D-317 replayed D-307 disks with inferred and supplied mappings.
  Substantial false signal remains with correct geometry. Check
  separate optical, source, noise and interaction effects.
- D-318 reduced the recurring peak under both streams but failed
  the paired-response and control loss checks. Keep the baseline.
- D-319 independently reproduced the lens update. The signal term
  reverses near an injection under both light priors and noise streams.
  See docs/research/P6_arc_fixed.md and docs/audits/P6_arc_fixed_review.md.
- Local only. No pending jobs, threshold changes, fresh galaxies or
  holdout access. The core benchmark is audited, the extension exploratory.

## 2026-12-20 10:52 IST | Account new session | Phase P6 | f1b986f

- D-320 verified the shared lens and halo direction under each
  light prior. D-321 added exterior information and a lens mixture.
  D-322 averaged positions. Neither candidate passed all checks.
- D-323 and D-324 found that the nearest point was available.
  The matched control already preferred the injected winner, and
  the injection narrowed the gap in each selected comparison.
- D-325 and D-326 traced the dominant control margin to smooth
  prediction error. Evidence and limits in docs/research/P6_arc_overlap.md
  and docs/audits/P6_arc_overlap_review.md. Keep the original detector.
- Local development only. No jobs left running. No new sample,
  holdout access, calibration change, external push or paper change.

## 2026-12-20 11:45 IST | Account new session | Phase P6 | d89aae3

- D-327 and D-328 COMPLETE at d89aae3. Both archives are committed.
  Reporting setup fixed at 33afbe8. No simulation rerun needed.
  [Method](research/P6_arc_sector_error.md) · [Review](audits/P6_arc_sector_error_review.md)
  · [Original](generated/P6_arc_sector_error.md) · [Restored](generated/P6_arc_sector_pairs.md).
- Returning more pixels to the exterior usually helped raw reconstruction.
  Neither correction passed the within-fit comparison. See the restored
  table for the paired collapse on 38709 B and control losses on 135499.
  Keep equal weighting per window then site. Pixel weighting explains
  the independent recount discrepancy. No blind search gain established.
- Keep original detector, thresholds and prior claims. Local main only,
  ahead of origin. Resume in this checkout. No pending job from this work,
  no GPU launch, new galaxies, holdout access, publication or push.
- Next isolate the paired projection loss in the saved folds before refitting.

## 2026-12-20 16:24 IST | Account new session | Phase P6 | 8444f0e

- D-329 through D-334 complete at 8444f0e. [Methods and replay commands](research/P6_arc_sector_release.md)
  and [independent review](audits/P6_arc_sector_release_review.md).
- Opposing contributions cancel in the weak paired response. Lens movement
  gives the largest conditional loss in that stream, with substantial light
  and cold-start effects. [Signed split](generated/P6_arc_sector_split.md)
  and [release table](generated/P6_arc_sector_release.md).
- [Bounded weights](generated/P6_arc_sector_mix.md) improved one projection
  but failed the screen. [No global fraction works](generated/P6_arc_sector_limit.md).
  [Donor guidance](generated/P6_arc_sector_guidance.md) loses on both
  streams of the middle galaxy. [Opposite windows](generated/P6_arc_sector_rays.md)
  have little reverse ray overlap. The new gate also fails. No promotion.
- Keep original detector and thresholds. Development simulations only,
  no fresh galaxies, no holdout, no paper change or external push.
  Local main ahead of origin. No pending job from this work.
- Next compare possible partners by shared source coverage with all candidate pixels masked.

## 2026-12-20 17:14 IST | P6 Stage 3 | Research through 1d972e6

- Published the accumulated research history and comparison README
  to the project repository. No change to upstream, tags or holdout.
- D-335 through D-342. More matching pixels, no reliable position gain.
  Cross-exposure preferences also appeared in controls. At frozen
  proposals the high-overlap gains relied on smooth mismatch.
  See [replay](research/P6_arc_trace.md) and [review](audits/P6_arc_trace_review.md).
- Next check whether other visible arcs predict the signed error
  without removing the simulated halo. No pending job from this work.

## 2026-12-20 17:48 IST | P6 Stage 3 | D-343 through D-353 | 5e54066

- Recovered D-348 and verified the changing bank was the larger
  contribution. D-349 and D-353 failed, despite lower error than
  unchanged on the development controls. No blind search or refit
  promotion. See [diagnostics](research/P6_arc_bank_error.md) and
  [independent checks](audits/P6_arc_bank_error_review.md).
- Both P3 ResNet recipes evaluated on internal validation with square
  symmetries. No new external comparison or test score. CI fixes verified.
- Next isolate template mismatch before and after exterior projection.
  No active numerical job, new galaxies, private uploads or holdout access.

## 2026-12-20 21:19 IST | P6 Stage 3 | D-354 | f2eaca3

- D-354 complete. See [response](generated/P6_arc_response.md),
  [method](research/P6_arc_response.md) and [audit](audits/P6_arc_response_review.md).
  Supplied galaxy light helped consistently even with fitted lens rays.
  Joint exterior subtraction lowered signal power on targets alone.
- Next D-355 tests positive spline light fits using exterior pixels.
  No active run, detector changes, fresh data or holdout access.

## 2026-12-20 21:24 IST | P6 Stage 3 | D-355 | af06817

- D-355 complete. The [cubic source](generated/P6_arc_spline.md)
  improved template agreement in the selected views. Locations and
  control peaks failed the full screen. No detector change.
- Next D-356 tests how much of the residual can remain while keeping
  the nearest trial ahead. No active jobs, no new data or holdout.

## 2026-12-20 21:27 IST | P6 Stage 3 | D-356 | c56dfcd

- D-356 complete. [Continuous ranking check](generated/P6_arc_margin.md)
  rules out scalar suppression of either component alone on these
  fixed maps. This is a simulation intervention only.
- Next D-357 checks the ranking with supplied light and exact profile
  on the original grid. No active numerical job or holdout use.

## 2026-12-20 21:30 IST | P6 Stage 3 | D-357 | 3d5bde9

- D-357 complete. [True-pattern diagnostic](generated/P6_arc_oracle_grid.md)
  passes the signal bound but fails with either error present on these
  fixed maps. No promotion or holdout use.
- Next D-358 compares response separations with noise and reconstruction
  error. No pending numerical job.

## 2026-12-20 21:34 IST | P6 Stage 3 | D-358 | f33f7d5

- D-358 complete. [Separation](generated/P6_arc_separation.md) shows
  the full simulated crop can have much more halo contrast than the
  projected score. Nearby positions remain difficult to distinguish.
- Next D-359 isolates fixed exterior subtraction and weighting.
  No pending numerical job, detector change or holdout access.

## 2026-12-20 21:37 IST | P6 Stage 3 | D-359 | 605e90f

- D-359 complete. [Projection budget](generated/P6_arc_projection_gap.md)
  shows a larger loss from subtraction than weighting for the
  selected comparisons. Do not deploy noise-only weights.
- Next D-360 checks which omitted pixels contain contrast. No ongoing
  numerical job or holdout access. No candidate promoted.

## 2026-12-20 21:39 IST | P6 Stage 3 | D-360 | ce00e1b

- D-360 complete. The [coverage audit](generated/P6_arc_footprint.md)
  found unused contrast at optically separated pixels. This does
  not show better detection. No active job or holdout access.
- Next D-361 uses the geometry-only union on the original pairs.

## 2026-12-20 22:07 IST | P6 Stage 3 | D-361 | be34e69

- D-361 complete. The [wider score](generated/P6_arc_eligible.md)
  preserved more signal but failed the controls and location screen.
  Recovered clean archive at 2a8492f, no new producer run needed.
- Next D-362 isolates the conditional score increment using the
  saved maps. No active numerical job, no new data or holdout.

## 2026-12-20 22:10 IST | P6 Stage 3 | D-362 | b5c6b46

- D-362 complete. [Conditional changes](generated/P6_arc_increment.md)
  show genuine contrast overwhelmed by other contributions at
  selected rivals. Neither wider detector passed. No active job.
- Next D-363 tests a common template projection on the extra pixels
  for ranking only. Preserve the D-361 presence score and all controls.

## 2026-12-20 22:14 IST | P6 Stage 3 | D-363 | d70337a

- D-363 complete. [Shared-pattern projection](generated/P6_arc_common_mode.md)
  failed the location screen. Both cubic references replayed. The
  extra within-tolerance view had a higher matched control peak.
  The fixed signal term fell against wide cubic throughout.
- Next D-364 bounds weaker versions from saved maps alone. No active
  numerical or GPU job. Keep the existing method and v3 sealed.

## 2026-12-20 22:16 IST | P6 Stage 3 | D-364 | 668b102

- D-364 complete. [All partial corrections](generated/P6_arc_common_bound.md)
  failed to make the nearest trial win on these development maps.
  Stop tuning this direction. [D-363](generated/P6_arc_common_mode.md)
  is a rejected location diagnostic. Do not change the presence score.
- D-365 is proposed below. No running numerical or GPU job. No
  new galaxies opened. The independent holdout remains sealed.

## 2026-12-20 22:27 IST | P6 Stage 3 | D-365 | 34f4a0d

- D-365 complete. [Exterior grid prediction](generated/P6_arc_grid_error.md)
  failed the prespecified development checks. Across the shifted grids,
  variation could follow a real halo as readily as a smooth discrepancy.
  Keep the old detector, thresholds and presence score unchanged.
- [Method and replay](research/P6_arc_response.md) and [audit](audits/P6_arc_response_review.md).
  No active numerical or GPU job. No new galaxies or holdout access.

## 2026-12-20 22:38 IST | P6 Stage 3 | D-366 planning only | baseline 68bf0a3

- **Research handoff only. D-365 is the last experiment. D-366 has
  not run.** Read the [D-366 plan](research/P6_D366_plan.md) first.
  It covers the literature, pinned public code, formulas, verification
  and what to test next under each outcome.
- [D-365 results](generated/P6_arc_grid_error.md) rejected grid shifts.
  Keep the detector unchanged. No numerical or GPU jobs launched,
  no new images, and the independent holdout stays sealed.

## 2026-12-21 10:06 IST | P6 Stage 3 | D-366 | df0aec2

- D-366 complete. [Crossed control fits](generated/P6_arc_fit_noise.md)
  routed to the shared mean in the pixel and both trial summaries.
  This includes realized noise. It does not identify the lens or source
  as the cause. No detector, threshold or holdout changes.
- [Method](research/P6_arc_fit_noise.md) and [audit](audits/P6_arc_fit_noise_review.md).
  No active numerical or GPU job.

## 2026-12-21 10:11 IST | P6 Stage 3 | D-367 | 34f7abc

- D-367 complete. [Anchored source refits](generated/P6_arc_anchor.md)
  still show a leading shared error under both anchors. Lens updates
  can affect image and trial errors differently. No detection change.
- [Method](research/P6_arc_fit_noise.md) and [review](audits/P6_arc_fit_noise_review.md).
  No active numerical or GPU job. Keep v3 sealed.

## 2026-12-21 10:18 IST | P6 Stage 3 | D-368 | c01aa42

- D-368 complete. [Simulator substitutions](generated/P6_arc_supply.md)
  reproduce control means when rays and light are both supplied.
  Neither substitution alone consistently reduces error. No claim
  about detection. All runs used reused development controls only.
- [Method and next diagnostic](research/P6_arc_fit_noise.md) and
  [audit](audits/P6_arc_fit_noise_review.md). No active numerical
  or GPU job. No detector changes. Keep v3 sealed.

## 2026-12-21 10:29 IST | P6 Stage 3 | D-369 | 831224f

- D-369 complete. [Crossed filters](generated/P6_arc_filter_cross.md)
  show the largest variation came from predictive weighting. Changes
  of direction have mixed attribution and are sensitive to individual
  regions. No detector change or demonstrated localization gain.
- [Protocol and proposed next check](research/P6_arc_filter_cross.md)
  and [independent audit](audits/P6_arc_filter_cross_review.md).
  No active numerical or GPU job. Development controls only. Keep v3 sealed.

## 2026-12-21 10:36 IST | P6 Stage 3 | D-370 | 6c47088

- D-370 complete. [Covariance swaps](generated/P6_arc_covariance.md)
  split the baseline between galaxy and lens uncertainty. Measurement
  variance never leads the galaxy averages. Reversal evidence is mixed
  and sensitive to disk omissions. No demonstrated localization gain.
- [Method and proposed next check](research/P6_arc_covariance.md) and
  [independent review](audits/P6_arc_covariance_review.md). Only existing
  development controls were used. No numerical or GPU job is active.
  Keep v3 sealed. No detector or threshold changes.

## 2026-12-21 10:57 IST | P6 Stage 3 | D-371 | 90c0dc0

- D-371 complete. [Opposite-exposure results](generated/P6_arc_directional_risk.md)
  show positive ranking but inconsistent improvement over measurement
  alone. Fixed-fit mismatch raises expected error above the quote.
  These are reused controls, with no new localization result.
- [Protocol and proposed next step](research/P6_arc_directional_risk.md)
  and [audit](audits/P6_arc_directional_risk_review.md). No active
  numerical or GPU job. No reweighting. Keep v3 sealed.

## 2026-12-21 11:52 IST | P6 Stage 3 | D-372 | 1020963

- D-372 complete. [Signed mismatch](generated/P6_arc_bias_transfer.md)
  aligns across fits. Truth-assisted transfer lowers galaxy-average
  risk even under omissions, with an individual disk exception.
  No image-only method or demonstrated detection gain.
- [Protocol](research/P6_arc_bias_transfer.md) and
  [independent audit](audits/P6_arc_bias_transfer_review.md). No
  active compute job. Only archived controls used. Keep v3 sealed.

## 2026-12-21 12:00 IST | P6 Stage 3 | D-373 | 1a18891

- D-373 complete. [Paired response replay](generated/P6_arc_interference.md)
  narrowed the nearest trial's deficit but never made it win. Fitting
  the amplitude weakened genuine responses. No correction advances.
- [Protocol and next check](research/P6_arc_interference.md) and
  [independent review](audits/P6_arc_interference_review.md). Existing
  development archives only. No active training or GPU job. Keep v3 sealed.

## 2026-12-21 12:10 IST | P6 Stage 3 | D-374 | d728341

- D-374 complete. [Exact bounds](generated/P6_arc_signed_bound.md)
  conflict within every nearby pair even allowing reversal, before
  imposing controls. Stop tuning this pattern. Detector unchanged.
- [Plan and interpretation](research/P6_arc_signed_bound.md) and
  [independent review](audits/P6_arc_signed_bound_review.md).
  Archive replay only. No active compute job. Keep v3 sealed.

## 2026-12-21 15:59 IST | P6 Stage 3 | D-375 | 917f5c0

- D-375 complete. [Wide cubic error replay](generated/P6_arc_wide_rerank.md)
  separates direct noise and reconstruction mismatch. Removing the latter
  restores nearby tolerance in the selected patches. Neither term alone
  explains exact ranking. A repeated rival survives removal of both.
- [Research and next protocol](research/P6_D375_plan.md) and
  [independent checks](audits/P6_arc_wide_rerank_review.md).
  Archive analysis only. No detector change or active GPU job. Keep v3 sealed.

## 2026-12-21 16:05 IST | P6 Stage 3 | D-376 | 68d5143

- D-376 complete. [Strength and alignment](generated/P6_arc_template_strength.md)
  show the same nearby competitor fits the isolated pattern better
  after rescaling. Observed control peaks rise with no nearby gain.
  Detector unchanged. No training job or holdout access.
- [Protocol and next comparison](research/P6_arc_template_strength.md)
  and [independent checks](audits/P6_arc_template_strength_review.md).

## 2026-12-21 16:17 IST | P6 Stage 3 | D-377 | e995d8e

- D-377 complete. [Physical substitutions](generated/P6_arc_wide_physics.md)
  identify the background light as the consistent isolated alignment
  factor on the difficult site. Observed ranking still fails.
- [Plan](research/P6_arc_wide_physics.md) and [checks](audits/P6_arc_wide_physics_review.md).
  Local run complete. No detector change. Keep v3 sealed.

## 2026-12-21 16:23 IST | P6 Stage 3 | D-378 | f23de2e

- D-378 complete. [Conditional noise replay](generated/P6_arc_joint_risk.md)
  shows weak nearest wins even with supplied inputs and the smooth
  residual removed. Neighborhood changes vary by stream and site.
- [Protocol](research/P6_arc_joint_risk.md) and [checks](audits/P6_arc_joint_risk_review.md).
  Pinned archives only. Detector unchanged. Keep v3 sealed.

## 2026-12-21 16:27 IST | P6 Stage 3 | D-379 | 1e96ab8

- D-379 complete. [Projected likelihood](generated/P6_arc_grid_information.md)
  leaves observed nearby ranking counts unchanged. Closest ideal
  rivals have small separation in both banks.
- [Plan](research/P6_arc_grid_information.md) and [verification](audits/P6_arc_grid_information_review.md).
  No deployment change or running job. Keep v3 sealed.

## 2026-12-21 17:25 IST | P6 Stage 3 | D-380 | 6307082

- D-380 complete. [Information trace](generated/P6_arc_information_path.md)
  locates most fixed-pair losses before final compression.
- [Protocol](research/P6_arc_information_path.md) and [audit](audits/P6_arc_information_path_review.md).
  No active job. Detector unchanged. Keep v3 sealed.

## 2026-12-21 17:29 IST | P6 Stage 3 | D-381 | 2a61d19

- D-381 complete. [Exterior switches](generated/P6_arc_exterior_split.md)
  show that imported measurement noise dominates the response penalty
  for nearby views with the original smooth error removed.
- [Design](research/P6_arc_exterior_split.md) and [review](audits/P6_arc_exterior_split_review.md).
  Detector unchanged. No active job. Keep v3 sealed.

## 2026-12-21 17:35 IST | P6 Stage 3 | D-382 | a3cbe70

- D-382 complete. [Shared noise paths](generated/P6_arc_noise_paths.md)
  favor source variance control for localization. The lens correction
  matters for distinguishing a signal from zero.
- [Design](research/P6_arc_noise_paths.md) and [audit](audits/P6_arc_noise_paths_review.md).
  All local fits finished. No detector change. Keep v3 sealed.

## 2026-12-21 17:41 IST | P6 Stage 3 | D-383 | b7c92a8

- D-383 complete. [Paired exterior test](generated/P6_arc_paired_exterior.md)
  failed on nearest improvement and control peaks. Lower exterior
  variance translated into little change in total score variance.
  Keep the original detector. Neither diagnostic arm rescues it.
- [Protocol](research/P6_arc_paired_exterior.md) and [review](audits/P6_arc_paired_exterior_review.md).
  Both anchor orders checked. The initial report stopped at a join
  mismatch. The corrected report uses the same measurements.
  No active compute job. Holdout sealed.

## 2026-12-21 17:46 IST | P6 Stage 3 | D-384 | 5a0ffa5

- D-384 complete. [Paired regional replay](generated/P6_arc_paired_regions.md)
  closed fixed-fit averaging. No nearest gain. A previous radius win
  was lost on site 114 in stream B and some control peaks rose.
  Keep the original detector. Holdout sealed. No active compute job.
- [Protocol and interpretation](research/P6_arc_paired_regions.md)
  and [independent checks](audits/P6_arc_paired_regions_review.md).
  D-380 through D-382 isolate conditional losses. D-383 and D-384
  use observed counts and fail their advancement screens.

## 2026-12-21 18:11 IST | P6 Stage 3 | D-385 | 4e61bb8

- D-385 complete. [Same mean pixels](generated/P6_arc_anchor_effects.md)
  reproduced D-384. Fitted weighting led all-pair changes at nearby
  injections and controls, with smooth mismatch leading by score term.
  The regional result differs by site. Keep the detector unchanged.
- [Protocol and interpretation](research/P6_arc_anchor_effects.md)
  and [audit](audits/P6_arc_anchor_effects_review.md). No active
  compute job. Holdout sealed. Do not select the more favorable fit.

## 2026-12-21 18:20 IST | P6 Stage 3 | D-386 | 7679491

- D-386 complete. [Weight changes](generated/P6_arc_anchor_covariance.md)
  on identical pixels were largest for conditional source uncertainty
  across nearby trial pairs on injections and controls. Lens uncertainty
  led the injected 38709/210 fixed A comparison. A source-only swap
  flipped the original winner pairs but only reproduced the full-grid
  B winner at 135499/114 among nearby injections.
- [Protocol and interpretation](research/P6_arc_anchor_covariance.md)
  and [audit](audits/P6_arc_anchor_covariance_review.md). No detector
  change, fresh validation or active compute job. Holdout sealed.

## 2026-12-21 18:27 IST | P6 Stage 3 | README after D-386

- Documentation update only. [README](../README.md) now plots D-386
  and the ResNet training histories. Run `make readme` to rebuild
  the charts. No new experiment or holdout access. Resume at D-387
  from the [follow-up design](research/P6_arc_anchor_covariance.md).

## 2026-12-21 22:25 IST | P6 Stage 3 | D-387 | e2d769c

- D-387 complete. [Source design](generated/P6_arc_source_design.md)
  led exterior precision in nearby injections and controls. The
  [review](audits/P6_arc_source_design_review.md) covers the separate
  digest replay and independent numerical check. Holdout sealed.

## 2026-12-21 22:26 IST | P6 Stage 3 | D-388 | e7837e3

- D-388 complete. [Fitted mapping](generated/P6_arc_source_scale.md)
  led over peak normalization in nearby injections and controls.
  [Review](audits/P6_arc_source_scale_review.md) notes that an
  individual regional effect can oppose the aggregate. Holdout sealed.

## 2026-12-21 22:30 IST | P6 Stage 3 | D-389 | b9deb2f

- D-389 complete. [Interactions](generated/P6_arc_source_interactions.md)
  with exterior peak and precision were small here. Regional changes
  can reverse across outer settings. [Audit](audits/P6_arc_source_interactions_review.md).
  The detector and sealed holdout are unchanged.

## 2026-12-21 22:31 IST | P6 Stage 3 | D-390 | c9d7c11

- D-390 complete. [Outer comparisons](generated/P6_arc_source_outer.md)
  found that incremental lens covariance led the grid interactions.
  Regional effects varied. [Review](audits/P6_arc_source_outer_review.md).
  No model change. Holdout sealed.

## 2026-12-21 22:33 IST | P6 Stage 3 | D-391 | dab3d46

- D-391 complete. [Pooled precision](generated/P6_arc_source_pool.md)
  improved the radius count but failed nearest, control and signal
  criteria. A shared rival excludes a nearest win for any weight
  between these two maps for each nearby start. [Audit](audits/P6_arc_source_pool_review.md).
  Preserve the baseline. No detector change or holdout access.

## 2026-12-21 22:36 IST | P6 Stage 3 | D-392 | bb8d65f

- D-392 complete. [Bound](generated/P6_arc_source_hull.md) excludes
  a nearest win at every nearby site in the full convex score family.
  [Audit](audits/P6_arc_source_hull_review.md). This is conditional
  on the archived maps and a single weight vector across locations.

## 2026-12-21 22:37 IST | P6 Stage 3 | D-393 | 23c81ae

- D-393 complete. [Error separation](generated/P6_arc_source_terms.md)
  leaves a common rival at 135499/114 even with both terms removed.
  At 38709/210 removing smooth error permits a blend with advance
  knowledge of the location. [Review](audits/P6_arc_source_terms_review.md).
  The detector and holdout are unchanged.

## 2026-12-21 23:32 IST | P6 Stage 3 | D-394 | a0cb751

- D-394 complete. [Alignment](generated/P6_arc_source_alignment.md) found a stronger
  normalized response at the rival on 135499/114. Fitting strength
  sometimes helps 38709/210 but raises control peaks.
  [Audit](audits/P6_arc_source_alignment_review.md). No detector change.

## 2026-12-21 23:34 IST | P6 Stage 3 | D-395 | 7c39145

- D-395 complete. [Exchange](generated/P6_arc_source_exchange.md) shows order sensitivity.
  A shared strength retains some wins above matched controls on one
  image with hybrid components. [Audit](audits/P6_arc_source_exchange_review.md).
  These are development diagnostics only.

## 2026-12-21 23:36 IST | P6 Stage 3 | D-396 | 07b3409

- D-396 complete. [Transfer](generated/P6_arc_source_transfer.md) found the direct term
  necessary for the observed wins conditional on the fits. Its
  effect varies across sites. [Audit](audits/P6_arc_source_transfer_review.md).
  This cannot establish accuracy on new images.

## 2026-12-21 23:39 IST | P6 Stage 3 | D-397 | f6f337e

- D-397 complete. [Fixed rule](generated/P6_arc_source_crossfit.md) rejected.
  A gain at 38709/210 came with weaker signed responses at 135499/114
  and increased control maxima elsewhere. [Audit](audits/P6_arc_source_crossfit_review.md).
  Stop tuning component swaps. No deployment or holdout use.

## 2026-12-21 23:46 IST | P6 Stage 3 | D-398 | 859b243

- D-398 complete. [Cubic prediction](generated/P6_arc_source_cubic.md)
  improved held-pixel errors but failed both screens. [Audit](audits/P6_arc_source_cubic_review.md).
  Producer 93017a5, archive da2f7d4. Replay the report only.
  Existing detector and sealed holdout unchanged.

## 2026-12-21 23:47 IST | P6 Stage 3 | D-399 | 4372acb

- D-399 complete. [Residuals](generated/P6_arc_source_residuals.md) show cancellation
  at 38709/210, competitor amplification at 135499/114 and sensitivity
  to direct noise at 135499/113. [Review](audits/P6_arc_source_residuals_review.md).
  No new independent galaxies. Preserve all scores and the sealed holdout.

## 2026-12-21 23:50 IST | P6 Stage 3 | D-400 | b4c27b9

- D-400 complete. [Feasibility](generated/P6_arc_source_feasibility.md) permits a
  small positive shared nearby margin only with cubic reconstruction.
  [Audit](audits/P6_arc_source_feasibility_review.md). This is a
  mathematical bound. Do not use optimized fractions in a detector.

## 2026-12-21 23:53 IST | P6 Stage 3 | D-401 | fa80c73

- D-401 complete. [Region](generated/P6_arc_source_region.md) and
  [audit](audits/P6_arc_source_region_review.md) identify incompatible
  requirements at 135499/114 and 135499/113 against 40818/162.
  Stop adjusting shared error fractions. No new detector or discovery.
- Resume from current main. D-394 through D-397 analyzed saved D-387
  maps. D-398 reprocessed the same development inputs with a cubic
  source basis. D-399 through D-401 used the new archive. No GPU jobs
  pending from this work. Do not rerun the D-398 producer over its archive.
  The localization holdout remains sealed.

## 2026-12-22 00:24 IST | P6 Stage 3 | D-402 | 78cad6a

- D-402 complete. [Exterior warnings](generated/P6_arc_exterior_warning.md)
  missed the strongest control peak in both bases. No veto or subtraction.
  [Review](audits/P6_arc_exterior_warning_review.md) verified masked replay
  and common-strength scores. Producer 5978ba3, archive d625bbd.
  Reuse the archived maps. No GPU work pending. Holdout sealed.

## 2026-12-22 00:38 IST | P6 Stage 3 | D-403 | 6666656

- D-403 complete. [Shared residuals](generated/P6_arc_shared_residual.md)
  and [audit](audits/P6_arc_shared_residual_review.md). Within each basis
  the signed and positive reconstructions agreed on common-target leaders
  on the positive controls. Across bases the leaders often differ.
  Direct held noise was separated. Exterior noise still affects the fits.
  No localization gain, no detector changes. Producer 42b0972, archive
  d76c1bc. Preserve prior results. Holdout sealed. No GPU jobs pending.

## 2026-12-22 00:54 IST | P6 Stage 3 | D-404 research only | f213640

- Planning checkpoint only. Read the [D-404 build sheet](research/P6_D404_plan.md)
  first. D-403 at `f213640` is the latest experiment. No D-404 code,
  measurements or jobs yet. No change to the detector or sealed holdout.
  The sheet covers the literature, DeepLense source review, patent
  search limitations, checks, decision branches and independent evaluation.
  Start by freezing the comparison. Keep all existing archives intact.

## 2026-12-22 10:16 IST | P6 Stage 3 | D-404 | 9e5397d

- D-404 complete. [Report](generated/P6_arc_shared_transfer.md) and
  [review](audits/P6_arc_shared_transfer_review.md). Pixel weighting
  moved the grid contrasts more on every nearby injection. None
  of the crosses won at the nearest trial. Preserve all scores.
  Producer ed9a6b1, archive 02ede75. Holdout sealed.

## 2026-12-22 10:21 IST | P6 Stage 3 | D-405 | 9b1ad65

- D-405 complete. [Blocks](generated/P6_arc_shared_blocks.md) and
  [audit](audits/P6_arc_shared_blocks_review.md). Source uncertainty
  leads across all injections. The nearby lens lead reverses when
  galaxy 38709 is omitted. No cell localizes the nearest trial.
  Producer 6e057ec, archive 8a49410. No score change. Holdout sealed.

## 2026-12-22 10:26 IST | P6 Stage 3 | D-406 | ad56023

- D-406 complete. [Conditional repeat test](generated/P6_arc_shared_repeat.md)
  and [audit](audits/P6_arc_shared_repeat_review.md). Repeating direct
  hidden noise alone rarely recovers the nearest point. Separate
  nonpositive targets from stronger rivals. Exterior fits remain frozen.
  Producer 9e86c7f, archive 9c13a11. No detector change or pending GPU job.
  D-404 and D-405 are documented below. Holdout sealed.

## 2026-12-22 10:54 IST | P6 Stage 3 | D-407 | b8d2566

- D-407 complete. [New exterior refits](generated/P6_arc_exterior_repeat.md)
  and [audit](audits/P6_arc_exterior_repeat_review.md). Broad order persists
  but exact false peaks move. Neither fresh matched refit wins at the
  nearest position. A crossed-only win fails the reverse swap.
  Producer 7ec0f1d, archives fa05fd9. Holdout sealed, no pending jobs.

## 2026-12-22 10:59 IST | P6 Stage 3 | D-408 | eec1f3a

- D-408 complete. [Convex limits](generated/P6_arc_refit_blend.md)
  and [audit](audits/P6_arc_refit_blend_review.md). Neither averaging
  nor an answer-assisted choice of matched weights rescues a nearest
  win. The asymmetric exception relies on BA. No promotion, no GPU job,
  holdout sealed. Report uses D-407 pins.

## 2026-12-22 11:03 IST | P6 Stage 3 | D-409 | 0ca9be8

- D-409 complete. [Angular offsets](generated/P6_arc_refit_radius.md)
  and [review](audits/P6_arc_refit_radius_review.md). Cubic at 135499/114
  repeatedly leads inside the inherited radius above separate controls.
  The averaged control also peaks there. No nearest win. No jobs
  running. Holdout sealed.

## 2026-12-22 11:06 IST | P6 Stage 3 | D-410 | 311699e

- D-410 complete. [Direction test](generated/P6_arc_refit_angles.md)
  and [review](audits/P6_arc_refit_angles_review.md). Many other
  directions satisfy the repeating regional match. No direction clears
  both repeat and mean distinct checks. D-407 through D-410 retain
  the original detector, selected development scenes and clean hidden
  light. No GPU jobs. Holdout sealed.

## 2026-12-22 11:09 IST | P6 Stage 3 | D-411 planning | 58ef308

Reviewed the [source response calculation](research/P6_D411_plan.md). No new run, no change to D-410 or the holdout.

## 2026-12-22 11:48 IST | P6 Stage 3 | D-411 pilot | eda30cd

- D-411 [cost pilot](generated/P6_arc_positive_cost.md) completed. Archive 752e934. [Full protocol](research/P6_arc_positive_response.md) fixed. No holdout access.

## 2026-12-22 16:29 IST | P6 Stage 3 | D-411 | ee05e31

- D-411 complete. [Full results](generated/P6_arc_positive_response.md),
  [audit](audits/P6_arc_positive_response_review.md) and
  [protocol](research/P6_arc_positive_response.md). Enforcing nonnegative
  light slightly weakens the mean aligned signal in this sample. The
  sign reverses without galaxy 40818. No source-only leader changes.
  The lens adjustment moves margins more and can help regional placement.
  Some control peaks rise. Keep the original detector. Producer 9adb3c8,
  archives dcb52b9, report ee05e31. Holdout sealed. No jobs pending.

## 2026-12-22 16:32 IST | P6 Stage 3 | D-412 | 82fbb7c

- D-412 complete. [Rival analysis](generated/P6_arc_lens_rivals.md)
  and [independent review](audits/P6_arc_lens_rivals_review.md).
  Removing the lens transfer improves the nearby mean margin against
  the original rival, but the matched control shifts similarly.
  The margin worsens when all trials compete. No nearest wins.
  Keep the joint search. Pinned D-411 archives dcb52b9, report
  82fbb7c. Holdout sealed. No numerical jobs pending.

## 2026-12-22 17:36 IST | P6 Stage 3 | D-413 | f541d93

- D-413 complete. [Paired forecasts](generated/P6_arc_lens_repeat.md),
  [single exposures](generated/P6_arc_lens_single.md) and
  [review](audits/P6_arc_lens_repeat_review.md). Only exterior noise
  changes. Nearby control forecasts depend on the galaxy. The cross
  correction reduces nearby paired lift even when the direct projection
  rises. No nearest wins. Keep J. Holdout sealed. No jobs pending.
  D-411 archive dcb52b9, primary rules 749de26, secondary rules
  b8d15fa, report scripts f541d93.

## 2026-12-22 18:24 IST | P6 Stage 3 | D-414 | 16b2ed4

- D-414 complete. [Attribution](generated/P6_arc_lens_cross.md)
  and [review](audits/P6_arc_lens_cross_review.md). Prediction changes
  contribute more on average to the nearby paired loss in both switch
  orders and every omission. The two scores separately show larger
  nearby filter effects. No detector change or holdout access.
  Producer 27bd5a0, archive 25fb6ca, report 16b2ed4. No refits pending.

## 2026-12-26 21:00 IST | P6 Stage 3 | D-415 | c991a93

- D-415 complete. [Margin check](generated/P6_arc_lens_margin.md)
  and [audit](audits/P6_arc_lens_margin_review.md). Fixing only the
  added prediction improves nearby paired lift in every direction
  but never recovers a nearest win. No detector change. Holdout sealed.
  Archive 25fb6ca, report c991a93, no numerical jobs pending.

## 2026-12-26 21:05 IST | P6 Stage 3 | D-416 | 6817716

- D-416 complete. [Fit freezes](generated/P6_arc_lens_freeze.md) and
  [audit](audits/P6_arc_lens_freeze_review.md). The direct maps repeatedly
  locate the nearest trial at 135499/113 and 38709/210. Adding the
  residual from even a control-only fit erases those wins. At 135499/114
  the direct signal itself favours a close neighbor. The ordering
  recheck at 6817716 was identical. No jobs pending. Holdout sealed.

## 2026-12-26 21:09 IST | P6 Stage 3 | D-417 | 4189731

- D-417 complete. [Bounds](generated/P6_arc_lens_bound.md) and
  [review](audits/P6_arc_lens_bound_review.md). At 135499/114 B the
  original fit cannot beat both rivals for any common retained
  fraction. CC permits a narrow nearby interval only in simulation.
  Archive 25fb6ca, report 4189731. No detector or holdout change.

## 2026-12-26 21:11 IST | P6 Stage 3 | D-418 | 1465161

- D-418 complete. [Crossed limits](generated/P6_arc_lens_conflict.md)
  and [review](audits/P6_arc_lens_conflict_review.md). The entire
  no-halo filter resolves the 135499/114 B conflict in isolation.
  With the original prediction A and B still have disjoint limits.
  Only the complete control fit permits a shared nearby range among
  tested swaps. No observable fix. Archive 25fb6ca, report 1465161.
  No jobs pending. Holdout sealed.

## 2026-12-26 21:44 IST | P6 Stage 3 | D-419 | ba82ed3

- D-419 complete. [Matched switches](generated/P6_arc_lens_factors.md)
  and [review](audits/P6_arc_lens_factors_review.md). Weights move the
  nearby full margins more than patterns across orders and omissions.
  The sign varies by disk. The original pattern with control weights
  admits a narrow shared interval only with truth-assisted residual
  scaling. No unscaled full map wins nearest. Producer 217a1fe,
  archive 6a30083, report b093dc7. No jobs pending. Holdout sealed.

## 2026-12-26 22:11 IST | P6 Stage 3 | D-420 | 5cb7df6

- D-420 complete. [Uncertainty terms](generated/P6_arc_lens_blocks.md)
  and [audit](audits/P6_arc_lens_blocks_review.md). Source and lens
  uncertainty have similar absolute effects on nearby nearest margins.
  Source leads over the nearby grid. Fitted measurement variance
  matters less on average but changes one narrow feasibility result.
  Every shared nearby interval requires both control source and lens
  terms plus truth-assisted residual scaling. No unscaled full map
  wins nearest. Producer 4fb48be, archive 88d3d45, report 5cb7df6.
  Detector unchanged. No jobs pending. Holdout sealed.

## 2026-12-26 22:28 IST | P6 Stage 3 | D-421 | 68da4e4

- D-421 complete. [Interaction](generated/P6_arc_lens_interaction.md)
  and [audit](audits/P6_arc_lens_interaction_review.md). In III the
  additive map already admits a narrow shared interval with artificial
  smooth suppression. The joint map widens it. Its extra full margin
  over the additive map comes mainly from smooth scoring. Direct
  target scores sometimes fall relative to baseline despite unchanged
  nearby direct wins. No full nearest win. Archive 88d3d45, report
  68da4e4. No pending jobs. Original detector unchanged, holdout sealed.

## 2026-12-26 22:44 IST | P6 Stage 3 | D-422 | 2d33666

- D-422 complete. [Projection and scale](generated/P6_arc_lens_scale.md)
  and [audit](audits/P6_arc_lens_scale_review.md). The weighted
  projection leads the primary nearby declines at native scale, but
  scaling the destination alone changes attribution without moving
  a score. Common rescaling leaves the split unchanged. Report
  2d33666, archive 88d3d45. Detector unchanged. Holdout sealed.

## 2026-12-26 22:48 IST | P6 Stage 3 | D-423 | 422c247

- D-423 complete. [Pairing](generated/P6_arc_lens_pairing.md)
  and [review](audits/P6_arc_lens_pairing_review.md). Within-exposure
  response leads nearby declines in the joint comparison. Equal
  weights leave them in place. No nearest gain. Archive 88d3d45,
  report 422c247. Detector unchanged and holdout sealed.

## 2026-12-26 23:03 IST | P6 Stage 3 | D-424 | 96e1928

- D-424 complete. [Results](generated/P6_arc_lens_norm.md) and
  [review](audits/P6_arc_lens_norm_review.md). Weighted length leads
  nearby target changes, alignment leads direct gap changes. Direct
  and full nearest wins unchanged. Producer bd83e4c, archive 7d8ec0e,
  report 96e1928. No holdout or detector change.

## 2026-12-26 23:08 IST | P6 Stage 3 | D-425 | 479c938

- D-425 complete. [Paired response](generated/P6_arc_lens_response.md)
  and [audit](audits/P6_arc_lens_response_review.md). The baseline
  control-fit residual removes every nearby direct win. Prediction
  changes alone lose some and gain another under the original filter.
  Report 479c938 uses D-420 archive 88d3d45. No detector change.
  Holdout sealed.

## 2026-12-26 23:12 IST | P6 Stage 3 | D-426 | 7eff310

- D-426 complete. [Control reference](generated/P6_arc_lens_reference.md)
  and [audit](audits/P6_arc_lens_reference_review.md). Opposite-pair
  error falls on average nearby but all primary HP nearest wins are
  lost. Screening failed. No subtraction adopted. Report 7eff310.
  Development only. Holdout sealed.

## 2026-12-27 09:14 IST | P6 Stage 3 | D-427 | 504f804

- D-427 complete. [Control refits](generated/P6_arc_lens_refit.md)
  and [audit](audits/P6_arc_lens_refit_review.md). The filter alone
  loses all primary nearby wins. Its average lead reverses for a
  galaxy omission and switch path. No detector change. Report
  504f804. Holdout sealed.

## 2026-12-27 09:22 IST | P6 Stage 3 | D-428 | be6b41a

- D-428 complete. [Control metric](generated/P6_arc_lens_metric.md)
  and [audit](audits/P6_arc_lens_metric_review.md). Within the control
  filter, weighting dominates the nearby margin changes across
  omissions. The full roster is mixed. Producer 7bc4c58, archive
  35f7646, report be6b41a. No correction adopted. Holdout sealed.

## 2026-12-27 09:34 IST | P6 Stage 3 | D-429 | 4fafecb

- D-429 complete. [Within-scene pooling](generated/P6_arc_lens_pool.md)
  and [review](audits/P6_arc_lens_pool_review.md). Mean margin
  improved, but nearby direct scores fell and nearest wins did not
  improve. Screen failed. Native retained. Producer 70cb3b8,
  archive bfc1127, report 4fafecb. Holdout sealed.

## 2026-12-27 09:38 IST | P6 Stage 3 | D-430 | a71bcf3

- D-430 complete. [Interval bounds](generated/P6_arc_lens_path.md)
  and [review](audits/P6_arc_lens_path_review.md). No convex mix
  of the tested precisions can make the nearest trial win on the
  archived pairs. This excludes a specific family only. Report
  a71bcf3, archive bfc1127. Native retained. Holdout sealed.

## 2026-12-27 09:55 IST | P6 Stage 3 | D-431 | 09d308b

- D-431 complete. [Constrained filter](generated/P6_arc_lens_null.md)
  and [review](audits/P6_arc_lens_null_review.md). Ignoring disagreement
  between exterior predictions did not recover nearest wins. Some
  injected scores fell and some control peaks rose. Native retained.
  Producer 5bfd7e3, archive 1c3f17a, report 09d308b. Holdout sealed.

## 2026-12-27 09:59 IST | P6 Stage 3 | D-432 | 3be0fa9

- D-432 complete. [Exposure-specific bounds](generated/P6_arc_lens_square.md)
  and [review](audits/P6_arc_lens_square_review.md). Even choosing
  the suppression strength separately per exposure cannot recover
  nearest wins on these pairs. The extra concavity check agrees.
  D-431 archive 1c3f17a, report 3be0fa9. Native retained. Holdout sealed.
- **Resume with [D-433](research/P6_D433_plan.md)**. Plan only. No
  active jobs to resume and no need to regenerate D-431. Use the
  projects/Lenser working copy. The reports and archive checks
  are linked above. Run local batches sequentially because each
  replay launches its own worker pool. Leave AGENTS.md untracked.

## 2026-12-27 10:20 IST | P6 Stage 3 | D-433 | 660abbe

- D-433 complete. [Reciprocal prediction](generated/P6_arc_detail.md)
  and [independent audit](audits/P6_arc_detail_review.md). Shared
  detail did not reliably improve on independent detail. The
  coverage and predictive score gates failed. No localization
  test or claim of signal preservation. Native remains unchanged.
  Holdout sealed. Protocol db83e21, producer 780a6e3, archive
  6f406f1, report 660abbe. Masked refit check passed.
- **Resume at [D-434](research/P6_D434_plan.md)**. No active
  experiment to resume. Use the projects/Lenser working copy.
  The [D-433 reproduction commands](research/P6_arc_detail.md#reproduce)
  include a fast archive check and a separate local fit check.
  Run only one worker pool at a time. Leave AGENTS.md untracked.

## 2026-12-27 10:44 IST | P6 Stage 3 | D-434 | a5dc412

- D-434 complete. [Results](generated/P6_arc_correspondence.md),
  [independent review](audits/P6_arc_correspondence_review.md)
  and [source inventory](generated/P6_arc_source_inventory.md).
  Padding preserved coverage. Changing ray geometry changed donor
  assignments. Prediction errors exceeded the model's uncertainty
  even on controls. No causal attribution or new localization result.
  Detector unchanged, holdout sealed. Protocol 8c222a0, producer
  e6f48bf, archive f024bb3, verification b297f58 and a5dc412.
- **Resume at [D-435](research/P6_D435_plan.md)**. Metadata only.
  The current roster is retired to regression tests. All remaining
  packed candidates from the location inventory appeared in K1
  training manifests. No active runs to resume. Use projects/Lenser.
  See [reproduction](research/P6_arc_correspondence.md#reproduce).
  Leave AGENTS.md untracked.

## 2026-12-27 14:47 IST | P6 Stage 3 | D-435 | 2c7fe3a

- D-435 complete. [Field review](generated/P6_field.md) and
  [audit](audits/P6_field_review.md). GOODS-South fails whole-field
  clearance against the Euclid target list. No individual duplicate
  established. No eligible identities or detector change. Producer
  044c15e, archive 51da31b, report 2c7fe3a. Holdout sealed.
- **Resume at [D-436](research/P6_D436_plan.md)**. Screen the
  remaining fields in a single metadata pass. No downloads, images
  or training. Use projects/Lenser. Leave AGENTS.md untracked.

## 2026-12-27 14:50 IST | P6 Stage 3 | D-436 | 122f3d7

- D-436 complete. [Spatial margins](generated/P6_fields.md) and
  [independent verification](audits/P6_fields_review.md). AEGIS,
  GOODS-N and UDS clear the same field veto. Individual galaxies
  remain unverified. No transfer, tuning or holdout access.
  Producer aeb4bf4, archive b8941e7, report 122f3d7.
- **Resume at [D-437](research/P6_D437_plan.md)**. Confirm explicit
  catalogue approval before fetching tables. No images, fitting
  or allocation. Keep GOODS-South excluded. Use projects/Lenser
  and leave AGENTS.md untracked.

## 2026-12-27 15:01 IST | P6 Stage 3 | D-437 | 04dd316

- D-437 complete. [Photometry](generated/P6_field_photometry.md)
  and [independent check](audits/P6_field_photometry_review.md).
  Approved tables only. AEGIS and corrected UDS downloaded and
  verified. GOODS-N lacks F814W in this release. The row ceiling
  permits a metadata check. No source qualified. Detector frozen,
  holdout sealed. Inputs df930a0, archive 2441a0a, report 04dd316.
- **Resume at [D-438](research/P6_D438_plan.md)**. Use existing
  local catalogues only. No images, no new downloads. Use the
  projects/Lenser checkout. Leave AGENTS.md untracked.

## 2026-12-27 15:04 IST | P6 Stage 3 | D-438 | d2b3be2

- D-438 complete. [Ambiguity audit](generated/P6_field_ambiguity.md)
  and [independent verification](audits/P6_field_ambiguity_review.md).
  The zero-warning scenario is short. Deblending flags alone do
  not determine physical identity. No matching radius chosen.
  Producer 3fe80fd, archive 1e8156d, report d2b3be2.
- **[D-439 is blocked on identity evidence](research/P6_D439_plan.md)**.
  Missing validated positional uncertainties, local registration
  and object and stamp footprints. Current approval covers catalogue
  tables only. No tuning, no membership assignments and no holdout
  access. No active job. Use projects/Lenser, leave AGENTS.md alone.
  Retain both [approved local tables](../data/manifests/3dhst_v4_1_photometry.json).
  Do not repeat prior searches.

## 2026-12-27 15:17 IST | P6 Stage 3 | D-439 | 5dd6fa0

- D-439 complete. [Position check](generated/P6_field_positions.md)
  and [independent review](audits/P6_field_positions_review.md).
  Different coordinate precision explains all offsets. Flags
  differ, so keep photometric flags unchanged. No validated
  centroid errors or repeat observations. Producer 1849ee8,
  archive cfeebde, report 5dd6fa0. Approved detection files
  retained locally. The condition for masks failed.
- **[Resume at D-440](research/P6_D440_plan.md)** with a documentation
  check for disjoint exposures. No additional data authorized.
  No current run. Use projects/Lenser, leave AGENTS.md untracked.
  No membership, tuning, retired galaxy reuse or holdout access.

## 2026-12-27 15:20 IST | P6 Stage 3 | D-440 | 302467a

- D-440 complete as a [documentation review](research/P6_field_visits.md).
  [Independent check](audits/P6_field_visits_review.md). Filter rows
  can repeat one position. A complete parent exposure list for
  the original AEGIS and UDS stacks remains unverified. Coverage
  by independent visits is unknown. No data query or model run.
- **Resume at the [exposure ledger check](research/P6_field_visits.md#smallest-useful-follow-up)**.
  Look for metadata-only per-band input inventories before any query.
  No approval for new downloads. Mask condition unmet. Preserve the
  existing detector, retired sample exclusion and sealed holdout.
  Working checkout projects/Lenser. AGENTS.md remains untracked.
  D-439 pushed at 302467a.

## 2026-12-27 16:00 IST | P6 Stage 3 | D-441 | 3cac48a

- D-441 complete. [Exposure ledger and visit pairs](generated/P6_field_exposures.md)
  and [independent field checks](audits/P6_field_exposures_review.md).
  Disjoint exposure IDs under the published programme inventory.
  Later same-filter repeats cover too few centres for direct repeats
  throughout the sample. No validated position errors or membership.
  Primary producer 84f12a0, archive 2a6cb9f. Follow-up producer
  558f40d, archive b7bb610. Report 3cac48a.
- **Resume at [D-442](research/P6_D442_plan.md)** using existing
  metadata. Internal epochs can share inputs with the full stack.
  Do not count them as new external observations. Preserve frozen
  detector, retired sample exclusions and sealed holdout. No new
  data transfer needed or active run. Use projects/Lenser and leave
  AGENTS.md untracked.

## 2026-12-27 16:20 IST | P6 Stage 3 | D-442 | 8ce6097

- D-442 complete. [Internal coverage](generated/P6_field_epochs.md)
  and [review](audits/P6_field_epochs_review.md). Internal paired
  coverage clears the count screen. Same-year EGS blocks only.
  UDS 5K excluded, EK retained. No independent identities.
  Schedule 0cfe2b3, producer 46dab1f, archive 9609c4d, report 8ce6097.
- **Resume [D-443](research/P6_D443_plan.md)** on local metadata.
  Keep the detector frozen and the holdout sealed. No images,
  downloads or membership. Use projects/Lenser. Leave AGENTS.md alone.

## 2026-12-27 16:22 IST | P6 Stage 3 | D-443 | 556263d

- D-443 complete. [Redundancy](generated/P6_field_redundancy.md)
  and [review](audits/P6_field_redundancy_review.md). Internal
  duplicate-frame support survives the edge checks. Exposure time
  does not certify precision. Producer a568b1a, archive 5a696fe,
  report 556263d. D-442 pushed at ab9472f.
- **Resume [D-444](research/P6_D444_plan.md)** on existing records.
  No images or new transfer. No galaxy membership or model change.
  Leave AGENTS.md untracked, use projects/Lenser and keep the holdout sealed.

## 2026-12-27 16:25 IST | P6 Stage 3 | D-444 | 16a816c

- D-444 complete. [External comparison](generated/P6_field_transfer.md)
  and [review](audits/P6_field_transfer_review.md). UDS has no
  compatible external repeat pair. Do not substitute F140W or
  transfer an AEGIS calibration. D-443 pushed at ece4447.
  Producer 240e243, archive 0862b66, report 16a816c.
- **Resume [D-445](research/P6_D445_plan.md)** with design algebra only.
  No new empirical work, no transfer, no model change. Holdout
  sealed. Working checkout projects/Lenser. Leave AGENTS.md alone.

## 2026-12-27 16:27 IST | P6 Stage 3 | D-445 | 6b65ec3

- D-445 complete. [Design calculation](generated/P6_field_identifiability.md)
  and [independent checks](audits/P6_field_identifiability_review.md).
  Shared errors prevent recovery of individual uncertainties under
  the unrestricted design. D-444 pushed at 99a8370. Producer 74fb905,
  archive aa82dfc, report 6b65ec3.
- **[D-446 evidence gate](research/P6_D446_plan.md)**. Need independent
  calibration for extended positions and the combined-image estimator
  in both fields. No further fitting, downloads, membership, detector
  changes or holdout access. No active research run. Use projects/Lenser
  and leave AGENTS.md alone.

## 2026-12-27 16:32 IST | P6 Stage 3 | D-446 | cab604b

- D-446 documentation review complete. [Reference comparison](research/P6_field_references.md)
  and [independent review](audits/P6_field_references_review.md).
  No verified equivalent extended-galaxy position reference in the
  reviewed releases. No data retrieved. D-445 pushed at cab604b.
- **Blocked at [source identity](research/P6_field_references.md#reopen-only-with-new-evidence)**.
  Require an independent calibration or validated bound on the relevant
  relative positions. Do not repeat the screens or substitute other
  filters. No source admitted. Detector frozen, holdout sealed. No
  active research job. Working checkout projects/Lenser. Leave
  AGENTS.md untracked.

## 2026-12-27 21:38 IST | P6 Stage 3 | D-447 | 65dc98e

- D-447 complete. [Pair geometry](research/P6_field_relative.md)
  and [independent checks](audits/P6_field_relative_review.md).
  D-446 pushed at 30c9c03. D-447 derivation and tests at 65dc98e.
  A shared translation cancels. Neither field has a validated limit
  on differential error in the reviewed evidence.
- Identity remains blocked. No new data, assignment, training or
  detector change. Holdout sealed. No research job running. Use
  projects/Lenser and leave AGENTS.md untracked.

## 2026-12-27 22:28 IST | P6 Stage 3 | D-448 | e6a3db8

- D-448 complete. [Field evidence and method](research/P6_field_centroid.md)
  and [independent review](audits/P6_field_centroid_review.md).
  Prior handoff 969494d. Conditional arithmetic and tests e6a3db8.
  CEERS and PRIMER alignment histories vary. No verified transfer to the
  combined Hubble position for extended neighbours in either field.
- Identity blocked. No new field data, assignments, detector changes,
  holdout access or pending research jobs. Use projects/Lenser.
  Leave AGENTS.md untracked.

## 2026-12-27 22:44 IST | P6 Stage 3 | D-449 | 069b143

- D-449 complete. [Method](research/P6_field_passbands.md),
  [line centres](generated/P6_field_passbands.md), [follow-up](generated/P6_field_overlap.md)
  and [independent checks](audits/P6_field_passbands_review.md).
  Prior handoff 9eed7b3. Specifications archive c246dbc and follow-up
  6ffba06. Conditional coordinate check 069b143.
- Both fields retain a shared spectral uncertainty. The public UDS-2
  listing and the wider survey plan differ. No individual positions
  verified. Identity remains blocked. No detector or holdout changes,
  new field data or active research jobs. Use projects/Lenser.
  Leave AGENTS.md untracked.

## 2026-12-27 23:13 IST | P6 Stage 3 | D-450 | e93b480

- D-450 complete. [Spatial spectroscopy](research/P6_field_spectroscopy.md),
  [settings and examples](generated/P6_field_spectroscopy.md) and
  [independent review](audits/P6_field_spectroscopy_review.md).
  Prior handoff fe8aa90. Producer 20b6d14, archive c5a7438, report
  ac1cc37, omitted-light bound and report clarification e93b480.
- Published maps in AEGIS and UDS distinguish structure. Neither field
  supplied a verified bound on the relative positions of the required
  neighbours. Source identity remains blocked. No new field files, fits,
  detector changes or holdout access. No research jobs pending.
  Use projects/Lenser and leave AGENTS.md untracked.

## 2026-12-27 23:28 IST | P6 Stage 3 | D-451 | e69ea67

- D-451 complete. [Wider imaging](research/P6_field_outskirts.md),
  [independent review](audits/P6_field_outskirts_review.md) and
  [historical benchmarks](../README.md#image-classification-compared-with-ml4sci-deeplense).
  Previous handoff 23471b9. README generator and comparison test e69ea67.
- Calibration route closed on present evidence in AEGIS and UDS.
  Neither supplies simultaneous bounds for light missed around individual
  neighbours. No numerical tolerance chosen or new data acquired. No
  source assignment, detector change or holdout access. No running
  research jobs. Use projects/Lenser and leave AGENTS.md untracked.

## 2026-12-27 23:46 IST | P6 Stage 3 | D-452 | 958b875

- D-452 records review complete. [Evidence and unresolved work](research/P6_D452_scope.md)
  and [comparison and conference plan](research/P6_D453_plan.md).
  D-451 checkpoint 958b875. Owner prioritizes a defensible model gain.
  No decision to defer Stage 3 or advance to Phase 7.
- The reliability study is audited. No matched external superiority
  claim. Independent development groups remain unqualified. D-451
  closes the current imaging route. No new experiment, data retrieval,
  model changes, holdout access, submission or pending research job.
  Use projects/Lenser and leave AGENTS.md untracked.

## 2026-12-28 10:36 IST | P6 Stage 3 | D-453 | e10ff6e

- D-453 complete at parent e10ff6e. [Comparison and decision](research/P6_D453_comparison.md)
  and [independent checks](audits/P6_D453_review.md). Keep the superior-model
  objective. No matched performance gain established. Native on selected
  disks used clean simulator pixels. An image-only version requires review.
- Stop before compute. [Independent groups](generated/P6_field.md) remain
  unqualified. No new data, selected sources, model changes, measurements,
  research jobs, submissions or holdout access. Work in projects/Lenser.
  Leave AGENTS.md untracked.

## 2026-12-28 10:58 IST | P6 Stage 3 | D-454 | cf8027f

- D-454 complete. [Targeted evidence review](research/P6_field_capacity.md),
  [minimum coverage needed](generated/P6_field_capacity.md) and
  [independent checks](audits/P6_field_capacity_review.md). Prior checkpoint
  faac7e6. Generator cf8027f. Both fields and some deblended rows
  beyond strict repeat support are necessary for the current roster.
- No new groups qualified. No field rescreen, raw catalogue download,
  new survey data, model change, training, submission or v3 access.
  The comparison in D-453 remains untested. No active research jobs.
  Use projects/Lenser and leave AGENTS.md untracked.

## 2026-12-28 11:12 IST | P6 Stage 3 | D-455 | 7492162

- D-455 complete from 7492162. [Spectral evidence and exclusion test](research/P6_field_spectral_overlap.md),
  [independent review](audits/P6_field_spectral_overlap_review.md) and
  [exact interval calculation](../src/lenser/spectral_overlap.py).
  Some studies resolve separate emitters. None reviewed establishes
  ownership of the required optical patches beyond strict repeat support.
- No group qualified. Algebraic fixtures only. No raw catalogues,
  galaxy measurements, field screen, model run, detector change,
  submission or v3 access. No active research job. Use projects/Lenser
  and leave AGENTS.md untracked.

## 2026-12-28 11:34 IST | P6 Stage 3 | D-456 | 02f8c62

- D-456 complete from 8e396de. [Design and evidence](research/P6_comparison_budget.md),
  [calculation](generated/P6_comparison_budget.md), [audit](audits/P6_comparison_budget_review.md)
  and [next plan](research/P6_D457_plan.md). Generator 02f8c62.
  Optimizing the error allocation lowers the illustrative cost but the
  strict cutoff may erase weak hits. No sample or threshold adopted.
- No groups qualified, detector unchanged, v3 sealed. No field scan,
  acquisition, training or submission. No active research job. Use
  projects/Lenser. Keep AGENTS.md untracked.

## 2026-12-28 11:56 IST | P6 Stage 3 | D-457 | 7f31570

- D-457 complete from a33b705. [Conditional power](research/P6_comparison_power.md),
  [calculation](generated/P6_comparison_power.md), [review](audits/P6_comparison_power_review.md).
  Generator 7f31570. Additional controls can help, but matching false
  alarm rates alone cannot protect correct hits across cutoff gaps.
  No actual slopes or gains measured. No training, downloads, group
  selection or v3 access. Keep AGENTS.md untracked in projects/Lenser.

## 2026-12-28 12:00 IST | P6 Stage 3 | D-458 | 4846980

- D-458 complete from 4846980. [Direct pilot design](research/P6_localization_pilot.md),
  [analytic implementation](../src/lenser/localization_pilot.py) and
  [independent review](audits/P6_localization_pilot_review.md). A paired
  adverse comparison can bound threshold sensitivity without assuming
  a slope. No pilot data, estimates, model changes, acquisition or v3
  access. No new group qualified. No active research job. Keep AGENTS.md
  untracked and work in projects/Lenser.

## 2026-12-28 12:23 IST | P6 Stage 3 | D-459 | b45a09c

- D-459 complete from 4f0cc02. [Research Director’s Report](research/P6_D459_director.md),
  [geometry calculation](generated/P6_D459_geometry.md) from b45a09c,
  [review](audits/P6_D459_review.md) and [unsent request](upstream/D459_reference_request.md).
  BLOCKED in P6 Stage 3. EGS and UDS studies illustrate confusion between
  knots and neighbours. Neither establishes independent ownership and
  position errors. BUFFALO has release terms but lacks the required
  validation in the reviewed records. No groups admitted, detector
  changes, threshold revisions, data acquisition, outreach, active
  experiment or sealed access. Work in projects/Lenser. Leave AGENTS.md
  untracked. This is an evidence stop.

## 2026-12-28 14:45 IST | P6 Stage 3 | D-459 verification | b45a09c

Completed the interrupted [audit](audits/P6_D459_review.md) and
[claim boundary](claims.md#d-459--claim-boundary). No change to
the earlier evidence stop. The next useful input is the licensed
independent component record specified in the [unsent draft](upstream/D459_reference_request.md).
No new source assignment, model change or sealed access.

## 2026-12-28 15:41 IST | P6 Stage 3 | D-459 source follow-up | ac121b4

- D-459 source follow-up from ac121b4. [Atlas check](research/P6_D459_source_check.md)
  and [review](audits/P6_D459_review.md#source-follow-up-from-ac121b4).
  BLOCKED. MUSE Lensing Clusters records decisions before consensus.
  Retention of pre-merge candidates and independent labels remains
  unverified. No new sources, training, geometry run, sealed access
  or outreach. No research job running. Keep AGENTS.md untracked.

## 2026-12-28 16:02 IST | P6 Stage 3 | D-460 | 784f264

- D-460 from 142fbb9. [Position test](generated/P6_counterimage.md) and
  [checks](audits/P6_counterimage_review.md). Owner permits exploratory
  public data use as supplied. No outreach. A more flexible potential
  reduced set error but lost close matches and added unmatched images.
  All models touched parameter limits. Separate from D-459, which stays
  blocked. No holdout access, independent group credits or change to
  the detector. Local table path in the review. Leave AGENTS.md alone.

## 2026-12-28 16:06 IST | P6 Stage 3 | D-461 | 41cbcc6

- D-461 [comparison](generated/P6_counterimage_metric.md) and [replay](audits/P6_counterimage_metric_review.md).
  Both MACS1206 objectives tested. Close matches recovered partly
  relative to the oval fit but set error and unmatched counts rose.
  STOP the position-only catalogue branch. No parameter sweep or
  detector change. Public data as supplied for exploration only.
  No contact, sealed access, training or independent source credit.
  Preserve both archives. Leave AGENTS.md untouched.

## 2026-12-28 16:27 IST | P6 Stage 3 | D-462 | 03f4ee0 base

- D-462 from 03f4ee0. [Eligibility decision](research/P6_D462.md),
  [capacity check](generated/P6_public_sample.md) and [audit](audits/P6_D462_review.md).
  BLOCKED. The selected quasar sample cannot fill geometry. The Hubble
  parallel field lacks independent component evidence. No qualified
  groups added. No science data acquisition, geometry or detector run,
  outreach, retired-scene reuse or sealed access. No pending GPU job.
  Leave AGENTS.md untracked.

## 2026-12-28 16:30 IST | P6 Stage 3 | D-462 review | 85b3bf3

- D-462 review complete at generator `85b3bf3`. ICRS replay agrees
  with the initial numerical result. Use [v2](../results/p6/s3_public_sample_v2.json).
  Keep v1 as history. Before future geometry tests, require shared
  coverage across mappings on the same draws. The approval stop stands.

## 2026-12-28 17:01 IST | P6 Stage 3 | D-463 | 75a5c35

- D-463 from `a50b297`. **BLOCKED.** [Field capacity](generated/P6_muse_fields.md),
  [decision](research/P6_D463.md), [independent review](audits/P6_D463_review.md).
  The parent survey cannot supply the independent groups needed for
  geometry even under generous assumptions. Overlapping samples add
  no credit. Physical identities and annotation rights remain unverified.
  Producer `f510bc2`, archive `499a9b9`, report and cache fix `75a5c35`.
  The reviewer repeated the displaced-pointing test after the fix.
  Metadata only. No image intake, geometry, model change, GPU job,
  outreach or holdout access. Leave AGENTS.md untracked.

## 2026-12-28 17:28 IST | P6 Stage 3 | D-464 | 101125c

- D-464 from `72edb20`. **BLOCKED for geometry.** [Decision](research/P6_D464.md),
  [observation overlaps](generated/P6_frame.md), [observation ID check](generated/P6_frame_links.md),
  [independent audit](audits/P6_D464_review.md). `516666b` locks the frame.
  `d215180` holds the product graph. `2988357` holds the separate review
  sensitivity. Shared MUSE observation IDs join some product blocks.
  Use the smaller linked count. Nominal capacity leaves geometry open
  but cannot establish qualified hosts. Even granting every intact
  linked block, this frame cannot fill geometry plus evaluation.
  No host selection, new science data, detector work, GPU, outreach or
  holdout access. Local payload replay matched. Leave AGENTS.md untracked.

## 2026-12-29 00:12 IST | P6 Stage 3 | D-465 | b9f8a19

- D-465 from `22284de`. **BLOCKED for geometry.** [Evidence and rights](research/P6_D465.md),
  [distinct block reach](generated/P6_identity_reference.md) and
  [independent audit](audits/P6_D465_review.md). The listed observation
  keys fall short even under generous programme matching. Broader
  releases do not establish independent component identity and F814W
  light ownership. No groups admitted. Unmatched blocks remain unknown.
  Producer `8a948aa`, archive `6f59cd8`, replay `6b9fd58`, guarded
  publication extraction `b9f8a19`. No data intake beyond public
  documentation, population selection, detector change, GPU, outreach
  or holdout access. Leave AGENTS.md untracked.

## 2026-12-29 00:36 IST | P6 Stage 3 | D-466 | 2cb2da7

- D-466 from `4c1d1f2`. **BLOCKED for reference use and geometry.**
  [Decision and conditional pilot](research/P6_D466.md),
  [ancestry](generated/P6_refsdal_ancestry.md), [review](audits/P6_D466_review.md).
  Reader `2cb2da7` traces the Refsdal block from the pinned archives.
  Separate UVIS visits exist. The published reconstruction does not
  establish independent ownership of overlapping F814W light. No new
  groups or detector result. Reviewers accepted the revised pilot as a
  design only. [Expert question for owner review](research/P6_D466.md#one-expert-question-for-owner-review-only).
  No acquisition, outreach, training, GPU or holdout access. Leave
  AGENTS.md untracked.

## 2026-12-29 01:02 IST | P6 Stage 3 | D-467 | bd023c5

- D-467 from `5fbdbf5`. **BLOCKED for foreground measurement and geometry.**
  [Spectral evidence and test](research/P6_D467.md) ·
  [Independent review](audits/P6_D467_review.md).
  VLT/X-shooter OB2 shows foreground light between S1 and S2. Hubble
  information enters the published extraction and galaxy light can
  enter the offset sky. [Code](../src/lenser/foreground_share.py)
  introduced in `bd023c5` bounds a common-aperture fraction given
  independent contrast and colour intervals. No Refsdal fraction,
  position, new group or detector improvement measured. No acquisition,
  outreach, training, GPU or holdout access. Leave AGENTS.md untracked.

## 2026-12-29 05:56 IST | P6 Stage 3 | D-468 | 8f29290

- D-468 from `4c12641`. **PASS for the OB2 metadata inventory. BLOCKED
  for independent photometry and geometry.** [Evidence and decision](research/P6_D468.md) ·
  [Computed inventory](generated/P6_refsdal_ob2.md) · [Review](audits/P6_D468_review.md).
  The VIS pairs share acquisition and flux calibration. The nominal slit
  positions disagree with the paper coordinate across the slit. The
  linked acquisition filters differ from the paper description. No
  independent sky or extended-light throughput bound. No missed target
  inferred. Producer `9f59596`, result `dc284ba`, reader `8f29290`.
  Metadata only. No pixels, GPU, outreach or holdout access. Leave
  AGENTS.md untracked.

## 2026-12-29 12:58 IST | P6 Stage 3 | D-469 | 7b57b1b

- D-469 from `0a339d3`. **PASS for the calculation. BLOCKED
  for actual slit alignment.** [Decision](research/P6_D469.md) ·
  [Counts and offsets](generated/P6_refsdal_registration.md) ·
  [Review](audits/P6_D469_review.md). The shared candidates with measured
  motion all fall on the same side of the nominal slit centre. Padding
  does not supply independent groups around it. No shift-only substitute.
  The exposure filter history, slit transfer and extended-light tolerance
  are unresolved. No new source, detector change or score.
  Protocol `41d46d1`, producer `9380839`, archive `f42b3e6`, reader
  `fcff370`, added tests `3015717`, final reader `7b57b1b`. Used header metadata
  and public Gaia rows. No pixels, spectra, GPU, outreach or holdout
  access. Keep AGENTS.md untracked.

## 2026-12-29 13:36 IST | P6 Stage 3 | D-470 | c05a653

- D-470 from `837dfc6`. **Close Refsdal registration. BLOCKED for
  independent sky placement.** [Decision](research/P6_D470.md) ·
  [Exposure ledger](generated/P6_refsdal_calibration.md) ·
  [Review](audits/P6_D470_review.md). The science pairs share internal
  flexure masters. Mirror settings change, but no independent record
  bounds the slit on the sky at every nod and wavelength. Preserve
  the differing shift fields and the z′ versus published R discrepancy.
  Producer `4f149ef`, metadata `5beeea5`, reader `8edd6c2`, final
  parent checks `c05a653`. Previous results preserved. No new source,
  detector change, score, science pixels, GPU, outreach or holdout access.
  Keep AGENTS.md untracked.

## 2026-12-29 13:45 IST | P6 Stage 3 | D-470 replay | ab0c191

- Fixed a platform-dependent comparison after the Linux replay failed
  at `e74e53d`. The pinned metadata and report are unchanged. Both
  local replays and focused tests passed. Refsdal remains closed.

## 2026-12-29 18:42 IST | P6 Stage 3 | D-471 proposal | 70b9c4e

- Reviewed D-470 through its portability follow-up, D-453, D-459 and
  prior blind-search failures. Refsdal closed. Coma deferred.
- [Design](research/P6_D471.md) and [independent review](audits/P6_D471_review.md).
  Source-specific training rival versus a swap. Count calculations,
  cited records and focused checks passed. No detector result.
- Wait for implementation and fixture approval. Full screen needs its
  own decision. No source credit, no new images or GPU and v3 sealed.

## 2026-12-29 19:26 IST | P6 Stage 3 | D-471 fixture registration | 0f6448e

- GPU permission for excluded fixtures only. Registered and pushed
  `d471-fixture-v1` before submission. All static reviewers cleared
  the corrected implementation. Clean suite and registration CI passed.
- Existing job `srijeetbanerjee/lenser-d471-fixture-v1` v1 queued.
  Retrieved the private script and verified its bytes against the
  deployment. No attached data. Wait for receipt, do not resubmit.
  Keep the [stop rules](research/P6_D471_fixture.md) and v3 seal.

## 2026-12-29 19:51 IST | P6 Stage 3 | D-471 queue restart | 95b0284

- At owner request, stopped the queued submission. Both Kaggle Active
  Events and the version-specific status confirmed cancellation before
  replacement. No execution observed. Reused the same package for v2.
  Both private code and metadata retrievals match byte for byte.
  No scientific retry or draw replacement. Full training stays blocked.

## 2026-12-29 23:07 IST | P6 Stage 3 | D-471 Mac fixture complete | ec1ed4c

- Both queued versions cancelled. Registered the owner-directed Mac
  amendment at `1521704` before the sole execution. Engineering
  receipt at `9821885`, arithmetic checks at `3d9f5b3` and `ec1ed4c`.
- [Local parity passed](generated/P6_D471_fixture.md). Independent
  checks agreed. [Warning caveat](audits/P6_D471_fixture_review.md#mac-receipt-review).
  No detector improvement measured. No CUDA result. Do not repeat.
- Preserve v3, prior results and the real-source gates. Stop before
  training. Review independent arithmetic, leakage, rights and
  projected resources before requesting approval.

## 2026-12-29 23:52 IST | P6 Stage 3 | D-471 numerical prerequisite BLOCKED | a878c91

- Registration `8bf774f` preceded [the fixed control record](generated/P6_D471_numerics.md).
  Arithmetic passed. The frozen acceptance path admitted failed
  detector fits and nonfinite raw gradients in deliberate controls.
  [Independent review](audits/P6_D471_numerics_review.md) confirmed
  the stop and the limits of historical inference.
- No device launch, training, scientific draw or holdout access. Leave
  the old jobs and fixtures closed. Review a separate guard for every
  attempted fit and raw derivatives before any further computation.

## 2026-12-30 00:25 IST | P6 Stage 3 | D-471 fixed safety pass | 6692240

- From `30a90cf`, registered `d471-numerical-safety-v1` at `1d484cb`
  and archived only the fresh fixed controls at `6692240`.
  [Evidence](generated/P6_D471_safety.md) · [Independent review](audits/P6_D471_safety_review.md).
  Rejected all invalid attempts as specified. Valid parity held.
  Preserved the frozen path, prior failure and recurring matrix warnings.
- No training, deployment, scientific draws, holdout access or measured
  model gain. All panels closed. Wait for owner approval of the
  [separate readiness check](research/P6_D471_screen_request.md).

## 2026-12-30 07:12 IST | P6 Stage 3 | D-471 hardware readiness blocked | fb4d6d4

- From `4f68161`, registered `d471-readiness-v1` at `679cb14` and
  verified the private Kaggle return with `46d200e`. [Evidence](generated/P6_D471_readiness.md)
  · [Audit](audits/P6_D471_readiness_review.md). Queue and resource
  limits held. The service completed, but Paired failed CPU/GPU update
  parity despite agreement at the loss and logit derivative.
- Closed without retry. No scientific sample, saved model, full fitting
  cost, trained comparison or holdout access. Any new investigation
  needs separate approval. Keep the original thresholds and budget.

## 2026-12-30 08:05 IST | P6 Stage 3 | D-471 diagnostic closed | 80a46f3

- From `78b01a1`, registered `219d841`, verified with `786e57e`,
  archived `80a46f3`. [Measurements](generated/P6_D471_backward.md)
  · [Review](audits/P6_D471_backward_review.md). The bias reduction
  discrepancy persists on shared inputs. Other derivative comparisons
  exceed the conditional error model. Independent reviews agree that
  attribution remains unresolved. The original readiness failure stands.
- No new readiness run, scientific data, detector change, training or v3
  access. No pending job. Preserve the full charges and frozen gates.

## 2026-12-30 20:47 IST | P6 Stage 3 | D-471 execution evidence | 78e6f99

- From `bd9fb7c`, read-only arithmetic `16e8e85`, reviewed evidence
  `78e6f99`. [Evidence](generated/P6_D471_execution.md) · [Independent
  review](audits/P6_D471_execution_review.md). No executed-plan metadata
  or true excess locations recovered. No change to either closed verdict.
- Registered one [conditional primitive proposal](research/P6_D471_primitive_plan.md)
  and a [separate transparent design](research/P6_D471_transparent_plan.md).
  Stop for approval. Live instrumentation and joint cost feasibility
  remain unverified. No new compute reservation, training or v3 access.

## 2026-12-30 21:09 IST | P6 Stage 3 | D-471 capture NO-GO | 9b24738

- From `440be5d`, [archive budget reader](generated/P6_D471_budget.md)
  `6b6d1a0`, [reviewed decision](research/P6_D471_capture.md)
  `9b24738`. [Independent review](audits/P6_D471_capture_review.md).
  Close the primitive. Exact hosted observer and permissions unverified.
- Stop for separate approval of one isolated transparent dW cost test.
  Joint budget conditional, stored-update discrepancy preserved. No
  benchmark implementation, GPU charge, readiness, training or v3 access.

## 2026-12-30 22:03 IST | P6 Stage 3 | D-471 queue cancellation | cab8db0

- `a06d091` → [registered isolated dW test](research/P6_D471_dw.md)
  `652df3b` → verifier `9ffb8a5` → [receipt](generated/P6_D471_dw.md)
  `cab8db0`. [Independent audit](audits/P6_D471_dw_review.md).
- One submission. Confirmed cancellation within the queue limit. No
  measured device timing. Full project reservation debited. Poller
  stopped manually after acknowledgement. No outstanding job, retry,
  training or holdout access. Stop pending separate authorization.

## 2026-12-31 08:28 IST | P6 Stage 3 | D-471 isolated GPU cost measured | eafd6c7

- `d8449c3` → [registration](research/P6_D471_dw2.md) `d1bcdf8` →
  reader `2c9bf50` → [measurements](generated/P6_D471_dw2.md) and
  [independent review](audits/P6_D471_dw2_review.md) `eafd6c7`.
- COMPLETE within both deadlines. BELOW_CEILING for the single
  filter derivative. Fixed controls passed. Full debit applied.
  Receipt preserves the inventory discrepancy and matching transfers.
  Stop. Full cost unknown, prior readiness failed, no authorization
  for another job or training. Scientific endpoints and v3 unchanged.

## 2026-12-31 08:58 IST | P6 Stage 3 | D-471 NO-GO and D-472 paper design | 88272c5

- `182a958` → offline calculation `8f8c6c9` → archive and QR
  clarification `bf75bc8` → [decision](research/P6_D471_close.md),
  [report](generated/P6_D471_close.md) and [review](audits/P6_D471_close_review.md).
- Staged rounding accounts for the saved failing Kaggle examples.
  Full attribution and a complete affordable schedule remain unsupported.
  No full-graph readiness, new device use, training or localization result.
- [D-472 proposal](research/P6_D472_proposal.md) awaits separate approval
  for fixed algebra and cost checks only. Preserve all real-data gates,
  the original scientific endpoints and sealed v3.

## 2026-12-31 22:52 IST | P6 Stage 3 | D-472 algebra passed, CPU screen blocked | cf7df66

- `2998681` → literature metadata `90a2d8d` → [registration](research/P6_D472_cpu.md)
  `d472-fixed-cpu-v1` at `e0a1df1` → receipts `ceeb09d` →
  [reader](../scripts/s3_d472_report.py) `c510e4d` →
  [reconciliation](../results/p6/s3_d472_review_v1.json) `47f5719` →
  [report](generated/P6_D472.md) and [audit](audits/P6_D472_review.md).
- The registered single CPU attempt completed before the interruption.
  Reviewed the receipts without replaying it. The learned path fits the
  plan but the protected comparison with overhead exceeds the joint
  budget. Full screen NO-GO. No new science or GPU work. Holdout sealed.
- [D-473 scheduling proposal](research/P6_D472.md#one-alternative-for-separate-approval)
  awaits separate approval. No retries or automatic advancement.

## 2026-12-31 23:20 IST | P6 Stage 3 | D-473 schedule fits the artificial workload | 0c43313

- `fca58c8` → [tagged protocol](research/P6_D473_cpu.md) `d89642b` →
  [measurements](../results/p6/s3_d473_cpu_v1.json) `88ac2ef` →
  [reader](../scripts/s3_d473_report.py) `6636426` →
  [ledger](../results/p6/s3_d473_review_v1.json) `cf0558f` →
  [report](generated/P6_D473.md) and [audit](audits/P6_D473_review.md).
- Single CPU check consumed. Exact serial and reversed assignment
  agreement. Scheduling GO. Full scientific screen NO-GO. No GPU,
  scientific inputs, learner training, real observations or v3 access.
- [D-474](research/P6_D474_request.md) pending separate approval for
  excluded physical controls only. No automatic follow-up or retry.

## 2027-01-01 10:41 IST | P6 Stage 3 | D-474 closed during startup | 81d4b5f

- `0d63a80` → `d474-physical-cpu-v1` at `e69b85d`, verified on
  GitHub before the single execution. [Archive](../results/p6/s3_d474_review_v1.json)
  `4eecc31` and [ledger](generated/P6_D474.md) with
  [review](audits/P6_D474_review.md) and [evidence table](generated/P6_D474_evidence.md).
- NO-GO. The private configuration root was absent. Strict warnings
  stopped startup before fixture generation. Full debit, no parity
  timing, no training or scoring, no holdout or observational work.
- Keep receipts private where indicated. No retry. The [smallest
  proposed action](research/P6_D474.md#smallest-next-decision) is an
  environment-only check subject to new approval and registration.

## 2027-01-01 15:37 IST | P6 Stage 3 | D-475 closed at protected timeout | ee80e21

- `3c11dc2` → `d475-startup-v1` at `a9a9b97` → `32601cc` →
  `d475-physical-v1` at `9001a57` → `1f97985` → `a594006`.
  [Review](audits/P6_D475_review.md) · [Resource ledger](generated/P6_D475.md).
- Isolated imports, excluded circular controls and serial records
  passed. The first simultaneous dispatch exceeded the live ceiling.
  Physical schedule and scientific screen NO-GO. All charges stand.
  No retry, further draws, training, GPU, real data or v3 access.
- [Anonymous draft](research/P6_D475_outline.md) with a separate
  [evidence key](generated/P6_D475_evidence.md). Keep the untested
  detector outside empirical claims. No approval for circulation.

## 2027-01-01 16:10 IST | P6 Stage 3 | D-476 design only · NO-GO | a7f0b2e

- `8e46c65` → `46fcfc2` → `a7f0b2e` · `d476-external-design-v1`.
  [Decision](research/P6_D476.md) · [Audit](audits/P6_D476_review.md)
  · [Ledger](generated/P6_D476.md).
- Retained the full core protocol and locked external comparisons before
  any outcomes. Classification rights and physical identities unresolved.
  No evidence of executable cost or parity for the full blind comparison.
  No D-475 retry, new scoring, GPU, intake or v3 access.
- [Anonymous drafts](generated/P6_D476_manuscript.md) and
  [coverage figure](generated/P6_D476_coverage.svg) use earlier results.
  Require separate owner approval after all execution gates clear.
