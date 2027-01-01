# Claims register

Every claim that may appear in the paper, README or proposal: what it says, which file
proves it, and what the phase audit concluded. Only **PASS** rows may be used in the paper.
`scripts/check_language.py` reads the last column of this table.

Claim IDs are `C` + three digits, never reused.

| ID | Claim | Evidence | Audit |
|---|---|---|---|
| C001 | As of 2026-11-15, no prior work was found that measures calibration and selective prediction of dark-matter substructure classifiers across a controlled realism ladder (search limits apply). | `docs/novelty_check.md`, `docs/generated/P1_evidence.md`, `results/p1/lit_search_v3.json`, `fulltext_scan_v2.json`, `upstream_scan.json` | PASS |
| C002 | Prasha et al. 2025 report a reliability diagram for a DeepLense 3-class classifier on in-distribution data and list domain shift as not addressed. | `docs/related_work.md` §A, `results/p1/fulltext_scan_v2.json` (prasha2025 snippets) | PASS |
| C003 | Domain adaptation for DeepLense substructure classification has been evaluated with accuracy/AUROC, without calibration metrics (Alexander et al. 2021 and the upstream DA folder at commit 0f17e80). | `docs/related_work.md` §A, `results/p1/upstream_scan.json`, `results/p1/fulltext_scan_v2.json` | PASS |
| C004 | For strong-lens parameter regression, unsupervised domain adaptation improved calibration/coverage of uncertainties under a noise shift (Agarwal et al. 2024; Swierc et al. 2024). | `docs/related_work.md` §C, `results/p1/lit_search_v3.json` abstracts | PASS |
| C005 | NRE/NPE estimators of subhalo populations show significant biases under small distributional shifts (Filipp et al. 2024). | `docs/related_work.md` §B, `results/p1/lit_search_v3.json` abstract | PASS |
| C006 | No calibration-metric, abstention or out-of-distribution terms appear in the `.py`, `.md` and `.ipynb` files of the DeepLense repository at commit 0f17e80 (keyword scan; temperature-scaling matches are the NT-Xent loss). | `results/p1/upstream_scan.json`, `docs/generated/P1_evidence.md` §4 | PASS |
| C007 | On 2026-11-15, every Google Drive download link for the DeepLense Model I-III datasets documented in the DeepLenseSim READMEs (and one Drive folder linked from an ML4SCI/DeepLense README) returned HTTP 404. | `results/p2/source_check.json`, `docs/generated/P2_evidence.md` E1 | PASS |
| C008 | At DeepLenseSim commit a0c0191, `simple_sim_2` (used by the Model II/III scripts) saves model + model, so the computed noise is never added; `set_instrument` has no HST branch although the Model III script requests one. | `results/p2/source_check.json`, `docs/generated/P2_evidence.md` E2, `docs/audits/P2_audit.md` | PASS |
| C009 | At DeepLenseSim commit a0c0191, no random seed is set in the simulation code, the CDM subhalo count is fixed, the mass-function slope in code (−0.9) differs from its docstring (−1.9), and Model IV splits train/val by loop index over one hand-picked list of source galaxies. | `results/p2/source_check.json`, E2, `docs/audits/P2_audit.md` | PASS |
| C010 | The ML4SCI/DeepLense repository had no detectable licence on 2026-11-15 (GitHub API). | `results/p2/source_check.json` E3 | PASS |
| C011 | On the Kaggle copy, ResNet-18 trained with our pre-stated recipe fell outside the pre-stated tolerance of the published DeepLense ResNet-18 (below). | `results/kaggle/p3_baselines_kaggle/20261115-2133_18ba9ca/`, `docs/generated/P3_evidence.md` | PASS |
| C012 | POST HOC: on the same data, split and seeds, ResNet-18 trained with the upstream optimiser recipe fell within that tolerance. | `results/kaggle/p3_baselines_kaggle_v2/20261116-0312_e98efc9/`, `docs/generated/P3_evidence.md` | PASS (post hoc) |
| C013 | On re-simulated DeepLenseSim Model I data, ViT-Tiny exceeded the median of the non-failed published Model I transformers by more than the pre-stated tolerance. | `results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/`, `docs/generated/P3_evidence.md` | PASS |
| C014 | DESCRIPTIVE (in-distribution, recipe as coded): for the vortex class most images keep a refit-marginalised S/N below 3 although their oracle S/N is high; the trained classifiers' accuracy on vortex images falls as the refit S/N rises (negative rank correlation). | `results/p3/information_v1.json`, `results/p3/snr_join_v1.json`, `docs/generated/P3_evidence.md` | PASS (descriptive) |
| C015 | As pre-registered (prereg-v1, family of 19 tests, Holm, 10,000 resamples): C2 (no model, so no robustness rule) was supported; P-1, P-3, P-4, P-5 and P-6 were supported and robust for all three model units; P-2 was not supported for any unit. Must be worded with the reading rules of D-115 (P-6 pooled over two classes; P-4 composition; the lensing-blind floor beside every accuracy). | `results/p5/confirmatory_v1.json`, `docs/audits/P5_audit.md` | PASS |
| C016 | POST HOC: P-6's pooled advantage is a between-class effect; within the cdm class the ensembles' confidence ranks errors better than the prior-aware S/N; within the vortex class the ensembles' confidence ranks errors worse than chance and the S/N does not beat chance; a class-only score beats both pooled. | `results/p5/posthoc_v1.json` (`p6`), `docs/audits/P5_audit.md` H1, `docs/audits/P5_recheck.md` | PASS (post hoc) |
| C017 | DESCRIPTIVE: a lensing-blind logistic model on brightness statistics (fitted on R0 training statistics only) is far above chance on R0, and on most shifted rungs it is at or near the networks' accuracy; on the mildest noise rung (F2 noise x2) the networks keep more. | `results/p5/descriptive_v1.json` (`blind_floor`), `docs/audits/P5_audit.md` H3, `docs/audits/P5_recheck.md` | PASS (descriptive) |
| C018 | POST HOC: on the realistic-CDM rung F5_pyhalo_0.025, all three ensembles call every true cdm lens "no substructure" with near-certain confidence, while the approximate (linear-Gaussian) prior-aware S/N and the oracle S/N of those lenses are high and only the refit S/N is low. | `results/p5/posthoc_v1.json` (`composition`, `c2_context`), `docs/audits/P5_audit.md` H2, M3, `docs/audits/P5_recheck.md` | PASS (post hoc) |
| C019 | SECONDARY (S5, fix 1, registered order: pool the members, then one R0-validation temperature): it significantly lowers NLL on every shifted rung for resnet18_pt and vit_tiny and raises it on every shifted rung for resnet18_scratch, whose pooled temperature is below 1. Because most shifted images are confidently wrong, the direction follows the sign of T - 1 and the size is dominated by images near the probability floor; Brier changes are small on every rung. POST HOC: scaling each member by its own temperature and then pooling lowers NLL on every shifted rung for all three units, so the scratch backfire depends on the registered order. | `results/p6/s5_fix1_fix2_v1.json`, `results/p6/posthoc_v1.json` (`fix1`), D-128 | PASS (secondary, post hoc) |
| C020 | SECONDARY (S5, fix 2): the 5-seed ensemble has lower NLL and lower Brier than the mean of its members on every rung. Both are guaranteed by convexity (Jensen), so only the sizes are informative; the change is zero where every member collapses to the same answer. ECE: significantly lower on many rungs, higher on a few. | `results/p6/s5_fix1_fix2_v1.json`, `results/p6/posthoc_v1.json` (`fix2`, `collapse`), D-128 | PASS (secondary) |
| C021 | SECONDARY (S5, fix 5): a temperature that depends on the known PSF width and noise level (fitted on val_shift only) significantly lowers the ensembles' NLL on all six blur and noise rungs, mostly by moving the predictions towards a uniform guess, and significantly raises NLL on every F3-F6 rung for all three units. POST HOC: in Brier score it is clearly better on F1/F2, small but significantly worse on the F3, F4 and F6 rungs (seed-and-image bootstrap), and on F5_pyhalo_0.1 for vit_tiny; unchanged or nearly so on the other F5 rows (D-156). Its fitted temperature at R0 conditions is below 1 for all three ensembles. | `results/p6/s5_fix5_v1.json`, `results/p6/fix5_fit_v1.json`, `results/p6/posthoc_v1.json` (`fix5`), D-122, D-126, D-128 | PASS (secondary, post hoc; reworded per D-156, `docs/audits/P6_recheck.md`) |
| C022 | POST HOC, DESCRIPTIVE: on every shifted rung except F2_noise_x2 (and, for vit_tiny, F1_psf_0.2), every uncorrected 5-seed ensemble has a Brier score at or above that of a uniform guess (2/3); on the rungs where every member gives one class to nearly every image with near-certain confidence, Brier is near its value for a single confident answer (4/3). | `results/p6/posthoc_v1.json` (`summary`, `collapse`, `reference`), D-128 | PASS (post hoc, descriptive) |
| C023 | As pre-registered (prereg-v2, sealed v2 ladder, Holm, 20,000 resamples): no post-hoc method (M1 abstention, M2 last-layer Laplace, M4 calibrate-then-pool) met the "yes, post hoc" bar, and neither M5 (domain-randomised retraining) nor M6 met the "yes, by retraining" bar: M5 and M6 fixed none of their unseen families and M5 failed the R0 non-inferiority rule. POST HOC: M1's family fixes (F5, F6 on both ResNets) come from abstaining on nearly all true cdm images, not from detecting realistic CDM. | `results/p6/stage2_stats_confirm_v1.json` (`verdict_posthoc`, `verdict_retraining`, `family_verdicts`, `r0_noninferiority`), `docs/audits/P6_audit.md` 3.1-3.5, 3.9 | PASS (post hoc clause labelled per `docs/audits/P6_recheck.md`) |
| C024 | As pre-registered: the stage-1 finding (C022) replicates on the fresh sealed v2 ladder for every architecture: the uncorrected ensembles' Brier is at or above that of a uniform guess on almost every shifted rung. | `stage2_stats_confirm_v1.json` (`m0_replication`), audit 3.11 | PASS |
| C025 | DESCRIPTIVE (K1): a network trained on the hardest rung of a family (blur, noise, lens, real sources, real instrument with real sources) reaches far higher accuracy and far lower worst-class Brier there than the frozen stage-1 model, so on those rungs the collapse is not an information limit. K1's real-galaxy training and validation splits share source galaxies (registered; affects only its checkpoint choice; test galaxies are held out). | `results/p6/stage2_checks_v1.json` (`k1`), audit 2.9, 4.4, D-156 | PASS (descriptive) |
| C026 | As pre-registered (K2): a network trained at realistic-CDM conditions separates cdm from no-substructure lenses on fresh images ("separated by this network"). The benchmark's lens is fixed at F5, so the network may use exact knowledge of the lens. | `stage2_checks_v1.json` (`k2`), audit 2.10 | PASS |
| C027 | As pre-registered (controls): resampling onto the Euclid VIS grid alone raises the worst-class Brier for every architecture (C1 supported); restoring R0's contrast on F7_euclid_vis does not lower it (C2 not supported), so the contrast mechanism of D-130 is not supported. | `stage2_stats_confirm_v1.json` (`control_reading`, `controls`), audit 3.10 | PASS |
| C028 | As pre-registered, H-M5c is not supported. POST HOC reading (D-156): on F7_euclid_vis M5 is significantly worse than the fix-3 ensemble when pooled but not consistent across seeds, so the registered label "no detectable effect" there does not mean "no different". | `stage2_stats_confirm_v1.json` (`h_m5c`, `labels`), audit 3.8, 5.3, D-156 | PASS (post hoc reading, D-156; `docs/audits/P6_recheck.md`) |
| C029 | POST HOC, DESCRIPTIVE: M5 is labelled fixes or helps on every rung of the families its training covered, and its share of errors made confidently falls to near zero there; on the families it never saw it is labelled only helps; on R0 it loses accuracy. | `results/p6/diagnosis_v1.json`, `docs/generated/P6_diagnosis.md`, D-155 | PASS (post hoc, descriptive; `docs/audits/P6_recheck.md`) |

Claims C001-C006 are prior-work claims from P1. Audit: `docs/audits/P1_audit.md` (no FAIL
rows; C006's file-type scope and the D1-D3 test/key fixes were made after it, see D-018);
focused re-check: `docs/audits/P1_recheck.md`. C007-C010 are P2 source facts, audited in `docs/audits/P2_audit.md` (re-check: `docs/audits/P2_recheck.md`); hypotheses H1-H5 in `docs/research/P2_findings.md` are deliberately *not* claims. C011-C014 were reproduced by the P3 audit (`docs/audits/P3_audit.md`); C012 is post hoc and C014 descriptive, and must be worded as such; the predictions in `docs/research/P3_predictions_before_P4.md` are not claims. C019-C029 come from P6 (`docs/audits/P6_audit.md`; D-155, D-156). C015-C018 come from P5 (`docs/audits/P5_audit.md`, decision D-115); C016 and C018 are post hoc and C017 descriptive. C001 must be re-checked (search re-run)
before any submission; its wording in the paper must follow `docs/novelty_check.md`.

## D-459 · Claim boundary

**BLOCKED** for blind small-halo superiority. [Development counts](generated/P6_arc_scale.md#guarded)
and the [geometry planning check](generated/P6_D459_geometry.md)
cannot establish a gain on independent sources. The [review](audits/P6_D459_review.md)
qualifies no new groups. No performance claim added or upgraded.
A future claim requires independent identities and a locked comparison
of detection with correct position at controlled smooth-image alarms
against the [matched rivals](research/P6_D453_comparison.md).

The [atlas check](research/P6_D459_source_check.md) found no verified
independent group roster. Agreement on redshifts does not validate
assignment of light to neighbouring galaxies. The claim remains blocked.

[D-460](generated/P6_counterimage.md) is exploratory prediction on one
cluster conditional on a known anchor. The screen failed. No claim of
improved small-halo detection, independent recovery or external superiority.

[D-461](generated/P6_counterimage_metric.md) failed the planned screen
on the same cluster. A higher close-match fraction than the previous
oval fit does not establish better overall prediction or better halo
localization. No promotion to the paper.

[D-462](research/P6_D462.md) is an eligibility decision only. The
[shortfall](generated/P6_public_sample.md) concerns a published subset
across filters. It cannot establish archive-wide scarcity, a duplicate
galaxy, a localization rate or any model gain. No new paper claim.

[D-463](generated/P6_muse_fields.md) · [Audit](audits/P6_D463_review.md)
PASS for the conditional field capacity bound. The parent survey cannot
fill the geometry design under intact discovery cubes. Actual eligible
host count and independent component rights remain UNCLEAR. No halo
performance measurement, archive-wide limit or new paper claim.

[D-464](generated/P6_frame.md) · [Audit](audits/P6_D464_review.md).
The observation graph can support the geometry count on nominal
coverage alone. A verified independent host count remains UNCLEAR.
The intact graph cannot supply both fixed allocations under this
design. No localization measurement, model gain or new paper claim.

The [observation-ID check](generated/P6_frame_links.md) lowers the
nominal block count. PASS for this post-screen audit only. The actual
independent group count remains unknown.

[D-465](generated/P6_identity_reference.md) · [Audit](audits/P6_D465_review.md).
PASS for the distinct reach of the listed observation keys only.
The number of independently eligible galaxies remains UNCLEAR.
The reviewed releases establish no qualifying group. The other
blocks have unknown reference support. No detector result or new
paper claim.

[D-466](research/P6_D466.md) · [Ancestry](generated/P6_refsdal_ancestry.md) ·
[Review](audits/P6_D466_review.md). PASS for the recorded graph links
and documented UVIS visits. Usable overlap and independently validated
F814W component light remain UNCLEAR. No host qualified. The proposed
test has no experimental result. No geometry or localization claim.

[D-467](research/P6_D467.md) · [Review](audits/P6_D467_review.md).
PASS for a published foreground trace and the conditional aperture
calculation. The foreground share of the ACS image and the host
centre remain UNCLEAR. No independent component map, eligible group,
detector improvement or new paper claim.

[D-468](research/P6_D468.md) · [Inventory](generated/P6_refsdal_ob2.md) ·
[Audit](audits/P6_D468_review.md). PASS for identification of the
pre-subtraction OB2 exposures, relative motion and the current visible-arm
calibration links. Independent registration, continuum recovery and
extended-source slit losses remain UNCLEAR. A displacement between
nominal coordinates does not establish a pointing failure. No new
foreground fraction, admitted source, geometry or blind detector result.

[D-469](research/P6_D469.md) · [Projection](generated/P6_refsdal_registration.md) ·
[Review](audits/P6_D469_review.md). PASS for failure of the specified
disjoint reference geometry under the nominal and padded screens.
Actual slit placement, foreground share and component positions remain
UNCLEAR. No inference of mispointing or impossibility for all instruments.
No added evaluation group, detector improvement or paper claim.

[D-470](research/P6_D470.md) · [Calibration trace](generated/P6_refsdal_calibration.md) ·
[Review](audits/P6_D470_review.md). PASS for the shared internal
calibration ancestry in the reviewed public reductions. Actual
wavelength-dependent slit placement, signed residuals, their covariance
and the specific image used for published seeing remain UNCLEAR.
No evidence of telescope failure, validated light assignment, additional
independent group or detector gain. No new paper claim.

[D-471](research/P6_D471.md) · [Design arithmetic](generated/P6_D471_design.md) ·
[Audit](audits/P6_D471_review.md). PASS for proposed decision counts
and the distinction between training-time coordinate transfer and an
inference-time companion. Performance, adapter parity, signal retention
and observational applicability remain UNTESTED. No improvement,
external ranking, new independent galaxy or paper claim.

[D-471 Mac fixture](generated/P6_D471_fixture.md) · [Independent review](audits/P6_D471_fixture_review.md#mac-receipt-review) ·
[Arithmetic control](generated/P6_D471_mac_audit.md). PASS for the
registered Mac engineering checks on excluded synthetic fixtures. UNCLEAR
for all intermediate arithmetic. CUDA parity, learned localization,
false alarms, weak-signal preservation in trained models, external
superiority and observational recovery remain UNTESTED. No real groups
credited. No paper performance claim.

[D-471 numerical prerequisite](generated/P6_D471_numerics.md) ·
[Independent checks](audits/P6_D471_numerics_review.md).
PASS for bounded fixed arithmetic. FAIL for propagation of detector
fit exhaustion and rejection of nonfinite raw gradients. Historical
fit integrity remains UNCLEAR. Device parity and blind localization
remain UNTESTED. No scientific or paper performance claim.

[D-471 numerical safety guard](generated/P6_D471_safety.md) ·
[Independent checks](audits/P6_D471_safety_review.md). PASS for
rejection and exact valid-result preservation on the named fixed
controls only. Earlier unguarded failure evidence stands. Historical
warning cause and historical fit reliability remain UNCLEAR. Device
parity, training cost, localization gains and observational performance
remain UNTESTED. No paper performance claim.

[D-471 fixed-input readiness](generated/P6_D471_readiness.md) ·
[Independent audit](audits/P6_D471_readiness_review.md). PASS for
deployment identity, discrete choices and independent logit algebra on
the measured update. FAIL for CPU/GPU parameter gradient and update
parity. Full guarded cost and sustained throughput remain UNCLEAR.
No trained model, blind localization gain or observational claim.

[D-471 fixed backward trace](generated/P6_D471_backward.md) ·
[Review](audits/P6_D471_backward_review.md). PASS for receipt integrity,
the independently summed bias witness, routing and common-gradient
cross-device update tolerance. FAIL for native gradient and update
parity and for complete coverage by the conditional direct-sum model.
Cause UNCLEAR. The earlier readiness failure remains in force. No
detector performance, real-data or comparison claim.

[D-471 archived derivative comparison](generated/P6_D471_execution.md)
· [Independent review](audits/P6_D471_execution_review.md). PASS for
the row-level separation and conditional index exclusions under the
specified reference assumptions. Historical engine identity, internal
arithmetic and attributable cause remain UNCLEAR. Original readiness
FAIL. Proposed tests remain UNEXECUTED. No gain in detection measured.

[D-471 capture decision](research/P6_D471_capture.md) ·
[Cost and stored-update counts](generated/P6_D471_budget.md) ·
[Independent audit](audits/P6_D471_capture_review.md). BLOCKED for
required live capture. PASS for budget arithmetic and the archived
recount only. Future throughput and historical cause remain UNCLEAR.
No evidence of improved localization. Prior readiness FAIL remains.

[D-471 dW operation](generated/P6_D471_dw.md) ·
[Independent review](audits/P6_D471_dw_review.md#after-submission).
PASS for the submitted source match and confirmed queue cancellation.
INCONCLUSIVE for numerical correctness and cost. No timing, model fit,
localization gain or training release.

[D-471 isolated dW cost](generated/P6_D471_dw2.md) ·
[Independent review](audits/P6_D471_dw2_review.md).
PASS for fixed arithmetic controls and BELOW_CEILING for one block.
INCONCLUSIVE for full schedule cost. The earlier readiness failure and
unresolved attribution stand. No halo performance result.

[D-471 closure](generated/P6_D471_close.md) ·
[Independent review](audits/P6_D471_close_review.md).
PASS for scalar reproduction of the retained failing Kaggle update
examples and conditional workload arithmetic. UNRESOLVED for complete
attribution and actual full-graph speed. NO-GO under the current ledger.
[D-472](research/P6_D472_proposal.md) is a proposal without empirical
results. No evidence of better localization or a real detection.

[D-472 engineering evidence](generated/P6_D472.md) ·
[Independent review](audits/P6_D472_review.md).
PASS for agreement on the fixed artificial panel, replay and the
conditional cost calculation. FAIL for the current complete CPU schedule.
Unmeasured scientific runtime and blind recovery remain UNCLEAR.
The proposed concurrent schedule has no timing or accuracy result.
No galaxy performance, comparative win or paper claim is authorized.

[D-473 CPU scheduling](generated/P6_D473.md) · [Review](audits/P6_D473_review.md).
PASS for exact replay on fixed artificial arrays and the conditional
CPU schedule. The historical ratio uses different inputs. Matched
throughput applies only to this run. No scientific speed guarantee,
halo recovery, baseline ranking or observational validation. Full
screen BLOCKED. The proposal has no empirical result.

[D-474 check](generated/P6_D474.md) · [Independent audit](audits/P6_D474_review.md).
PASS only for the recorded preliminary algebra and resource debit.
FAIL for configuration. Physical-pair validity, protected timing and
localization remain unmeasured. Scientific screen BLOCKED. The
[historical comparison](generated/P6_D474_evidence.md) is exploratory
simulation with observed source light. No matched external, novel
detection or genuine observational result is established.

[D-475 ledger](generated/P6_D475.md) · [Review](audits/P6_D475_review.md).
PASS for the isolated startup regression, recorded excluded circular
controls and private serial arithmetic. FAIL for the registered live
protected time limit. The incomplete batch is right-censored. Parallel
parity, production cost and paired recovery are unknown. D-472 scientific
screen NO-GO. No new detection, priority or superiority claim.
[Manuscript evidence](generated/P6_D475_evidence.md) indexes existing
classification findings with their original status. Class refusals are
post hoc evidence transcribed from an earlier audit. No new evaluation.

[D-476 design](research/P6_D476.md) · [Evidence map](audits/P6_D476_review.md).
PASS for archived arithmetic, prospective multiplicity allocation and
internal drafting only. The C017 control includes brightness and spatial
shape features. No isolated flux-only result is available. Retain the
C023 class-specific refusals as post hoc and the C024 fresh replication
as prespecified descriptive evidence. No new experiment or change to
any historical verdict. BLOCKED for a matched external score, fitted
paired detector, observational inference or scientific superiority.
