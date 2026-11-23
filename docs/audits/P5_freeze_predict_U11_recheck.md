# Re-check: fixes for `P5_freeze_predict_U11_audit.md` (D-112)

Date: 2026-11-23 (IST). Reviewer: the same independent sub-agent as the audit.
Reviewed: `25c7596` (D-112: `scripts/u11_analyse.py`, `src/lenser/u11.py`, `tests/test_u11.py`), `cd9c8cf`
(`results/u11/analysis_v2.json`), and the handoff commit `05e9034`. The tree was clean at `05e9034`; this file is the
only file written. No network, no commits; one analysis re-run (about 7 min, one process) and `pytest`.

## Claim table

| # | Claim | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | M-1: per-member summaries for every sample/variant and comparison rung, each at its own frozen R0-validation threshold (coverage 0.8) | `results/u11/analysis_v2.json` `members`, `member_thresholds`; `data/u11/infer/r0val/*` | PASS | 24 heads x 15 members. All 15 member thresholds recomputed from the r0val logits: identical. Three members recomputed with `unit_summary` and the script's seed rule (H1/primary vit_tiny s3, rung/R4b resnet18_pt s0, E0/raw resnet18 s4): identical. |
| 2 | M-1: E1m = rows of E1 whose ids are in `prepared_v1.json` `E1m_ids` | `analysis_v2.json` `subsamples`, `samples/E1m/*`; `results/u11/prepared_v1.json` | PASS | 59 ids, all in E1, 59 rows in each variant. Unit summary of E1m/primary (vit_tiny) recomputed from the subset: identical. |
| 3 | M-1: abstention at each unit's frozen threshold on all 21 sealed rungs, from the hash-checked P5 logits | `analysis_v2.json` `abstention_all_rungs`; `results/p5/predict_v1.json` | PASS | 21 rungs x 3 units, 5 members each; every mean recomputed from the 315 logits files: identical. On the 6 comparison rungs it equals `rungs/*/abstain_share` exactly (the P5 and U11 view-0 logits are bit-identical). |
| 4 | M-1: v2 now covers everything A3 / `configs/u11_protocol_v1.yaml` lists | `configs/u11_protocol_v1.yaml:10,32-43` vs v2 | PASS (with Low gaps) | Now covered: units and members for the symmetry, abstention, control and MI summaries, E1m, abstention on every rung. Still unit-only: the OOD scores and their AUROC (`:38-39`, under the `:32` "each member" heading), and abstention on every rung (no per-member values). E1m has no "lens vs control" pair (E1m vs E0). See L-1, L-2. |
| 5 | Every unit-level number in v2 that also exists in v1 is unchanged (kappa now `{kappa, agreement}`) | `results/u11/analysis_v1.json` vs `analysis_v2.json` | PASS | 2,622 non-kappa leaves of v1 (thresholds, samples, rungs, ood, ood_auroc, context) are equal in v2, none missing. The only additions inside v1's sections are the E1m entries and `n_non_finite` in each bootstrap record. Every v1 kappa equals v2 `kappa.kappa` (None where v1 had None). |
| 6 | M-2: `results.inputs` records infer, prepared and predict with hashes that match the files | `analysis_v2.json` `inputs` | PASS | 3/3 SHA-256 match `results/u11/infer_v1.json`, `results/u11/prepared_v1.json`, `results/p5/predict_v1.json`. The script also re-checks the prepared hash against the infer record and refuses a dirty predict file. |
| 7 | L-2: `cohen_kappa` returns None only for 0/0; any other non-finite value stops the run; `bootstrap_mean` reports how many values it dropped | `src/lenser/u11.py:227-234,255-265`, `scripts/u11_analyse.py` `check_finite`; `tests/test_u11.py` | PASS | Code does exactly this; `check_finite` runs on the whole result before writing. Every `n_non_finite` in v2 is 0. Tests cover kappa None, `n_non_finite` and the refusal. |
| 8 | L-3: `results.undefined` holds key lists | `analysis_v2.json` `undefined` | PASS | 40 entries, each `["kappa", <head>, <pair>, "kappa"]`. |
| 9 | Only genuinely undefined kappas are None | recomputed ensemble predictions for all 24 heads (incl. E1m) | PASS | All 72 pairs recomputed: a kappa is None (and listed) exactly when both units give one and the same class to every image. Every other kappa and every `agreement` matches the recomputation. 40 = v1's 33 + 7 on E1m. |
| 10 | L-6: raw agreement is stored beside kappa | `analysis_v2.json` `kappa` | PASS | E.g. `E0/clip resnet18_pt|vit_tiny`: kappa 0.0, agreement 0.9948. The `cohen_kappa` docstring warns against reading near-zero kappa as chance agreement. |
| 11 | Provenance of `analysis_v2.json` is clean at `25c7596` | `analysis_v2.json` provenance | PASS | `git_commit` `25c7596`, `git_dirty` false, entry point tracked and clean. Its SHA-256 equals `git show 25c7596:scripts/u11_analyse.py`. `25c7596` descends from `models-frozen-v1`. Created 05:59:01 IST, after the commit (05:58:51). Config = protocol at `prereg-v1-a4`. |
| 12 | Re-run of the v2 command reproduces `analysis_v2.json` | scratch `v2_check.json` | PASS | Re-run with the given command at `cd9c8cf` (same `scripts/u11_analyse.py` as `25c7596`), 7.5 min, one process: 15,842 numeric leaves compared, 0 differences; `inputs` identical; only `git_commit` and `created_utc` differ. |
| 13 | D-112 audit summary (three FAILs, two UNCLEAR, "no high item", what was re-hashed and re-run) | `docs/audits/P5_freeze_predict_U11_audit.md` | PASS | Matches the audit. |
| 14 | D-112: E1m gets "the same OOD comparisons as E1" | `analysis_v2.json` `ood_auroc` | FAIL (Low) | E1m has the four rung comparisons (R0, R4a, R4b, F7_euclid_vis) but not E1's lens-vs-control pair (`E1/<v> vs E0/<v>`). See L-2. |
| 15 | D-112: L-1 handoff rewritten | `docs/HANDOFF.md`, `docs/HANDOFF_LOG.md` (`05e9034`) | PASS | Updated 06:15 IST. Lists run d committed, U11 v2, the audit and this pending re-check. New 23 Nov log entry. |
| 16 | D-112 answer to UNCLEAR #9 (Kaggle copy of the weights) | `results/kaggle/p4_final_v1/v1/` | UNCLEAR (accepted) | The local download of the kernel output is verified (audit #5). The copy on Kaggle still can't be checked offline. D-112 states this honestly; nothing more is needed. |
| 17 | D-112 answer to UNCLEAR #25 (04:35-05:25 window of the failed run) | `logs/u11_chain_v1.log` (gitignored) | PASS (note) | The log exists. It has "04:35 u11_infer done; starting u11_analyse" and then the NaN traceback, and its modification time is 04:42 IST. So the failed analysis ended about 04:42, which is consistent with a 7-minute run. D-112's reading ("most of that window was probably not the analysis") is right. D-111's "04:35-05:25" overstates the run; see L-3. |
| 18 | Tests pass at HEAD | `pytest -q` at `05e9034` | PASS | 595 passed, 1 skipped (network). The D-112 test changes extend an existing test, so the count is unchanged. |
| 19 | Commit identity and messages of `25c7596`, `cd9c8cf`, `05e9034` | git log | PASS | `bytes06runner <cybrobasics@gmail.com>` as author and committer. "clean, at 25c7596" is confirmed. |

## Findings

No High or Medium item. M-1 and M-2 are fixed; L-1, L-2, L-3 and L-6 are fixed as D-112 says.

### Low
- **L-1: "each member" is still partial.** `configs/u11_protocol_v1.yaml:32` puts every listed analysis under "for
  each model unit (5-seed ensemble) and each member". v2 gives per-member values for the `unit_summary` quantities
  only. The OOD scores and AUROCs (`:38-39`) and the every-rung abstention (`:40`) stay unit-only
  (`scripts/u11_analyse.py`, the OOD block and the `abstention_all_rungs` block). Per-member mutual information is 0 by
  construction (one member). Fix: either add per-member OOD scores/AUROCs and per-member every-rung abstention in a
  `analysis_v3.json`, or record in a dated decision that A3's "each member" is read as the summary statistics (with the
  reason), and never call member-level OOD results "computed".
- **L-2: E1m lacks the lens-vs-control comparison, and D-112 says it has "the same OOD comparisons as E1".**
  `scripts/u11_analyse.py`: the pairs loop adds `E1/<v> vs E0/<v>` but no `E1m/<v> vs E0/<v>`. Fix: add the
  E1m-vs-E0 pair (E0 matched to the same 59 lenses, or all of E0, stated either way), or correct the D-112 wording in
  a new dated decision (decisions are not edited).
- **L-3: D-111's time window is inaccurate.** `docs/decisions.md` D-111 says the failed run ran 04:35-05:25 IST. The
  chain log (modified 04:42) shows it crashed after about 7 minutes. The log is gitignored, so this evidence lives only
  on the Mac. Fix: mention it in the next decision entry if the timing is ever quoted, and do not rely on gitignored
  logs as the only evidence of an answered audit item.
