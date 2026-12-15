# Spatial learning for the Stage 3 development comparison

## What changes in Lenser

The practical question is whether a single observed lens can be scored reliably when the
galaxy, deflector and observing conditions differ from those that made classification easy.
A useful method has to catch more injections at a given false-alarm rate, or cut false alarms
at a given recovery rate. Compare on identical scenes. Report the clean cost and class
probability error too. A score from a different simulation recipe cannot answer this question.

## Where the ideas come from

The [DeepLense project index](https://github.com/ML4SCI/DeepLense) lists transformer
classifiers, rotation-aware networks, self-supervision, source reconstruction and transfer
methods. Its [project page](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html)
also separates work on fast simulation from work on dark-matter classification.
The existing [literature review](../related_work.md) gives the evidence and the citation
status of individual works. The comparisons below are design context for development.

| Approach | What is learned | What Lenser checks |
|---|---|---|
| DeepLense classification and domain adaptation, including `alexander2021` | Class scores and transfer across simulations | Whether the scores separate injected and smooth images when the main lens varies, and whether probability estimates remain useful |
| Spatial detection, including `tsang2024` | Where subhaloes might be present in an image | Whether the pattern of *image changes* can supervise a correction to an existing classifier |
| Arc-weighted pooling in the Lens-LeJEPA workshop manuscript listed in the literature review | Representation learning using geometric consistency | Whether fixed rings add information beyond edge weighting and equally sized controls on a frozen encoder |

The workshop manuscript remains outside the verified paper bibliography. The annular probe
borrows the pooling idea only. It does not reproduce pretraining, patch correspondence or
adapter training. Likewise, the change-map experiment does not reproduce a segmentation
benchmark. Different supervision, mass ranges, source populations and observing conditions
rule out ranking these published approaches by comparing headline numbers.

## Experiments

**D-179** teaches a small network to correct a frozen student's scores. Only during training,
a simulated smooth counterpart shows which regions change under injection. The target can
respond to distributed magnification as well as local changes. The location control moves
the same energy to other positions while preserving each map's values. The classification-only
arm checks whether the extra trainable parameters suffice. The original student checks whether
we have accomplished anything useful for the existing classifier. All heads see the same
observed training images, with identical initialisation and batches within each seed.
See `scripts/s3_spatial_job.py` and `scripts/s3_spatial_review.py`.

**D-180** weights the frozen features by edges and measures them in concentric bands.
The matched controls replace the bands with scrambled memberships or with whole-image
statistics. The image centre is fixed. The bands are not fitted to the Einstein radius and
edge strength can increase with detector noise. This development comparison uses the same
scenes and source partitions as D-177. See `scripts/s3_annular.py` and
`results/p6/s3_annular_v1.json`.

## Reading the evidence

Keep D-179 and D-180 within their own comparisons. D-179 learns on the training bank and
evaluates fresh independent detector draws on the development bank. D-180 learns a readout
on part of the development bank and uses the earlier matched views. Both reuse an encoder
selected with validation data. Bootstrap intervals condition on the fits, fixed thresholds
and observed seeds. They do not include the uncertainty from selecting a model or trying
several ideas. A promising result still needs an independent locked test.

## Outcome and next experiment

The aligned spatial correction fell behind the original student and the matched heads on
varied-lens ranking. Scrambling the annular labels performed similarly to keeping the true
ring memberships. Adjusting the class probabilities helped their average error but did not
establish better ranking. See D-181 for the limits and artifact paths.

A focused follow-up would train the early image features themselves on varied lenses, with
a matched frozen-feature control. Hold the number of distinct main lenses, observation draws,
training updates, seed order and classifier capacity fixed across comparisons. In particular,
measure the plain-lens cost of any varied-lens improvement. Keep point masses and extended
halo populations separate in the evaluation. A model that sees the simulator label at
inference would not answer this question. Resolve the training-bank familiarity screen before
choosing a candidate for a new registration.
