# Proposal to close the pre-registration's open items (P4 draft §10) — for Srijeet's approval

> **Closed by D-052 (2026-11-16).** The binding text is `docs/preregistration.md` (draft v2); this note is kept as the record of the proposal. Where they differ, the pre-registration wins.

Date: 2026-11-16 (Account B). Nothing here is frozen; it becomes binding only when copied into
`docs/preregistration.md` and the `prereg-v1` tag is created with Srijeet's explicit approval.
Evidence lives in `docs/generated/P3_evidence.md` and `docs/generated/P3b_evidence.md`; this note types no numbers.

## 10.1 Training recipe (U1)

**Proposal:** as in the draft (§10.1): ResNet-18 from scratch with the upstream optimiser recipe (the v2 diagnostic
that reproduced the published ResNet-18 within tolerance, post hoc); ResNet-18 pretrained and ViT-Tiny pretrained with
AdamW + warm-up + cosine. Epoch budget for the two pretrained models chosen by one validation-only comparison
(30 vs 50 epochs) on R0 training data. Selection by validation NLL. 5 seeds per model.
**Budget:** the GPU estimate page shows this takes about one week of Kaggle GPU quota; if that is too much,
the fallback is 3 seeds for the pretrained models (ensembles of 3 are still informative), keeping 5 for the scratch CNN.

## 10.2 Severities (U7), from the design runs (no model involved)

Reading of `p4_design_severities_v3` (valid R0/F1/F2/F3) and `_v4` (corrected F5) on the design splits:
- **F2 noise:** the three tested levels move the cold-dark-matter refit S/N from well above 3 to around it — a usable
  dose-response. **Propose:** R0, ×2, ×4, ×8 noise.
- **F1 blur:** v3 showed widths up to 0.2 arcsec barely move the information (Euclid VIS, 0.16 arcsec, is inside that
  range). The wider-blur run `p4_design_severities_v5` (D-051; R0 and 0.2 to 0.6 arcsec on the same lenses) shows a
  smooth, monotone dose-response: the refit S/N falls step by step with width for both classes, and the share of images
  below 3 grows, most for the vortex class. Even at 0.6 arcsec most point-mass CDM images stay above 3, so blur alone
  does not erase that signal. **Propose:** R0, then 0.2, 0.45 and 0.6 arcsec (mild, medium, ground-based seeing).
- **F3 lens diversity:** the information barely changes (as intended): this factor targets the ring-size shortcut
  (prediction P-1), not the signal. **Propose:** small / medium / large as designed.
- **F5 physical CDM (pyHalo, host = SIS M200):** at all three tested abundances the refit S/N is below detection for
  every design image (claim C2's premise). **Propose:** keep the three abundances; this rung tests P-4 (models should
  become unsure). The full-test-split version (`p3b_information_pyhalo_v3`) is running.
- **F4 real galaxies:** twin vs real (COSMOS test pool). **F6 line of sight:** 0 / 0.5 / 1. **F7 instruments:** Euclid
  VIS and HST F160W, resampled to the R0 grid.

## 10.3 Test size

**Propose:** 2,500 images per class per rung (`results/p4/power_v2.json`: the per-class unit gives the precision needed
for P-1/P-2 and class-wise calibration; the pooled unit gives high McNemar power with Holm). Generation of all sealed
sets is CPU work: on the Mac, resumable, or on Kaggle CPU sessions if Srijeet allows (D-048).

## 10.4 Nuisance set for real-galaxy sources

**Propose:** `lenser.information.IMAGE_SOURCE_NUISANCE` (7 lens parameters + source brightness, position, rotation
and size) for both real galaxies and their twins, reported explicitly as a MINIMAL set (an optimistic limit: the source's
internal structure is held fixed; `adam2026` shows more flexible sources absorb more).

## 10.5 Confirmatory family (Holm)

**Propose:** C2, C3/P-3, P-1, P-2, P-4, P-5, each evaluated for each of the 3 model types on its designated rung(s),
plus the per-rung accuracy and NLL differences vs R0 for the 3 model types. The exact count follows from the final
rung list and is printed by a script before the tag; everything else is labelled secondary or post hoc.

## 10.6 U11 (real lens images)

**Propose:** a separate, explicitly EXPLORATORY report (label-free: confidence and abstention distributions only), not
part of the confirmatory family. The data source is chosen from the U11 research note (licence-clear, resolution
caveats stated) before any model sees it.

## Also needed before the tag (from the audits)

- Simulate the class-wise ECE noise floor (re-check N5; script extension, in progress).
- A last focused audit of D-046 to D-048.
