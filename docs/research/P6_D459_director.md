# D-459 · Research Director’s Report

**BLOCKED on independent galaxy identities.** The best next experiment is to
change only the path of light used to reconstruct a hidden part of a galaxy.
We cannot run it yet. A separate issue limits the detector itself. On the
examined scenes, mistakes in predicting the smooth image can overwhelm a
real halo even before fitting the perturbed image. We still need to find out
whether fixing the path of light can reduce those mistakes.

[Review](../audits/P6_D459_review.md) · [Evidence request, unsent](../upstream/D459_reference_request.md) · [Planning calculation](../generated/P6_D459_geometry.md)

## 1. Checkpoint and scope

Local main and GitHub main agreed at [4f0cc02016146be35f1e34cc1d6cc51cabff4947](https://github.com/bytes06runner/Lenser/commit/4f0cc02016146be35f1e34cc1d6cc51cabff4947)
before this review. Phase 6, Stage 3 development. The only initial untracked
file was the owner's local instructions. No new model, assignment, sample,
training or test. The v3 holdout stays sealed.

- In the [guarded blind table](../generated/P6_arc_scale.md#guarded) compare
  the lower pre-truncation mass across `reference_coarse`, `both_fine`
  and the README's `small_fine`. Each locates the same **count** among
  all injections. The latter banks raise more smooth alarms. Nearby peaks
  count even below threshold. The [protocol](P6_arc_scale.md) defines
  a location success as both an alarm and an angular hit. The galaxies
  were already examined. Equal counts do not establish equivalence.
- Preserve the [audited reliability findings and exceptions](P6_D452_scope.md),
  [claims](../claims.md), [registered comparisons](../preregistration.md)
  and [Stage 3 amendments](P6_stage3_plan.md). D-435 through D-458 addressed
  data provenance and study feasibility. No head-to-head win or new
  paper claim follows. No superiority to ML4SCI, CERN or a published
  spatial detector has been demonstrated.

## 2. What limits performance?

The letters below refer to competing explanations. The interventions use
dependent development scenes, often with clean hidden counts or matched
twins available only for diagnosis. Treat all such comparisons as paired
within the archive. Agreement between analyses on the same scenes adds
no independent galaxies.

| Explanation | Evidence | What survives the check |
|---|---|---|
| A · Insufficient information | [Frozen fits](../generated/P6_arc_lens_freeze.md) and [direct response](../generated/P6_arc_lens_response.md) sometimes give a positive winning margin from the injection alone. [Fresh hidden noise at fixed fits](../generated/P6_arc_shared_repeat.md) rarely rescues the ranking. | Some clean isolated signals give a spatially discriminative response under privileged conditions. Statistical detectability remains unknown. Blur, faint arcs, weak gradients, noise and indistinguishable mass configurations remain possible limits in blind data. |
| B · Lens and source geometry | [D-434](../generated/P6_arc_correspondence.md) changes donor assignments markedly under supplied smooth rays. Extending the grid alone leaves the disk pass count unchanged. Only the fitted mapping supplied predictions. | Mapping errors are plausible. Worse coverage under supplied rays also makes a selected comparison unsafe. Prediction under a refitted source on both maps is the missing test. |
| C · Galaxy reconstruction | [D-398](../generated/P6_arc_source_cubic.md) improves pixel error without reliable localization. [D-403](../generated/P6_arc_shared_residual.md) finds shared residuals. [D-425](../generated/P6_arc_lens_response.md) separates the smooth-fit error from the change in prediction under injection. | Strongest local clue. The smooth error alone can undo every nearby direct win. The change in prediction can also cost a win. Absorbing the injection is only part of the problem. |
| D · Uncertainty | [D-404](../generated/P6_arc_shared_transfer.md), [D-405](../generated/P6_arc_shared_blocks.md) and [D-419–421](../generated/P6_arc_lens_blocks.md) implicate the filter and both source and lens terms. [D-422](../generated/P6_arc_lens_scale.md) and [D-424](../generated/P6_arc_lens_norm.md) separate projection, scale and signal strength. | Weight changes matter, with different signs. Shared measurement terms in some swaps cannot clear the telescope model. Large errors can reflect a biased mean, missing covariance or both. |
| E · Search and decisions | [Moving rivals](../generated/P6_arc_lens_rivals.md) can reverse a fixed-rival gain. [Control transfer](../generated/P6_arc_lens_reference.md), [filter swaps](../generated/P6_arc_lens_refit.md) and [pooling](../generated/P6_arc_lens_pool.md) show why lower average error need not protect ranks or smooth controls. | Wrong peaks already win before thresholding. Changing a cutoff alone cannot move them. Template, angular grid and global alarm calibration still require separate checks. |
| F · Independence and power | [Prior use](../generated/P6_arc_source_inventory.md), [packed union](../generated/P6_field.md), [field capacity](../generated/P6_field_capacity.md), [cutoff sensitivity](P6_localization_pilot.md). | Binding limit on learning from further experiments. An unqualified roster cannot support a transferable gain. This does not explain the wrong peak in a particular image. |
| G · Learning architecture | [D-433](../generated/P6_arc_detail.md) misses the shared-detail gates. Its slight squared-error advantage reverses under a galaxy omission. [P3](../generated/P3_evidence.md) changes training recipe and classifies whole images. | No matched architecture experiment isolates a representation deficit in blind localization. A larger network could learn the same residuals. |

### 3. What to retire

Do not retry [partial residual suppression](../generated/P6_arc_source_region.md),
the [exterior warning](../generated/P6_arc_exterior_warning.md), [convex repeat
combinations](../generated/P6_arc_refit_blend.md) or the [positive-source
replacement](../generated/P6_arc_positive_response.md) on those disks.
The [precision path](../generated/P6_arc_lens_path.md) and [direction
suppression bounds](../generated/P6_arc_lens_square.md) exclude nearest wins
over the particular continuous families and archived pairs they certify.
They do not exclude other models. Keep the retired galaxies, their twins,
augmentations and exposures out of selection. Only separately authorized
regression checks remain possible.

## 4. Single next empirical question

**Would a better smooth-lens map predict the unseen light?** Use newly
qualified real source groups in simulated lenses. Score prediction error on smooth, no-halo scenes only. Keep the detector off.
This separates the usefulness of corrected geometry from adding source
flexibility. D-434 counted correspondences. Here both arms must predict.

1. Before any fit, freeze sky and pixel conventions, ray orientation,
   centre, redshifts, pixel integration and point-spread function (PSF).
   Independently check forward projection of known coordinates, conserved
   surface brightness before blur, unit PSF normalization, sampled noise
   variance and cross-exposure covariance. Check a zero perturbation and
   finite differences of small deflections. Resolve any parity, unit or
   noise discrepancy before scoring. Use approved fixtures only.
2. Freeze reciprocal hidden strips in detector coordinates and the
   [paired coverage rules](../../configs/p6_s3_arc_detail_v1.yaml) for
   both arms. Retain the original overlap and view floors in each
   direction on both matched scenes, including the injected twin for
   coverage only. Require joint support in both arms on the specified
   fraction of exposure draws per disk. Never use the twin in the
   smooth fit or loss. Register this mapping before data access.
   Exchange the two views. Use identical noisy exterior
   pixels, masks, basis support, priors, regularization, optimizer budget
   and noise draws. Fit smooth rays in the reference and supply the
   simulated smooth rays in the diagnostic. Refit source coefficients
   separately. Blind the hidden values even during preprocessing.
   Poisoning them must leave fitted outputs unchanged.
3. Score all reserved pixels against clean smooth light only after fitting.
   Report lost support per arm. Do not restrict to common survivors.
   Average predeclared squared errors within physical group before taking
   `1 − supplied loss / fitted loss`. Invalid fits, nonpositive reference
   loss or failed coverage lose. For secondary diagnostics, score noisy validation
   observations using their matching predictive covariance including
   measurement noise and any conditional correlations. Log whitened
   residuals and log determinant separately from the clean loss. Freeze failure codes and aggregation
   before assignment.
4. Apply the [geometry reduction and precision targets](../generated/P6_field.md#fixed-planning-targets)
   and require a lower bound strictly above half for the group win rate.
   A pass establishes headroom conditional on this source model. A missed gate provides insufficient evidence
   to prioritize lens correction. Coverage loss, numerical instability
   or inadequate precision make the result inconclusive. Stop interpretation
   in those cases. Failure cannot establish source absorption. Either result leaves blind detection untested.

Cost is a fitted lens and two source reconstructions per strip direction
and fixed draw, including failures and independent checks. No training.
Record runtime and peak memory on approved fixtures before requesting
compute. This test needs no access to the final evaluation set.

## 5. What could qualify new galaxies?

A redshift or a second peak can identify an emitter while leaving the
ownership of broad-band light unresolved. The F814W selection differs
from the spatially weighted Hubble F125W/F140W/F160W detection image.
See the [position analysis](P6_field_centroid.md), [missing light](P6_field_outskirts.md)
and [spectral requirements](P6_field_spectral_overlap.md#evidence-required-to-reopen).
The [capacity limit](../generated/P6_field_capacity.md) specifically
requires evidence outside compatible repeat visits for the original
programme. Counting only easy isolated objects cannot certify this sample.

### New documentation checked

Targeted primary-source checks, with limited search availability. These
are leads for verification, without any new roster match or claim that
no other records exist. Article terms do not establish product rights.

| Field and record | Useful evidence | Missing link |
|---|---|---|
| AEGIS / EGS · [MEGA disagreement review](https://arxiv.org/html/2503.19078#S4.SS2.SSS1) and [injections](https://arxiv.org/html/2503.19078#S5.SS2) | Real detections and extended features or edge noise both occur among unmatched detections. | Reprocessing shared MIRI light and reviewing disagreements misses shared mistakes. Compact injections do not test both directions of extended-pair confusion. |
| EGS · [CEERS visual procedure](https://arxiv.org/html/2210.14713#S3.SS2) [interaction labels](https://arxiv.org/html/2407.21279#S3.SS1) and [separation checks](https://arxiv.org/html/2407.09472#S5.SS1.SSS1) | Human interaction labels and close-pair sensitivity analyses give useful controls. | The CEERS classifications share a cohort. Reviewers saw segmentation and Hubble views. Varying pair separation cannot recover a denominator for lost or fragmented systems. |
| UDS · [PRIMER selection](https://arxiv.org/html/2309.11559#S3.SS1) and [interpretation](https://arxiv.org/html/2309.11559#S6) | Webb resolves possible companions in UDS-022, UDS-140 and UDS-141. | Similar colours helped select them. The authors cannot tell whether both components emit Lyman-alpha. No complete independent truth sample. |
| UDS · [CANDELS clumps](https://arxiv.org/html/1410.7398#S3.SS3) and [learned extraction](https://arxiv.org/html/2006.14636#S3) | Guo’s UDS-inclusive injections probe brightness and position sensitivity. Huertas-Company’s pooled CANDELS comparison finds differences on real structures. | Injected point clumps and agreement on shared images cannot establish UDS-specific errors in assigning real neighbours to hosts. |

**Preferred route.** Obtain a documented, independently adjudicated
component record for each field. [Request text](../upstream/D459_reference_request.md)
is for owner review only. Establish reuse terms for the underlying
annotations, ancestry, attempted roster, reference selection and errors
before requesting any matching. Preserve the full [D-454 risk budget](P6_field_capacity.md#what-evidence-would-change-the-decision).
For signed component errors with covariance blocks C, the separation
covariance is `Caa + Cbb − Cab − Cba`. Shared offsets can cancel and
shared differential biases can persist. Require joint coverage for
registration, signed sky subtraction, unassigned outskirts and wavelength
transfer, including bias beyond that covariance. Validate on real extended
pairs and known same-host knots outside and inside repeat support separately.
Inject upstream of background estimation as a separate pipeline check.
Require simultaneous upper bounds for unsafe admissions within a
prospectively justified budget. Include misses, swaps, false splits and
quarantines. Never select that budget to fill the roster.

**Alternative release.** [MAST BUFFALO](https://archive.stsci.edu/hlsp/buffalo)
lists CC BY 4.0 for these Hubble products, [DOI](https://doi.org/10.17909/t9-w6tj-wp63).
Consider only a separately approved Abell 2744 outer or parallel region,
subject to actual coverage. Check the F814W mosaics and the
[IR catalogue schema](https://archive.stsci.edu/hlsps/buffalo/abell2744/catalogs/pagul-v2.0/hlsp_buffalo_hst_ir-weighted_abell2744_multi_v2.0_readme.txt).
A separation from a spectroscopic match provides no validated component
error. [Pagul et al., recovery tests](https://arxiv.org/html/2307.04635#S4)
use COSMOS-based simulated morphologies, fixed positions and shapes across
bands, and proximity matching. Do not recycle those donors. For real
sources require independent component validation, Frontier Fields exposure
ancestry, subtraction masks, lens distortion and magnification bounds
and exclusion or grouping of repeated lensed images. This is a different
population. It cannot calibrate AEGIS or UDS. No clearance or yield inferred.

**Narrower claim.** A separately approved geometry-only study on a new
eligible population could stop after section 4. Keep the D-435 geometry
minimum and all identity gates. It would leave the disjoint evaluation
obligation intact. The original field capacity arithmetic does not transfer
automatically to a new population. No synthetic substitute is proposed.

### How much evidence would that narrower question require?

For independent bounded group wins Hoeffding gives
`h = sqrt(log(2/α)/(2n))`. To resolve the planned half-width ε,
`n ≥ log(2/α)/(2ε²)`. For a paired difference spanning two units the
right side quadruples. The strict geometry decision under this bound is
`X ≥ floor[n(½+h)] + 1`. For independent Bernoulli groups with a **common**
success probability p the power at k wins is
`P(X ≥ k) = Σ(j=k…n) choose(n,j) pʲ (1−p)ⁿ⁻ʲ`.
Invert that tail for power `1−α` as a planning illustration. The
[computed probabilities](../generated/P6_D459_geometry.md) quantify how
frequently the specified improvement would have to occur. Actual p is
unknown. The exact one-sided alternative is informational only. No
switching tests or reducing targets. Field heterogeneity can invalidate
the binomial model. Shared calibrations or lenses can invalidate either
independence calculation. Require independent blocks, an appropriate
registered design or stop.

[D-456](../generated/P6_comparison_budget.md) prices a conditional joint
comparison. Its example is neither a universal minimum nor proof of power.
[D-457](P6_comparison_power.md) leaves threshold sensitivity open.
[D-458](P6_localization_pilot.md) requires independent additional pilot
groups, fixed trained candidates, fixed cutoff brackets, cutoff-independent
locations and full cross-method attempt alignment. Price it against one
larger locked comparison. No pilot has run.

**Authorization order.** Documentation and rights first. After positive
review and explicit permission, verify metadata against prior uses, field
vetoes, exposure lineage and alias graphs including faint rejects. After
separate ingest approval verify checksums, duplicate content, masks,
morphology, PSF, noise and twin fits. Group all connected sources, hosts,
lenses, exposures, twins and derived draws transitively. Quarantine ambiguous
links. Preallocate independent geometry, training, selection, calibration,
any pilot and single-use evaluation groups. Lock surplus. No backfill.
Freeze config, environment, dependencies, seed ledger, model hashes, all
draws including failures and the uncertainty plan. Require independent
review, protocol registration and compute approval before execution.

## 6. Ranked interventions after qualification

Both are proposals. The single experiment in section 4 chooses the
branch. No learning or model selection on the geometry cohort.

**1 · Correct the smooth lens using visible light, conditional on a geometry
pass.** For source brightness S at ray β, a small potential change δψ
changes image light by approximately −∇S(β)·∇δψ before blurring.
A smooth deflection can therefore masquerade as a local anomaly.
Fit a low-dimensional smooth potential update jointly across visible arcs
with a fixed curvature penalty, anchored frame and physical mass checks.
At every blind trial recompute the candidate-specific exclusion mask and PSF guard using only the proposed position and fixed metadata. Restrict the update to
prespecified large scales. Propagate it through the PSF and detector.
Test its projection onto the local halo template after profiling the
source. Where the directions coincide, flag the ambiguity and charge
lost coverage. Scale separation alone cannot protect the halo.

[Gravitational imaging](P6_arc_prediction.md) and [lens angular
structure](https://arxiv.org/abs/2310.10714) already motivate this
calculation. The new question is whether an exterior-only update
preserves a weak finite perturbation under blind competition across
unfamiliar sources. Compare the identical pipeline disabled, an
ordinary regularized potential fit and a source-only fit matched for
effective degrees of freedom. The smallest falsifier is a locked
on/off test on separate development groups with paired smooth and
injected scenes, smooth knots and omitted multipoles. Require the
geometry reduction and majority rule again against off and the
signal and search gates below. Budget one additional regularized solve
per exterior fit plus template propagation and all control fits.
Test finite injection response against the linear approximation.
Poor convergence counts against the arm.

**2 · Explore the source mean only after a valid, informative geometry test falls short.** Keep rays
fixed. Predict brightness from the other visible views using a
PSF-convolved, irregular source basis with a fixed smoothness penalty
and explicit uncertainty for unsupported regions. Solve for the mean
before changing the covariance rule. Compare against the frozen cubic
source and an independent-view model with matched capacity. Unlike
adding shared fine texture to a residual as in D-433, this replaces
the underlying mean and tests whole-view prediction. [Source inversion
precedent](P6_arc_detail.md) limits novelty. The decisive test uses
the same independent on/off design, data checks, majority and preservation
criteria as above. Cost is one source solve per fold and arm plus the
same blind searches. Reject if either mean or preservation fails.
Examine variance calibration only after a mean pass. Do not add a
learned correction unless it can beat the simpler fit under matched
access and compute.

### What would count as better?

Apply the [full D-453 contract](P6_D453_comparison.md#contract-for-a-future-registered-test).
The additional margins below are proposals for independent scientific
review before registration. No change to any existing gate.

- **Signal protection.** In common units frozen from independent calibration across arms, require simultaneous lower
  bounds at least zero for the changes in direct signed halo response
  and in target-score lift after separate refits, plus positive lower
  bounds for the resulting responses. Require an improved margin
  against the strongest moving rival including zero. Report smooth
  maxima and require no increase in failures or lost coverage. Check
  finite perturbations and adversarial smooth controls. Only compute
  truth diagnostics after blind outputs freeze. Never use hidden clean
  light, true rays, pairs or injected locations at inference.
- **Baselines.** Retain the historical coarse and combined fine banks
  and independently verify the noisy image-only adaptation of D-429
  Native. Include both a [PyAutoLens-style likelihood and evidence
  scan](https://github.com/Jammy2211/autolens_subhalo) and a
  [Tsang-style spatial U-Net](https://arxiv.org/html/2401.16624v1#S3).
  The latter reports a detection test and a location result conditional
  on detection. [Ostdiek et al.](https://arxiv.org/abs/2009.06639)
  provide a segmentation precedent. Retain as a secondary challenger
  if a verified adaptation is feasible. Their mass-function objective
  would need a separate conversion to a single reported peak, so the
  closer single-injection challenge stays mandatory. Require licensed runnable adapters with fixture parity
  and frozen effort caps. Label adaptations explicitly. No external win
  if a required challenger cannot be run.
- **Blind primary.** Match physical groups, parent mass and truncation,
  placement, lens and source complexity, optics, exposure information,
  sky and noise law, selection budget, angular tolerance and whole search
  area. Couple random draws while respecting intensity-dependent shot
  noise. Freeze each method's cutoff on separate smooth maxima at the
  same alarm target. Count alarms **and** correct positions over all
  injections, including misses. Report continuous offsets, strata,
  calibration uncertainty, alarm bounds on new smooth groups, quiet
  controls, failed fits, seed variation and cost. No post-selection.
- **Magnitude.** Retain the [paired target](../generated/P6_field.md#fixed-planning-targets)
  and adjusted positive lower bound on nearest wins over Native.
  For the separate alarm-plus-location endpoint propose at least that
  absolute percentage-point gain over **each** rival and a simultaneous
  lower bound above zero for each difference. This point-gain rule
  cannot certify a population effect of that size. Require a separately
  justified absolute recovery floor, alarm upper cap, coverage and
  failure bounds set with a science user before allocation. Until set,
  no launch. Control the entire family across contrasts, calibration,
  arms and strata. Reprice power with shared training and field effects,
  worst-case missing predictions and all auxiliary gates. A failed or
  inconclusive gate precludes promotion.
- **Classification.** Keep [DeepLense](P6_D453_comparison.md#whole-image-classification)
  ResNet, equivariant, CvT and LeViT challengers separate. Check physical
  class meanings, licences, initialization, training and selection budgets,
  feature heads and checkpoint rules. [Domain adaptation](https://arxiv.org/abs/2112.12121)
  uses additional information when target images are available. Match
  that access separately. Preserve Stage 3 worst-class Brier, seed,
  family and clean safeguards. No classifier result supplies a location.

## 7. Independent challenges

The physics reviewer rejected donor agreement as a proxy for prediction.
Score both refits on the full reserved mask. The statistical reviewer
challenged treating independent heterogeneous galaxies as identical
Bernoulli trials. Retain the conservative design and test dependencies
before use. The ML reviewer challenged easy rivals and improved pixels
as proof of recovery. Require signal retention, matched spatial rivals
and a useful absolute recovery floor. The field reviewers challenged
conditioning on unmatched objects and synthetic clump labels. Require
a reference selected independently of both pipelines. See the
[review record](../audits/P6_D459_review.md).

## 8. Decision

**BLOCKED.** No reviewed record qualifies independent groups.
No candidate screening, additional assumed-size studies, detector
changes or new experiment authorized. Pause at the [unsent request](../upstream/D459_reference_request.md).
Reopen only for qualifying evidence and explicit approval.

## 9. Publication milestones

First secure a citable component validation and defensible independent
allocation. Then register and verify the geometry experiment, falsify
the selected correction on disjoint development data, audit rival
implementations, and lock one adequately powered comparison. Release
all attempts, uncertainty, source-group and seed sensitivity, compute
costs and independent reproduction where rights allow. Before claiming
novelty, check prior work again and demonstrate which part contributes
beyond existing lens inversion and spatial supervision.

Keep the audited reliability work as a secondary contribution. A
superior-model submission is unsupported for the [ICML cycle](https://icml.cc/Conferences/2027/Dates)
on existing evidence. Recheck [ICML rules](https://icml.cc/Conferences/2027/CallForPapers)
and the future [NeurIPS call](https://neurips.cc/Conferences/FutureMeetings)
before owner review. No verified NeurIPS submission deadline inferred
from event dates. No overlapping submissions. Completion depends on
independent evidence and a real performance gain.
