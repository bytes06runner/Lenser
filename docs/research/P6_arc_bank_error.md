# Predicting errors without subtracting the modeled halo

[Protected prediction](../generated/P6_arc_bank_error.md) · [Paired changes](../generated/P6_arc_bank_split.md) · [Fitted factors](../generated/P6_arc_bank_factors.md) · [ResNet validation](../generated/P3_resnet_views.md) · [Audit](../audits/P6_arc_bank_error_review.md)

## D-343 — what can another arc tell us?

A lensed galaxy appears in several distorted views. Errors in the assumed
mass distribution or source brightness can project onto a small halo
pattern in several places. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
study correlated regularization for source and potential reconstruction.
[O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714) examine angular
structure in the lens. [A study of Abell S1063](https://arxiv.org/abs/2502.18571)
shows how source modeling can affect inferred substructure in a different
setting. These studies motivate checking both sources of uncertainty.

Reuse D-338 development images, original sites and offset grids. The
D-327 exterior excludes the central disk, other reserved areas and optical
guards before normalization and fitting. D-335 selects matched high and
low source overlap by fitted geometry, radius and brightness. Both arms
use the remaining donor pool. High adds back the high-overlap pixels,
low adds back the low-overlap pixels. All scored pixels are outside the
donor set. Site selection itself used previous scores on these galaxies.
The experiment is conditional on those sites.

Let A be target pixels and B donor pixels. Use the joint lens and source
predictive covariance V at the exterior fit. The innovation on the held
pixels is the image minus its exterior prediction. For the matrix T of
modeled small-halo changes, subtract the exterior response column by
column. Solve for the linear predictor G that minimizes expected squared
target error under V subject to G T_B = 0. If L Lᵀ = V_BB and U spans
the columns of L⁻¹ T_B, the solution is

    G = V_AB L⁻ᵀ (I − U Uᵀ) L⁻¹.

Completing the square in G L gives an orthogonal projection in whitened
donor space. A full row span means no correction is possible. For each
trial use the unchanged target filter V_AA⁻¹ t_A. Subtract its projection
of G times the observed donor innovation from the original disk score.
This is a fixed-filter diagnostic. We do not claim that the score is a
recalculated likelihood under a changed covariance. Self uses the
exterior model's predicted residual instead of donor observations.

Control error compares the signed correction with the simulator's smooth
contribution after subtracting each map's own central value. Average
squared differences over noncentral offsets, then over disks per galaxy
and exposure. The frozen comparison propagates the actual simulated light
change through the injected fit. The paired comparison differences the
separately fitted injection and control scores. They need not agree.
The same simulation seed shares sky and shot random variates, but the
shot amplitude depends on intensity. The [predeclared development
screen](../decisions.md#d-343--predict-signed-errors-without-borrowing-the-trial-halo)
failed. Lower error alone did not reliably preserve the injected signal.

## D-345 and D-346 — why a correction can change

At a fixed fit, the subtracted score is a linear operator W on observed
counts y. Write Δ for injection minus control and a bar for the endpoint
average. Then Δ(Wy) = W̄ Δy + ΔW ȳ exactly. The input change includes
noiseless halo light and the shot-noise change. To divide the operator
change between donor choice and fit, switch them in both orders and
average the increments. This is a symmetric accounting convention.
Crossed masks use information from the paired image and are for diagnosis
only. A separate fixed-pool candidate uses only the current image.
It also failed the screen.

For each mask, split the fit term at the mean image by replacing the
target filters, constrained gain and exterior residual in every order
and averaging their increments. The components sum to the fit term, not
the entire score. Each depends on the reconstruction. These substitutions
describe sensitivity, not separately identified physical causes.

## D-344 — an independent question about image classification

The P3 [original](../../configs/p3_baselines_kaggle_v1.yaml) and
[revised](../../configs/p3_baselines_kaggle_v2.yaml) scratch runs share
initial weights by seed and the internal split. The revision changed
AdamW to Adam, weight decay, schedule and duration. Decoupled decay
is [different from an L2 penalty with Adam](https://arxiv.org/abs/1711.05101).
The revised model was already ahead at the shorter training horizon.
Schedules can differ from the start even with equal epoch counts.
Only a controlled ablation can separate the effects.

The pinned [upstream training loop](https://github.com/ML4SCI/DeepLense/blob/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/algorithms/supervised.py#L114-L131)
keeps the highest accuracy on the loader named dataloader_test.
Lenser selects by internal validation log loss. We cannot verify identical
examples or assign a numerical advantage to this procedural difference.

[Dieleman et al.](https://arxiv.org/abs/1503.07077) exploit galaxy
orientation symmetry. [Shanmugam et al.](https://arxiv.org/abs/2011.11156)
examine aggregation across transformed inputs. Here every transformed
view uses square-grid rotations and reflections without interpolation.
Average probabilities equally over views and seeds. Check the original
view against the archived validation logits. The input reader uses only
the manifest-verified internal validation subset of the train folder.
The revised identity ensemble had already been explored. The paired
accuracy check is descriptive. The revised ensemble gains few correct
answers overall. Both ensembles improve log loss but worsen binned
calibration error. Sphere recall remains the weakest class. This refers
to whole-image classification, not localization or mass measurement.

## Reproduction

Run from the root using the project environment and local development
assets. Producer scripts refuse to overwrite results. For a clean
reproduction use a separate worktree at the producer commit, with
approved inputs available locally. No sealed data are needed.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
# Read-only reports from the committed archives
.venv/bin/python scripts/s3_arc_bank_error_report.py
.venv/bin/python scripts/p3_resnet_views_report.py
.venv/bin/python scripts/s3_arc_bank_split_report.py
.venv/bin/python scripts/s3_arc_bank_factors_report.py
```

| Producer commit | Command after activating the project environment |
|---|---|
| db347ef | `python scripts/s3_arc_bank_error.py` |
| 20b1dd9 | `python scripts/p3_resnet_views.py original` and `python scripts/p3_resnet_views.py revised` on MPS |
| 61a0332 | `python scripts/s3_arc_bank_split.py` |
| 1fb0245 | `python scripts/s3_arc_bank_factors.py` |

## D-348 — isolate the source of the changing weights

The [gain decomposition](../generated/P6_arc_gain_inputs.md) crosses
endpoint covariances and projected halo banks under each donor mask.
Average covariance changes at each bank, and bank changes at each
covariance. For each resulting gain increment, repeat the D-346 order
average over endpoint target filters and donor residuals. The gain is
first and last in twice as many orders as each mixed configuration.
Each split sums back to the gain term alone. The bank contribution
dominated the sampled near offsets. It includes changes in the projected
light as well as the modeled deflection response.

Reproduce with `python scripts/s3_arc_gain_inputs.py` at 597182c and
`python scripts/s3_arc_gain_inputs_report.py` on the resulting archive.
