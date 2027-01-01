# When confident lens classifications select the wrong sample

Anonymous ICML outline and IAU FM12 working abstract · Simulation study

## ICML abstract

In strong-lens simulations, a classifier can lose a physical class while assigning high confidence to its predictions. We test probability reliability across changes in the foreground lens, source population and observing conditions. With broader lens diversity, recall of simulated vortices fell and the confidence–precision gap among vortex predictions grew across all tested architectures. In a prespecified descriptive replication on fresh images, pretrained and scratch residual ensembles and a small vision transformer scored at least as poorly as uniform probabilities by mean Brier score on 19/20, 19/20 and 18/20 shared shifts, respectively. None of the interventions met its overall registered criterion. We propose that survey simulation audits report which physical classes still receive answers alongside aggregate error.

## ICML main text

**Question and contribution.** Domain adaptation can improve classification across simulated lens populations (Alexander et al.). Temperature scaling addresses confidence on validation-like samples (Guo et al.). Shift benchmarks ask when uncertainty deteriorates (Ovadia et al.), and selective classification trades coverage for risk (Geifman & El-Yaniv). Here we connect predicted-class precision, true-class recall and the class composition of accepted cases under controlled lensing shifts. The replication tests whether a previously noticed probability failure recurs on fresh draws. This synthesis is retrospective. It makes no priority claim.

**Design.** Train on a reference distribution of smooth, cold dark matter (CDM) and vortex simulations. Freeze probability ensembles before varying optics, noise, foreground diversity, source morphology, subhalo populations and combined conditions. Retain paired lens identities when changing conditions. Separate the first evaluation from the fresh study. Previously defined shifts remain familiar even when pixels are new. Ensembles are fixed and repeated conditions are dependent. No interpretation as independent survey replications.

**Table A · Calibration and class loss in the initial study.** On the largest lens-diversity shift, define gap as mean maximum probability minus precision among vortex predictions. Recall conditions on true vortices. The joint test uses the larger one-sided p-value from paired McNemar recall loss and bootstrap gap growth, with Holm correction across 19 tests. Intervals describe gap growth only and are pointwise. The separate test for greater growth than the CDM gap lacked support.

|Ensemble|Recall reference → shift|Gap growth [95% interval]|Joint Holm p|
|---|---:|---:|---:|
|Pretrained residual|0.9848 → 0.0760|0.3811 [0.3305, 0.4309]|0.0018|
|Scratch residual|0.9692 → 0.1876|0.3325 [0.3013, 0.3640]|0.0018|
|Small transformer|0.9752 → 0.0620|0.1781 [0.1204, 0.2367]|0.0018|

**Table B · What scalar image statistics explain.** The initial descriptive logistic control uses total brightness, quantiles, radial profile, ring radius and ellipticity after per-image scaling. It has no explicit lens model. A strictly flux-only result is unavailable. The control cannot establish what a network learned. Show all conditions in the supplement. Illustrative rows below use class-stratified lens bootstrap intervals for the control alone. Repeated sources can narrow them.

|Accuracy|Scalar control [95% interval]|Pretrained residual|Scratch residual|Transformer|
|---|---:|---:|---:|---:|
|Reference|0.7877 [0.7791, 0.7965]|0.9848|0.9664|0.9760|
|Mild added noise|0.3336 [0.3333, 0.3340]|0.6676|0.6479|0.7189|

**Fresh evaluation.** Multiclass Brier is the mean squared Euclidean distance between the probability vector and one-hot label. Uniform probabilities give 2/3. It reflects discrimination as well as calibration. The abstract counts only shared shifts. The original observation was exploratory. Its fresh descriptive replication was prespecified. No matched scalar control is available on these fresh images.

**Interventions.** Distinguish changes in confidence, last-layer uncertainty, calibration before pooling, selective answering and retraining under randomized conditions. Report the full families, Holm decisions, seed agreement and clean safeguards. For the pretrained residual model, randomized retraining helped but did not fix the fiducial subhalo-population shift. It fixed no unseen family under the prespecified rule. The clean one-sided 95% upper limits were 0.1723 for accuracy loss and 0.3417 for worst-class Brier increase. The clean safeguard failed.

**Figure C · Which examples remain?** Feature-based abstention (M1) ranks class-relative distances using a frozen clean validation reference and acceptance threshold. It leaves probabilities unchanged. The table shows the fresh fiducial subhalo-population shift. The final columns are a separate post hoc audit of true CDM refusals with no new uncertainty estimates. The clean fractions are approximate. Missing class counts stay missing.

|Ensemble|All-case error before refusal|Answered|Error among answers|CDM refused on shift|CDM refused on clean|
|---|---:|---:|---:|---:|---:|
|Pretrained residual|0.3380|0.6167|0.00108|2,499/2,500|about 45%|
|Scratch residual|0.3428|0.5735|0.00535|2,500/2,500|about 33%|
|Small transformer|0.3427|0.8857|0.36128|unavailable|unavailable|

**Interpretation and supplement.** Low conditional error coexists with near-total exclusion of one true class in the residual ensembles. Competing explanations include weak information in the simulator, changed class mixtures and brightness sensitivity. Report gaps with predicted counts, class recall, risk–coverage curves where archived, and undefined cells wherever denominators vanish. Preserve failed contrasts and the exploratory within-class reversal of pooled rankings. Keep the initial signal-ranking subset explicit (26,000 lens-condition rows, 9,000 outside by design, 0 nonfinite exclusions). Resample paired lenses within class and use source clusters where the fresh analysis specifies them. The auxiliary observed-source training and validation sets shared source identities. Its test sources were separate. Record the earlier export interruption, aggregate significance counts visible before deterministic repair, and unchanged aggregate counts afterward.

**Limitations and release.** Synthetic labels, idealized instrument models and reused shift definitions limit generalization. An observed background inside a simulated lens remains a simulation. This study measures neither blind localization nor an observed dark matter signal. An independent paired localization hypothesis remains untested. Verify simulator attribution, image licences, weight terms and anonymized supplement metadata before release. Withhold uncleared assets.

### Impact statement

A catalogue selected by confidence can preferentially omit an entire simulated population. Using such a catalogue to infer cosmic abundance without an independently measured selection function risks biased conclusions. Release aggregate diagnostics and simulation recipes where permitted. Avoid transferring operating thresholds to survey images.

### AI Disclosure Statement

Generative AI assisted with hypotheses, mathematical reasoning, experimental design, literature synthesis, code and test generation, analysis checks and drafting. Automated reviewers challenged calculations and interpretation. These checks do not constitute independent human replication or scientific peer review. Authors remain responsible for verifying claims, originality, permissions and citations.

## IAU FM12 draft

**When a strong-lens classifier loses a class under changing observing conditions**

For surveys such as Euclid and Rubin, confidence in a simulated lens label can be misleading when the foreground population changes. We compared residual networks and a vision transformer on simulated smooth lenses, cold dark matter substructure and vortices. We paired lenses across observational shifts, assessed calibration by predicted class, and measured recall by true class. We included a control based on scalar brightness and shape and examined the trade-off between error and the fraction of images retained. With broader lens diversity, vortex recall fell while confidence increasingly exceeded precision among vortex predictions. In a prespecified descriptive replication with fresh images, the ensembles scored no better than uniform probabilities by mean Brier score on most shared shifts. No intervention met its overall registered criterion. We recommend reporting class coverage alongside error when using simulations to design survey selection. This work does not estimate subhalo abundance or detect dark matter in survey data.

**Presenter note outside the abstract.** Show the descriptive control in Table B and post hoc refusal counts in Figure C with their original status. Retain the disclosure above in the submission materials.

## Primary references

- [Alexander et al., domain adaptation for simulated strong lenses](https://arxiv.org/abs/2112.12121)
- [Guo et al., calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
- [Ovadia et al., predictive uncertainty under shift](https://arxiv.org/abs/1906.02530)
- [Geifman & El-Yaniv, selective classification](https://arxiv.org/abs/1705.08500)
