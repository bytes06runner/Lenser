# Which gravitational lenses disappear when a classifier becomes more cautious?

*Anonymous manuscript outline · simulation study · working draft*

## Abstract

How reliable are class probabilities when a simulated strong-lens
classifier encounters different galaxies and observing conditions?
We study smooth, cold dark matter (CDM) and vortex labels. Under a wider
distribution of foreground lenses, true vortex recall fell while the
gap between confidence and precision for vortex predictions grew.
In a prespecified replication on fresh simulations, frozen ensembles
assigned class probabilities with mean Brier scores at or above the
uniform forecast on most previously defined shifts. None of the tested
interventions met its overall registered criterion. The analysis tests
the reliability of classification under distribution shift. [A1] [A2] [A3]

## Contribution and scope

The paper brings together measures that can disagree on the same images.
A brightness-only model tests how much predictive information is available
without spatial lens modelling. Class-specific analyses ask whether a
pooled ranking of mistakes transfers within each physical class. Reporting
which images still get answers exposes changes in the sample selected
for scientific interpretation. This synthesis is retrospective. Keep the
original status of each individual test. No literature-wide priority claim.
[A1] [A3] [A4]

## Methods and analysis plan

- **Data.** Distinguish the initial evaluation from its fresh replication.
  Describe the clean reference, point spread, noise, lens population,
  source morphology, subhalo population, line-of-sight structure and
  combinations. Label shifts covered by retraining, partially covered and
  unseen. Simulations using observed source light still have simulated
  deflectors and labels. [A1] [A2] [A6] [A7]
- **Comparators.** Contrast residual networks trained from scratch and
  from pretrained weights with a small vision transformer. Pair each
  architecture's ensemble accuracy with a logistic control fitted to clean
  training brightness statistics on the initial cohort. Mark the control
  unavailable on the fresh cohort. Do not reuse a score across cohorts. [A1]
- **Estimands.** For predicted class c, compute mean confidence minus
  precision among images assigned to c. Compute recall among images
  truly of class c. Report mean and worst-class multiclass Brier scores
  separately. Brier depends on discrimination as well as calibration.
  For abstention, show conditional error, overall coverage and coverage
  by true class. Conditional error is undefined with no answers. [A1–A4]
- **Uncertainty.** Report paired contrasts, pointwise intervals and
  Holm-adjusted decisions with the family and required seed agreement
  named. Preserve repeated conditions within a lens and cluster by
  source where specified. Report the initial unclustered descriptive
  intervals as such. Retain planned information subsets, exclusions,
  undefined rankings and failed hypotheses. A disagreement across seeds
  can block an effect label even when the pooled test passes. [A1] [A3] [A6]

## Registered and descriptive results

**Figure A · What brightness explains.** Put the brightness-only control
beside every original accuracy estimate. Its clean accuracy was above
chance and it approached the networks under many shifts. Under the mildest
noise change, all networks retained higher point estimates. This comparison
alone cannot establish what image features the networks used. [A1]

**Figure B · Where confidence breaks.** Plot the change in vortex recall
next to the change in the confidence gap for vortex predictions under a
wider lens population. Recall fell and the gap grew. The proposed larger
gap increase for vortex predictions than CDM predictions failed its
registered test. The fiducial subhalo condition also increased the gap
among predictions labelled CDM. Interpret that result with the composition
check below. [A1]

**Figure D · Replication and interventions.** Display every shared
condition, including exceptions to the uniform-forecast comparison.
Distinguish equal assignment of class probabilities from random hard
classification. In secondary analyses, scaling the pooled prediction
reduced log loss for the pretrained residual network and transformer
but raised it for the residual network trained from scratch. Report the smaller Brier
changes alongside log loss and the role of probability floors. [A2] [A5]

**Figure E · Overall decisions.** Show the registered fix criteria
alongside the clean safeguard. Domain randomization met the family
criterion only for the lens family. It missed the clean safeguard and
no unseen family met the retraining criterion. The extra comparison
against blur and noise augmentation did not meet its joint criterion.
[A3] [A6]

## Post hoc interpretation and sensitivity checks

**Figure B companion · Post hoc composition.** Under the fiducial physical
subhalo condition, each ensemble classified every true CDM image as
smooth. The confidence gap for CDM predictions describes a different
population. Low signal after a flexible lens refit coexisted with high
oracle and approximate linear-Gaussian prior-aware signal under fixed lens
assumptions. Show the predicted CDM denominators and true-class counts. [A4]

**Figure C · Ranking success can depend on class composition.** An
approximate linear-Gaussian prior-aware signal-to-noise estimate ranked correctness better than
confidence when pooling CDM and vortex images under the large lens shift.
Within CDM the ordering reversed for every architecture. Within the
vortex class, confidence ranked correctness below chance. Show these
descriptive readings next to the registered pooled estimate. Retrospective
comparisons using true class or observed outcomes cannot be deployed as
detectors. [A1] [A4]

**Figure D companion · Order of operations.** Calibrating each
member before pooling reversed the scratch model's log-loss result.
Keep this variant separate from the registered pooled analysis. [A5]

**Figure E companion · Post hoc coverage and retraining.** Report abstention
among true CDM images under both clean and fiducial physical subhalo
conditions. On the latter, low error among answered cases in the residual
networks accompanied near-total exclusion of CDM images. Show the
transformer's aggregate outcome separately because its class breakdown
is unavailable in the audit. For the pretrained residual network on
covered shifts, domain randomization reduced the share of errors made
confidently. Accuracy remained low under strong blur and noise. Clean
accuracy fell. For the augmentation comparison show
why a pooled difference could miss the seed rule. [A3] [A6]

## Competing interpretation and limits

Loss of class information could explain weak transfer. Within-condition
training recovered predictive information on selected shifts. In the
observed-source auxiliary study, training and validation shared galaxy
identities, affecting checkpoint selection. Test galaxies were held apart.
The separate binary check fixed the main lens. These diagnostics cannot
establish transfer to unknown lenses. Restoring reference contrast failed
its registered test. Changing the sampling grid alone increased worst-class
probability error. [A6] [A7]

An intervention that passes the original unseen-family and clean safeguards
while retaining useful CDM coverage would challenge the practical tradeoff.
Prespecify what counts as useful class coverage before testing such a
claim. This additional requirement played no part in the historical decisions.
[A3]

## Reproducibility, rights and disclosure

- Record the export failure that exposed aggregate significance counts,
  the deterministic serialization repair and the identical aggregate
  significance counts. No individual decisions were visible before the repair. [A7]
- Document the simulation software licences separately from pretrained
  weights, source imagery and derivative rights. Preserve attribution
  for the galaxy source collection under its recorded Creative Commons
  Attribution terms. Exclude the unverified third-party benchmark mirror
  from scientific comparisons. Withhold uncleared assets. Verify credits,
  file metadata and anonymity before circulation. [A7]
- **AI-use disclosure, draft.** AI tools assisted with code, test design,
  analysis checks, evidence organization, internal review and drafting.
  Internal automated reviews do not constitute independent human replication
  or peer review. The authors must verify the analysis, citations, licences
  and interpretation before submission.

## Separate future hypothesis · blind localization

Does pairing a perturbed image with a smooth training control of the same
source improve blind localization compared with exchanging that source
under the same foreground lens? A competing explanation is ordinary
regularization at bright arc edges. Compare the matched and exchanged
controls, ablations and frozen physical searches on identical unseen
images. Allow only one noisy image at inference. Count missed injections
in the denominator. Require an alarm within the preset angular tolerance
under the fixed false-alarm cap. An upper uncertainty bound below the
prespecified useful gain against exchanged controls would reject the
useful-pairing hypothesis in that population. A wide interval leaves it open.

The excluded physical checks reached serial scoring and stopped at the
concurrent time limit. The candidate was never trained or evaluated.
Separate simulated recovery, future injections using genuinely unseen
observed sources and independent real-lens evidence. No external localization
win or observational dark matter detection has been established. [A8]
