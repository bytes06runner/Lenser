# ResNet-18 on reused internal validation images

D-344 · [Original](../../results/p6/p3_resnet_views_original_v1.json) · [Revised](../../results/p6/p3_resnet_views_revised_v1.json) · [Method](../research/P6_arc_bank_error.md)

Previously used for checkpoint selection. The Kaggle test folder and the localization holdout were excluded. These scores cannot establish a win against a published test score.

Same starting weights by seed. Validation images per checkpoint 3000. Maximum original-view logit deviation from the archived validation run 0.0001129. Changed labels across checkpoints 0.

Recipe | Epochs | Mean accuracy after epoch 30 | Mean selected accuracy | Mean selected NLL
---|---:|---:|---:|---:
original | 30 | 76.23% | 76.23% | 0.53597
revised | 50 | 90.23% | 95.50% | 0.12561

Equal-weight probability averages across orientations and, for ensemble rows, seeds. Corrected and spoiled compare all views with identity on the same images. Recall columns are percentages. ECE uses equal-width bins. Lower NLL and ECE are better.

Recipe | Seed | Views | Accuracy | NLL | ECE | No sub | Sphere | Vortex | Corrected | Spoiled
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
original | 0 | identity | 76.60% | 0.52770 | 0.01731 | 91.80% | 64.00% | 74.00% | — | —
original | 0 | all | 79.97% | 0.48719 | 0.04962 | 96.30% | 65.40% | 78.20% | 197 | 96
original | 1 | identity | 75.07% | 0.55086 | 0.01756 | 89.60% | 62.30% | 73.30% | — | —
original | 1 | all | 78.77% | 0.51708 | 0.05530 | 94.40% | 64.90% | 77.00% | 203 | 92
original | 2 | identity | 77.03% | 0.52935 | 0.02002 | 90.80% | 66.00% | 74.30% | — | —
original | 2 | all | 79.83% | 0.48571 | 0.05949 | 95.10% | 67.20% | 77.20% | 190 | 106
original | ensemble | identity | 78.80% | 0.50141 | 0.04269 | 94.10% | 66.50% | 75.80% | — | —
original | ensemble | all | 80.43% | 0.48872 | 0.06761 | 96.00% | 66.60% | 78.70% | 123 | 74
revised | 0 | identity | 95.33% | 0.13468 | 0.01851 | 99.20% | 91.40% | 95.40% | — | —
revised | 0 | all | 96.00% | 0.10744 | 0.00982 | 99.70% | 90.90% | 97.40% | 45 | 25
revised | 1 | identity | 95.53% | 0.12337 | 0.01509 | 98.20% | 91.80% | 96.60% | — | —
revised | 1 | all | 96.40% | 0.09778 | 0.00719 | 99.20% | 93.00% | 97.00% | 44 | 18
revised | 2 | identity | 95.63% | 0.11877 | 0.01308 | 97.90% | 92.30% | 96.70% | — | —
revised | 2 | all | 96.53% | 0.09577 | 0.00905 | 98.70% | 93.20% | 97.70% | 47 | 20
revised | ensemble | identity | 96.53% | 0.10361 | 0.00861 | 99.40% | 92.50% | 97.70% | — | —
revised | ensemble | all | 96.70% | 0.09661 | 0.01297 | 99.50% | 92.80% | 97.80% | 21 | 16

## Paired accuracy check on the same validation examples

Exploratory exact two-sided McNemar comparison of identity versus all views. Holm adjusts across the recipes only. This does not account for checkpoint selection, earlier exploration or possible dependence between images. No external model is tested.

Recipe | Corrected | Spoiled | Raw p | Holm p
---|---:|---:|---:|---:
original | 123 | 74 | 0.00059109 | 0.00118218
revised | 21 | 16 | 0.511376 | 0.511376
