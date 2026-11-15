# Predictions written before any shifted evaluation (P3, 2026-11-16, Account B)

Status: **descriptive evidence and predictions, not results.** No model has seen any shifted test set; no
shifted test set exists yet. These predictions are committed now so that the P4 pre-registration can adopt,
sharpen or drop them, but cannot be written after the fact. Numbers: only in `docs/generated/P3_evidence.md`
(sections "Information limit" and "Accuracy and confidence against the information measures").

## What the P3 evidence shows (descriptive, in-distribution, simulator recipe as coded)

Sources: `results/p3/information_v1.json` (information limit per test image), `results/kaggle/p3_baselines_sim/`
(trained ResNet-18 and ViT-Tiny, 3 seeds each), `results/p3/snr_join_v1.json` (the two joined) and the figures
`docs/generated/figures/p3_snr_join_*.png`.

1. **Vortex (axion) class: almost all of its oracle signal can be imitated by a slightly different smooth lens
   and source.** After a non-linear refit of the 14 lens and source parameters, most vortex images keep a
   signal below 3σ. The vortex in this recipe mostly behaves like extra mass that changes the ring size.
2. **Yet both classifiers are near-perfect and near-fully confident on exactly those vortex images**, and are
   *less* accurate and *less* confident on the vortex images whose signal survives the refit (negative rank
   correlation with the refit S/N). They must be using information that a lens refit removes. In this recipe
   the only such information is that every lens has the same mass and shape (P2 finding: fixed macro model),
   so a slightly larger ring means "vortex". This is hypothesis H2 (ring-size shortcut), now with a physical
   measure behind it.
3. **CDM class (recipe as coded): accuracy and confidence rise together with the refit S/N**, and confidence
   follows accuracy across most S/N bins, but the lowest-S/N bins are overconfident (confidence above accuracy;
   size in `docs/generated/P3_evidence.md`). For this class the models' confidence mostly tracks the physically
   available signal (audit P3 L6).
4. **With the subhalo mass-function slope that DeepLenseSim's own docstring states (the standard CDM value),
   the CDM signal is below detection for almost every image even for an oracle observer** (claim C2's premise;
   still to be checked with a properly normalised population, U4).

## Predictions for the P4 pre-registration (each can fail)

- **P-1 (shortcut collapse):** on a rung that varies the main-halo mass and shape (macro-model diversity,
  severities as in U7), vortex accuracy of the P3 models falls towards the level the refit S/N allows, while
  their stated confidence on vortex predictions stays high. The models become *confidently wrong*: a large
  calibration gap for the vortex class, not just an accuracy drop.
- **P-2 (honest class stays honest):** on the same rung, CDM accuracy falls less, and confidence keeps tracking
  accuracy (smaller calibration gap than the vortex class).
- **P-3 (information limit predicts failure):** across rungs, per-image refit-marginalised S/N predicts
  correctness better than the oracle S/N does (as it already does in-distribution for CDM).
- **P-4 (physical CDM):** with a pyHalo CDM population (U4) the CDM-vs-no-substructure distinction drops to
  near chance for most images, and well-calibrated models should express that as low confidence; models trained
  on the recipe as coded will not.
- **P-5 (temperature scaling does not fix P-1):** temperature scaling fitted on in-distribution validation data
  does not remove the vortex calibration gap on the macro-diversity rung (it rescales all confidences, but the
  problem is confident errors concentrated in one class).

## What would count against them

P-1 fails if vortex accuracy stays high under macro-model diversity (the models would then use morphology after
all), or if confidence drops in step with accuracy (honest models). P-3 fails if the oracle S/N predicts
correctness as well as or better than the refit S/N. Any of these is a reportable result.
