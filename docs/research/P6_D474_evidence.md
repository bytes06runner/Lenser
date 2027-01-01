# Small-halo localization · Hypothesis and external challenges

[Manuscript evidence table](../generated/P6_D474_evidence.md) ·
[Audits](../audits/P6_D474_review.md) · [Screen contract](P6_D472_screen.md).

## Scientific question

The proposed contribution within Lenser is a controlled comparison
of **which galaxy supplies the smooth training control**. At inference
each method receives only one noisy exposure. We ask whether the matched
training term teaches a spatial model to preserve a small perturbation
against misleading arc structure. A better image reconstruction or more
nearby guesses at an unconstrained alarm rate would leave that question open.

In [D-472](P6_D472_proposal.md), let m be the injected score difference
between the target and an outside site, and s the smooth difference at
the same sites. The auxiliary term contains (margin − m + s)². Keeping
or exchanging the source within a common foreground can change the −2ms
interaction. The other smooth terms can change too because the recipient
defines the target and mask. The contrast identifies the training
intervention as a whole. Novelty beyond these experiments is unverified.

**Strongest alternative.** Matched smooth examples may simply regularize
the score at bright arc edges, where shot variance and training masks
also vary. A gain over Disk alone cannot separate that explanation from
useful pairing. Swapped shares the foreground and training design but
changes the smooth source. Rival isolates the outside-site penalty.
The two physical banks control for template choice. Training uses
independent twin noise. Coupled evaluation noise is restricted to
estimating within-pair changes, with each view scored in isolation.

**Refutation.** An adequately precise upper bound below the prespecified
useful gain against Swapped would contradict the useful-pairing hypothesis
in that population. Similar performance with a wide interval is inconclusive.
A gain confined to threshold changes without nearest-site improvement
would undermine the localization mechanism. Excess smooth alarms, loss of
target lift, unresolved derivatives or a missed simultaneous bound prevent
advancement. A shortfall in an operational gate alone says nothing about
the physical hypothesis. Publish all failures and splits by brightness,
source family and position. Do not select a replacement arm.

## Applicable external challenges

These are two complementary challenges selected by endpoint compatibility.
Neither has a matched result here. No external code or weights were incorporated.

|Challenge|Implementation and rights|Necessary adaptation|
|---|---|---|
|Learned map · [Tsang, Şengül & Dvorkin, §§2–3](https://arxiv.org/html/2401.16624v1#S3)|U-Net subhalo pixel probability, global maximum and its coordinate. No verified author detector commit, licensed weights or full selection manifest in the reviewed evidence. [Ostdiek et al.](https://doi.org/10.3847/1538-4357/ac2d8d) provide a related mass-bin segmentation design.|Independently implement and explicitly label a Tsang-style adaptation. Freeze architecture, disk target, optimizer, updates, validation, output grid and probability-to-null rule. The publication uses bright-region placements and reports position precision conditional on detection. Count all injections here, including misses in dim regions.|
|Physical search · [Nightingale et al., §3.7](https://doi.org/10.1093/mnras/stad3694)|[Paper workspace](https://github.com/Jammy2211/autolens_subhalo/tree/6537736571db428e01a7b04a6dfe682e3886d628), [MIT](https://github.com/Jammy2211/autolens_subhalo/blob/6537736571db428e01a7b04a6dfe682e3886d628/LICENSE). Fit smooth and perturbed lens models in restricted regions, refine a candidate, estimate its position.|Replace visual search boxes with the common blind footprint. Lock nuisance family, masks, mass definition, truncated profile, priors, sampler, refinement budget and position estimator. Report failures, multimodal ambiguities and total compute. A sensitivity map with a known injection site does not perform this search.|

### Reproducibility limits

The [grid export](https://github.com/Jammy2211/autolens_subhalo/blob/6537736571db428e01a7b04a6dfe682e3886d628/subhalo/paper/to_json/evidence_subhalo_grid.py#L54-L68)
disables evidence and reports the maximum log-likelihood improvement over cells.
The [refinement export](https://github.com/Jammy2211/autolens_subhalo/blob/6537736571db428e01a7b04a6dfe682e3886d628/subhalo/paper/to_json/evidence_subhalo_3.py#L47-L87)
differences log evidences. The [API](https://github.com/PyAutoLabs/PyAutoLens/blob/95b6da770c6d0daed687175b4ee59cafbd0eccad/autolens/lens/subhalo.py#L43-L78)
distinguishes these statistics. The exporters also default to different
source reconstructions. For the physical challenger, specify evidence
ranking and a common reconstruction before any data access. Retain the
refined log-evidence difference versus its matched smooth null as the
prospective image statistic. Recalibrate over the entire search.

Study dependency revisions link to the corresponding MIT notices for
[PyAutoLens](https://github.com/PyAutoLabs/PyAutoLens/blob/95b6da770c6d0daed687175b4ee59cafbd0eccad/LICENSE),
[PyAutoFit](https://github.com/PyAutoLabs/PyAutoFit/blob/342b0be8fceac71eea11bcd998f5a7f0d7a0a14b/LICENSE),
[PyAutoArray](https://github.com/PyAutoLabs/PyAutoArray/blob/5a9f31f9798e503eb17ac8e4cd00d3f9de932e63/LICENSE),
[PyAutoGalaxy](https://github.com/PyAutoLabs/PyAutoGalaxy/blob/ad43356b531e9dc55a7721b70caab4ae204a6bfb/LICENSE)
and [PyAutoConf](https://github.com/PyAutoLabs/PyAutoNerves/blob/6f27ac721b2b68c2b93100e89027118ff3c9d64a/LICENSE).
The [workspace notes](https://github.com/Jammy2211/autolens_subhalo/blob/6537736571db428e01a7b04a6dfe682e3886d628/README.rst#L31-L48)
describe omitted outputs. Reproduction, the complete runtime, derivative
rights, data access and computational feasibility require separate checks.

The [reviewed DeepLense ResNet](https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/networks/resnet.py#L38-L61)
and [equivariant head](https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/deeplense_domain_adaptation/networks/equivariant.py#L115-L134)
are [MIT-licensed classifiers](https://github.com/ML4SCI/DeepLense/blob/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball/LICENSE).
Their class predictions supply no sky position. Preserve a separate
[classification comparison](P6_D453_comparison.md) using documented
disjoint validation IDs for checkpoint selection. No inference from
classifier accuracy to blind localization or confirmed dark matter.

## Minimum matched design

- Before scoring, freeze a separate external comparison with its own
  multiplicity allocation. Preserve the original decision arms and
  all D-472 calibration, exclusion and reporting rules.
- Match disjoint physical groups, training access, image bytes, prior
  information, PSF, noise, lens and source distribution, halo convention,
  blind footprint, coordinates, search allowance and angular tolerance.
  Verify units, sign, grid registration and tie handling independently.
- Use full-search negative maxima and identical calibration and confidence
  rules for each method. Freeze thresholds before evaluation. Report
  unconditional joint recovery and smooth alarms with group-level
  uncertainty, paired switches, invalid fits and runtime. Separate
  conditional precision from absolute recovery. A positive probability
  everywhere needs an explicit no-halo option for nearest-site comparisons.
- Keep [source identity](P6_D465.md), [attribution](P6_D466.md) and
  [geometry](P6_D459_director.md) prerequisites. Follow simulation with
  independent observed-source injections and then independent real-lens
  evidence. Report each population separately. No observation or external
  execution is authorized by the table.
