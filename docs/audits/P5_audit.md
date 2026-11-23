# P5 audit: the 19 confirmatory tests, secondary families S1-S4 and the descriptive analyses

Date: 2026-11-23 17:00 IST. Reviewer: independent sub-agent (given only the repo path, the phase goal and the
checklist). Reviewed: commit `4ea8c08` (outputs), computed at `b85b616`. Outputs: `results/p5/confirmatory_v1.json`,
`results/p5/secondary_v1.json`, `results/p5/descriptive_v1.json`. Inputs: `results/p5/predict_v1.json` and its 315
logits files, the final-training results and validation logits, the six information runs.

Method. All recomputation was done with the reviewer's own code in a scratch directory outside the repo (numpy, scipy,
scikit-learn; no `lenser` analysis function), reading the raw logits (`.npz`), the sealed block files and the
information JSONs. Exceptions, stated: the simulator (`lenser.data.iter_sim_split_blocks`) was used to re-render 1,000
R0 training images per class for an independent lensing-blind floor, and `scripts/p3_information.py` was re-run on 4
F5 images (output in scratch) to spot-check information run a2. Worker processes: at most 4. The tree stayed clean;
this file is the only file written in the repo. One read-only network call was made at the start (`git ls-remote
--tags origin`, to confirm the tags are on GitHub) before the no-network constraint was noticed; nothing was sent.

Results in one line: every one of the 19 point estimates, all 90 per-seed estimates, the temperatures, the Holm
values, 16 secondary numbers, 15 descriptive numbers and the blind floor reproduce. Ordering, seals, provenance and
leakage checks pass. No FAIL in the computation. Two FAILs concern the *reading* of supported tests (P-4, P-6): the
mechanism the plan attaches to them is not what the data show. These must not reach the paper in that form.

## Claim table

| # | Claim | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | `prereg-v1` (a173c27, 21 Nov 16:24 IST) and `-a1`..`-a4` (f76a716, 29ef423, 960e4e8, 3c55584) are a linear chain before `models-frozen-v1` (9b66269, 22 Nov 19:42 IST), which is strictly later | `git rev-list`, `git merge-base --is-ancestor` | PASS | Chain checked pairwise. Remote tags point at the same commits (ls-remote). |
| 2 | All three outputs are clean, written by the registered scripts at `b85b616`, which descends from `models-frozen-v1`; `4ea8c08` only adds the three results files | provenance blocks; `git diff --stat b85b616 4ea8c08` | PASS | `git_dirty` false, entry points tracked and clean. Created 10:33, 10:36, 11:14 UTC on 23 Nov. |
| 3 | Every input is clean and registered: predict at 9b66269 (`p5_predict.py`); training at a173c27 (`kaggle/jobs/p4_final_v1/job.py`); info a1, a2, b at a173c27, c, d, e at b159d61 (descends from `prereg-v1`), each by `scripts/p3_information.py` with its config equal to the version at `prereg-v1` | the seven provenance blocks; `git show prereg-v1:configs/p4_info_sealed_v1_*.yaml` | PASS | Every information run was created after the tag (first one 16:28 IST). The SHA-256 of predict, training and the six information files equal `results.inputs` of the outputs. |
| 4 | Configs used equal their tagged versions: family, ladder, final-models, lensing-blind spec at `prereg-v1`; secondary at `prereg-v1-a1` (and `-a2`); descriptive at `models-frozen-v1` | `git show <tag>:<file>` vs HEAD and provenance `config` | PASS | Byte-identical at tag, HEAD and working tree; provenance configs equal the files. |
| 5 | Every rung was opened through `open_sealed_set` | `logs/p5_evaluate_v1.log` (8 rungs), `logs/p5_secondary_v1.log`, `logs/p5_descriptive_v1.log` (21 each) | PASS | All say "opened and verified (7500 rows)". `p5_predict.py:71,76` uses `open_sealed_set` and `frozen_model_path` (audited earlier). |
| 6 | Prediction rows are the sealed rows | 120 logits files (3 archs x 5 seeds x 8 confirmatory rungs) vs sealed block JSONs | PASS | Reviewer re-hashed every block JSON of the 8 rungs against `SEAL.json` and the image `.npy` of R0, F2_noise_x2, F1_psf_0.45, F3_lens_large, F5_pyhalo_0.025; labels and lens ids of all 120 files equal the sealed rows exactly. |
| 7 | No leakage: training and validation images are disjoint from every sealed image | `results/p4/final_data_hashes_v1.json`, `data/sealed/*/block_*.json` | PASS | 90,000 train + 9,000 val hashes vs 157,500 sealed (142,500 distinct; the 15,000 repeats are the F5 classes bit-identical to R0): overlap 0 and 0. |
| 8 | Temperature scaling (P-5) is fitted on R0 validation only; the ensemble gets one temperature on its pooled log-probabilities, each member its own | `scripts/p5_evaluate.py:152-170`; `confirmatory_v1.json` `temperatures` | PASS | Reviewer's own bounded fit on the validation logits gives 0.90792, 1.09138, 1.04446 (ensembles) and all 15 member values, equal to 1e-8. No sealed data enter the fit. |
| 9 | C2: share of F5-fiducial cdm images with refit S/N < 3 is 0.9984 (2,496 / 2,500, 0 dropped); exact one-sided binomial | `confirmatory_v1.json`; a2 JSON | PASS | Recomputed. Exact log10 p = -740.4: the stored 0.0 is float underflow, not an error (L1). Replication on fresh images as the plan says. |
| 10 | P-1 resnet18_scratch: vortex accuracy 0.9692 -> 0.1876 (b 1963, c 9), gap change +0.3325 | same | PASS | Recomputed exactly. McNemar p underflows to 0; IUT p = gap bootstrap p (floor). |
| 11 | P-1 resnet18_pt: 0.9848 -> 0.0760 (b 2273, c 1), gap +0.3811 | same | PASS | Exact. |
| 12 | P-1 vit_tiny: 0.9752 -> 0.0620 (b 2291, c 8), gap +0.1781 | same | PASS | Exact. |
| 13 | P-2 resnet18_scratch not supported (-0.2089, CI -0.242 to -0.177) | same | PASS | Exact; 0 of 1,000 reviewer resamples positive. |
| 14 | P-2 resnet18_pt not supported (-0.1839) | same | PASS | Exact; 0 of 1,000 positive. |
| 15 | P-2 vit_tiny not supported (-0.4172) | same | PASS | Exact; 0 of 1,000 positive. The opposite direction is clear but was not tested (M4). |
| 16 | P-3 resnet18_scratch: AUC(refit) - AUC(oracle) = +0.2044 over 26,000 rows | same | PASS | Rows as the plan says: R0 + 3 F3 rungs x 5,000, 3 F2 rungs x 2,000 (first 1,000 per class); 0 non-finite. AUCs 0.7596 vs 0.5552. Reading: M1. |
| 17 | P-3 resnet18_pt: +0.1660 | same | PASS | Exact (0.7680 vs 0.6020). |
| 18 | P-3 vit_tiny: +0.2456 | same | PASS | Exact (0.7917 vs 0.5460). |
| 19 | P-4 resnet18_scratch: G_cdm(F5) - G_cdm(R0) = +0.6875 | same | PASS (computation) | Exact. But see row 38 and H2: the predicted-cdm set on F5 holds 78 images, none truly cdm. |
| 20 | P-4 resnet18_pt: +0.7366 | same | PASS (computation) | Exact; 39 predicted-cdm images on F5, 0 true cdm. |
| 21 | P-4 vit_tiny: +0.7065 | same | PASS (computation) | Exact; 63 predicted-cdm images on F5, 0 true cdm. |
| 22 | P-5 resnet18_scratch: temperature-scaled vortex gap on F3-large +0.3403 | same | PASS | Exact to 2e-10 (temperature fit tolerance). Raw (unscaled) gap 0.3286 (M2). |
| 23 | P-5 resnet18_pt: +0.3781 | same | PASS | Raw gap 0.3862. |
| 24 | P-5 vit_tiny: +0.1730 | same | PASS | Raw gap 0.1788. |
| 25 | P-6 resnet18_scratch: AUC(snr_prior) - AUC(confidence) = +0.1642 (0.7078 vs 0.5436, 5,000 rows) | same | PASS (computation) | Exact, including the per-class AUCs. Reading: row 39 and H1. |
| 26 | P-6 resnet18_pt: +0.1962 | same | PASS (computation) | Exact. |
| 27 | P-6 vit_tiny: +0.0564 (CI 0.040 to 0.072) | same | PASS (computation) | Exact. Small effect (L4). |
| 28 | Holm over 19 tests; supported tests have p_holm 0.0018 and C2 has 0 | `confirmatory_v1.json`; `src/lenser/stats.py:56-64` | PASS | Sorted p: C2 = 0 (underflow), then 15 tests at the bootstrap floor 1/10,001, then 3 x P-2 at 1. Holm: 19 x 0 = 0 for C2; 18 x 1/10,001 = 0.0017998 for the next, and the running maximum keeps that value for ranks 3-16 (17x, 16x ... 4x the same p are smaller). P-2: 1. All 15 floors are below their Holm levels (largest needed 0.05/4). Correct. |
| 29 | The bootstrap floor is attained honestly | reviewer's own bootstrap, B = 1,000, own RNG, same strata and lens clusters | PASS | For P-1 (gap), P-3, P-4, P-5, P-6 of all three units: 0 of 1,000 resamples at or below 0, so the registered B = 10,000 giving 0 of 10,000 (p = 1/10,001) is consistent. Estimate / bootstrap SE ranges from 5.6 (P-5 vit) to about 50 (P-4, P-3), so the true p-values are far below the floor. A floor p is "p <= 1e-4", not an exact value. |
| 30 | Robustness rule (>= 4 of 5 members in the hypothesised direction; for P-1 both parts) | `confirmatory_v1.json` `per_seed` | PASS | All 90 per-seed estimates reproduced to 1e-5 (each member's own probabilities; own temperature for P-5). Every supported test is 5 of 5; for P-1 all 15 members also lose vortex accuracy. |
| 31 | Each test's code matches its definition in `docs/preregistration.md` §5 (direction, one-sided, rows, classes, rungs, ensemble vs member) | `src/lenser/evaluate.py:288-349`, `src/lenser/confirmatory.py`; plan lines 145-185 | PASS | C2 (cdm, F5, refit, < 3, P(X >= k)); P-1 (true-vortex McNemar AND vortex-prediction gap, IUT max); P-2 (difference of differences, axion minus cdm); P-3 (cdm+vortex, 7 rungs, lens-cluster bootstrap stratified by class); P-4 (cdm predictions, R0 -> F5); P-5 (ensemble scaled after pooling, F3-large, vortex predictions); P-6 (ensemble max-probability vs snr_prior, cdm+vortex, F3-large, all rows). One-sided p = (1 + not shown)/(B + 1) as §6. No mismatch. |
| 32 | Secondary: 16 numbers spot-recomputed | `secondary_v1.json` | PASS | S1 accuracy change scratch F1_psf_0.2 (-0.39853, b 3154); S1 AUGRC (+0.16945) and failure-AUROC (-0.26609) same rung; S1 NLL pt F3-large (+12.158); S1 Brier vit F5 (+0.64202); S1 NLL vit F7_hst (+2.1129); S2 equal-mass ECE scratch R0 (0.007847) and pt F3-large (0.54879); S3 P-1 F3-small pt (accuracy 0.11, gap +0.23888); S3 P-6 linear vit (+0.05614, 13.24% excluded); S3 P-3 prior pt (+0.21368); S4 counts 2,497 and 2,500. All equal. S1 uses B = 10,000 (A1), S3 one-sided (A2), S2 2,000 redraws. |
| 33 | Descriptive: 15 numbers spot-recomputed, incl. frozen-threshold selective accuracy and the ideal-observer ceiling | `descriptive_v1.json` | PASS | Frozen thresholds from R0 validation (0.980113, 0.997460, 0.990978); pt coverage / selective accuracy on R0 (0.79227 / 0.99848) and F3-large (0.68507 / 0.40697); vit selective accuracy and accuracy on F7_hst (0.63438, 0.42747); ceiling mean Phi(S/N/2) on F3-large cdm (0.998623) and R0 cdm (0.999996); non-linear share F3-large cdm (0.1384); scratch two-class accuracy F3-large cdm (0.555); vit flip share F3-large (0.64253); scratch worst group F3-large (no_sub, top theta_E tercile, 0.04333). All equal. |
| 34 | Lensing-blind floor: fitted on R0 TRAINING statistics only (digest-checked re-render), evaluated on sealed rungs; 0.7877 on R0 | `scripts/p5_descriptive.py:59-78,208-223`; `descriptive_v1.json` `blind_floor` | PASS | Code fits only on the re-rendered training split whose digest must equal the one at `prereg-v1`, and only predicts on sealed rungs. Independent replication (own features, scikit-learn, same penalty, 1,000 training images per class): R0 0.7865 (recall 0.90 / 0.64 / 0.82, repo 0.89 / 0.65 / 0.83), F3-large 0.366 (0.366), F5 0.574 (0.572), F2_x2 0.335 (0.334), F1_0.45 0.333 (0.333). 5-fold CV on R0 test alone: 0.785. Computed correctly; implications in H3. |
| 35 | Information values used by C2 are reproducible | a2 JSON vs reviewer re-run of `scripts/p3_information.py` on images 0-3 of F5_pyhalo_0.025 cdm | PASS | snr_oracle, snr_refit, snr_prior, snr_linear identical to 6 decimals (e.g. refit 0.0906, 0.4010, 0.3279, 0.0899; prior-aware 13.5, 12.6, 17.7, 10.1). |
| 36 | Information sources: F5 vortex values come from R0 only because the sealed vortex files are byte-identical | `confirmatory_v1.json` `information_sources` | PASS | Only `F5_pyhalo_0.025/axion` is "R0 (byte-identical)"; it is not used by any test (C2 is cdm only). |
| 37 | `n_missing_information` of P-3 (9,000) is the count of dropped non-finite rows | `src/lenser/evaluate.py:342,348` | UNCLEAR (Low) | 9,000 = the F2 lenses 1,000-2,499 outside the pre-stated subset (by design); the non-finite count is 0 (`information_counts`). The label suggests failed values. See L2. |
| 38 | Plan §5 reading of P-4: "models stay confident when they say cdm on images that carry no signal once the lens is refitted" | `docs/preregistration.md:164-168`; reviewer's composition check | FAIL (interpretation) | On F5 every true cdm image is predicted no_sub by all three ensembles (recall 0.000; mean confidence 0.99999); the models never say "cdm" on those images. G_cdm(F5) is the mean confidence of 39-78 unchanged R0 vortex images that are called cdm (precision 0). The statistic is positive for that reason only. Must not be described with the plan's gloss (H2). |
| 39 | Image-level reading of P-6: "the physical yardstick ranks the model's errors better than its own confidence" | `confirmatory_v1.json` `per_class`; reviewer's within-class analysis | FAIL (interpretation) | Within true cdm, confidence beats S/N for all three models (0.787 vs 0.679; 0.788 vs 0.621; 0.917 vs 0.720). Within true vortex both AUCs are below 0.5. The class label alone predicts correctness with AUC 0.80 / 0.83 / 0.95, higher than S/N's pooled 0.71 / 0.73 / 0.79. The pooled result is a between-class effect (H1). PASS as the registered pooled statistic. |
| 40 | No doc, README or paper states a P5 result beyond the evidence; hard rules 6 and 12 | `README.md`, `paper/main.tex`, `docs/claims.md`, `docs/HANDOFF.md`, `docs/decisions.md`, commit messages | PASS | No P5 result is stated anywhere yet (the only mentions are the run commands). No "first", "outperforms", "proves", "solves" about these results. |
| 41 | `make test` | full suite at HEAD | PASS | 595 passed, 1 skipped (network), 105 s. |

## Findings (ranked)

### High

**H1. P-6 is supported only as a pooled, between-class effect; within each class it does not hold.**
`docs/preregistration.md:174-185`, `src/lenser/evaluate.py:316-332`, `results/p5/confirmatory_v1.json` (P-6 `per_class`).
On F3-large the networks get most cdm images right (accuracy 0.79 / 0.71 / 0.96) and most vortex images wrong (0.19 /
0.08 / 0.06), and cdm images have higher prior-aware S/N (median 16.6) than vortex images (9.1). Any score that is
higher for cdm than for vortex "predicts correctness" in the pooled rows: the class label alone gives AUC 0.80-0.95,
more than the S/N's 0.71-0.79. Within true cdm, the model's confidence ranks its errors better than the S/N (all three
models). Within true vortex, both scores are worse than random (confidence 0.18-0.27, S/N 0.35-0.51): the more
confident the network, and the stronger the signal, the more likely it is wrong. Converting both scores to within-class
ranks gives AUCs of 0.52 / 0.54 / 0.52 for the S/N and 0.53 / 0.61 / 0.50 for confidence. The test was computed as
registered and the plan required the per-class AUCs exactly so that this is visible, so this is not a computation
FAIL; it is a FAIL of the natural reading ("the physical limit knows better than the network which images it gets
wrong").
*Fix:* report P-6 always beside its per-class AUCs, with one sentence: "the pooled advantage reflects that the
networks fail more often on the class with lower S/N; within each class the S/N does not rank errors better than
confidence for cdm, and neither ranks errors for vortex." Any within-class or rank-based version is post hoc and goes
in the labelled post-hoc section.

**H2. P-4 passes, but not for the reason the plan gives.**
`docs/preregistration.md:164-168`; `results/p5/confirmatory_v1.json` (P-4).
On F5-fiducial, all 2,500 true cdm images are predicted "no substructure" by every ensemble, with mean confidence
0.99999 and every one above the frozen abstention threshold. The set of images predicted as cdm shrinks from about
2,400 on R0 to 78 / 39 / 63 on F5, and those are R0-identical vortex images (plus one no_sub) that the models already
called cdm on R0. G_cdm(F5) is their mean confidence (0.67-0.73) minus a precision of 0. So the large P-4 value is a
by-product of cdm recall collapsing to zero, measured on a few dozen images that F5 did not change. The real failure on
F5 is on the other side: confident "no substructure" calls on true cdm images (gap on no_sub predictions about 0.50 for
all three, versus about 0.00 on R0; reviewer's computation, post hoc). In addition, for these images the flat-prior
refit S/N is tiny (about 0.1-0.4) but the oracle and prior-aware S/N are about 10-18: an observer who knows the
benchmark's fixed lens would still see the signal, so the networks' "no substructure" is wrong relative to that
yardstick and right relative to the lens-marginalised one.
*Fix:* report P-4 as "supported as defined" together with the composition of the predicted-cdm set (n, true classes),
and never with the gloss "confident cdm calls on signal-free images". Put the no_sub-side gap and the all-no_sub
prediction pattern in the post-hoc / descriptive section, with both yardsticks.

**H3. The lensing-blind floor (0.79 on R0) shows a strong non-lensing cue; the networks and the floor fail together.**
`docs/preregistration.md:235-238`; `scripts/p5_descriptive.py:208-223`; `results/p5/descriptive_v1.json` `blind_floor`.
The floor is computed correctly (fitted on R0 training statistics only, digest-checked; evaluated on sealed rungs;
replicated independently at 0.787). In R0 every lens is identical, so the extra mass of the substructure (benchmark
Model I adds it on top of a fixed main halo) shifts where the ring's light falls; a 15-number summary of brightness and
radial profile separates the classes at 79% (no single statistic does better than 45%: the cue is the combination of
inner radial-profile bins). Consequences: (a) the networks' 97-98% on R0 cannot be read as substructure detection; most
of the separability is available without any lensing model; (b) the floor and the networks collapse together and in
the same direction: at F3-large both fall to about 0.37-0.41; on F1 at 0.45-0.6 arcsec and on F7 the floor predicts
"cdm" for nearly every image (R4: 81-88% of images), and the ensembles call 90-100% of images "cdm" on those rungs and
on R4 at mean confidence 0.93-1.00; on F5 both have cdm recall 0.
This supports the shortcut reading of P-1 (the plan's own H2), but it is descriptive and correlational: it does not
prove which cue the networks use. (c) The confirmatory tests are about changes and calibration, so they remain valid as
tests; but P-3 and P-6 compare information yardsticks with a correctness that is itself largely shortcut-driven.
*Fix:* every accuracy table puts the blind floor beside the networks; the paper says plainly that on the benchmark the
classes are separable at 79% from global brightness statistics, and that the R0 accuracy is therefore not evidence of
learning substructure. A per-feature or saliency story is out of scope (plan §7 forbids saliency as evidence).

### Medium

**M1. P-3 is driven by differences between rung/class strata, not by ranking images within them.**
`docs/preregistration.md:155-163`; `src/lenser/evaluate.py:333-348`.
A score equal to each (rung, class) stratum's accuracy predicts correctness with AUC 0.91-0.95, far above either S/N.
Within strata the sign varies: on R0 vortex the refit S/N is much worse than the oracle (-0.55 to -0.71), on R0 cdm
better (+0.17 to +0.21), on F3 rungs small and mixed (-0.03 to +0.12); several F2 strata are undefined (all wrong).
So P-3 shows that the refit S/N falls where the networks fail (on harder rungs and the harder class) more than the
oracle S/N does. It does not show that the refit S/N picks out the individual failed images. *Fix:* say so in the
paper; a per-stratum table is post hoc descriptive.

**M2. P-5 is nearly implied by P-1 and says little about temperature scaling.**
`docs/preregistration.md:169-172`. The ensembles' R0 temperatures are 0.91, 1.09, 1.04 (R0 validation is already
calibrated), so scaling moves the vortex gap on F3-large by at most 0.012 (0.329 -> 0.340, 0.386 -> 0.378, 0.179 ->
0.173). The correct reading is "a temperature fitted in distribution does not remove shift-induced overconfidence",
which is close to automatic once the gap has grown (P-1). It says nothing about condition-aware temperatures (P6 fix 5).

**M3. C2 is about the lens-marginalised yardstick only.**
`docs/preregistration.md:145-148`. 99.84% of F5 cdm images have flat-prior refit S/N below 3 (log10 p = -740), but
for the same images the oracle and prior-aware S/N are about 10-18 (spot values). C2 does not mean "the images carry no
signal"; it means "no signal survives refitting all 14 lens and source parameters with no prior". The plan says to
state both yardsticks for P-4; the same must hold for C2.

**M4. P-2 failed in the clear opposite direction.**
`docs/preregistration.md:153-154`. All three estimates are negative with 95% intervals entirely below zero (from
-0.48 to -0.13): on F3-large the gap on cdm predictions (0.52-0.58) grew more than the gap on vortex predictions
(0.18-0.39). The test was one-sided, so the paper may only say "not supported; descriptively, the cdm gap grew more",
never a confirmatory reversed claim. This is a failed pre-registered prediction and must be reported as one.

### Low

**L1. Exact p-values that underflow are stored as 0.0.** `src/lenser/confirmatory.py:160-163`. C2 (true log10 p about
-740), the McNemar parts of P-1 and S3, S1 accuracy and S4 are written as 0.0, so C2's p_holm is 0. Correct as a
decision, but write "p < 1e-300" (or store log10 p) in the paper and the macro.

**L2. `n_missing_information` mixes design and failure.** `src/lenser/evaluate.py:342,348`. For P-3 it is 9,000: the F2
rows outside the pre-stated 1,000-per-class subset. The plan (§5, P-3 rows) asks for the count of rows dropped because
their value is not finite, which is 0. *Fix (next results version or a post-processing note):* report
`n_outside_subset` and `n_non_finite` separately.

**L3. Floor p-values.** Every supported model test has p = 1/(B+1) = 9.999e-5 and p_holm = 18/(B+1) = 0.0018 by
construction (row 28). Report as "p <= 1e-4 (bootstrap floor), Holm-adjusted 0.0018", not as an exact value, and do
not compare tests by these numbers. The effects are about 5.6-50 bootstrap standard errors from zero.

**L4. "Robust" and small effects.** The rule (4 of 5 seeds) is met 5 of 5 everywhere, which is uninformative at these
effect sizes. P-6 for vit_tiny is small (+0.056, CI 0.040-0.072) and, per H1, not an image-level effect. Ensembling
shrinks several effects relative to every member (P-1 scratch 0.33 vs members 0.38-0.44; P-6 vit 0.056 vs 0.071-0.097);
say that the unit is the ensemble.

**L5. Timing of information run a2.** a2 (input to C2 and the F5 descriptives) finished on 23 Nov 06:05 UTC, after the
frozen-model predictions existed (22 Nov 14:12 UTC). It involves no model, runs the config committed at `prereg-v1` at
the tag commit, and 4 of its values were reproduced exactly, so there is no sign of influence; record it in the paper's
timeline for transparency.

## What the results do and do not show (plain language)

- **C2.** Does show: with the lens and source both refitted and no prior knowledge of them, the realistic (pyHalo) CDM
  subhaloes leave almost no detectable signal in 99.8% of these images, as the design runs said. Does not show: that
  the images contain no signal at all; someone who knows the benchmark's fixed lens would still have S/N around 10-18.
- **P-1 (supported, all three).** Does show: when the lens is allowed to vary (F3-large), accuracy on vortex images
  falls from about 97% to 6-19% and the models become much more confident than they are right on images they call
  vortex. Does not show by itself why; the lensing-blind floor collapsing in parallel is consistent with the models
  having used a cue that only works when every lens is identical, but that is a descriptive reading.
- **P-2 (not supported, all three).** The prediction was that the vortex class would suffer most; instead the
  overconfidence on images called cdm grew more. This is a failed prediction and should be reported plainly.
- **P-3 (supported).** Does show: across rungs and classes, the refit S/N lines up with where the networks fail better
  than the oracle S/N does. Does not show: that it tells which individual images will be wrong; within a rung and
  class the picture is mixed and on R0 vortex images it is reversed.
- **P-4 (supported as defined).** Does show: the number defined in the plan rose. Does not show what the plan says it
  would mean. On realistic CDM images the models say "no substructure" for every single image with near-certainty; the
  statistic rose because the few images still called cdm are unchanged vortex images that were already misclassified.
  The honest headline is "confident no-substructure calls on every realistic CDM lens".
- **P-5 (supported).** Does show: a temperature fitted on in-distribution validation data leaves the large
  overconfidence on F3-large vortex predictions in place. Does not show much more than P-1: the fitted temperatures
  are close to 1, so the scaling barely changes anything.
- **P-6 (supported as pooled).** Does show: pooled over cdm and vortex images on F3-large, the prior-aware S/N separates
  right from wrong answers better than the ensemble's confidence. Does not show the title claim at the level of single
  images: that advantage comes from the networks failing mostly on vortex images, which have lower S/N; inside each
  class the S/N is not a better error detector than confidence (cdm) or neither works (vortex).
- **Overall.** The networks score 97-98% on the benchmark, but a 15-number brightness summary already scores 79%, and
  when the observing conditions change they typically fall to near chance while staying highly confident, often
  calling nearly everything one class. The pre-registered machinery (order of tags, seals, leakage, Holm, robustness)
  worked as intended and every number reproduces; the risk lies in how P-4 and P-6 are described, not in how they were
  computed.
