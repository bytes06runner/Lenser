# Blind small-halo localization · Evidence for a manuscript

**Question.** Does matching the training control to the same source
improve the probability of an alarm at the right location in one unseen
noisy image, at a controlled smooth-image false-alarm rate?

|Evidence tier|Population and contrast|Supported result|Limit|
|---|---|---|---|
|Engineering · [D-472](P6_D472.md) and [D-473](P6_D473.md)|Algebra, then serial and concurrent schedules on the same artificial arrays|24 feature channels passed the numerical check. Exact schedule parity, worst effective 2.223236334 s per exposure.|No physical timing or recovery estimate.|
|Engineering · [D-474](P6_D474.md)|Excluded circular physical controls|NO-GO, 0/8 completed. Astropy configuration stopped startup.|No field or fit validation.|
|Prospective simulation recovery · [D-472](../research/P6_D472_screen.md)|Independent procedural source blocks, blind search|Unmeasured. No learner trained or calibrated.|No estimate for the candidate.|
|Observed-source injection · [D-267](P6_arc_scale.md#guarded)|Previously examined COSMOS light in simulated lenses. Hidden injected mass 5e+08 solar masses before truncation.|Paired change in located fraction +0.0000 [-0.0417, +0.0278]. Smooth alarm change +0.0139 [-0.0278, +0.0417].|Development only. Historical masks, cohorts and cutoffs.|
|Independent observed-source injections|Rights-cleared unseen Hubble or Webb sources|Unrun.|Requires identity, attribution, independence and geometry gates.|
|Genuine observations|Independent real lens systems with separate supporting evidence|No validated result.|No dark-matter detection claim.|

## Historical comparison on the same development galaxies

|Guarded search|Nearby without a cut|Alarms on injections|Located among all injections|Smooth alarms|
|---|---:|---:|---:|---:|
|reference_coarse|11/72|5/72|1/72|2/72|
|small_fine|14/72|6/72|1/72|3/72|
|both_fine|14/72|6/72|1/72|3/72|

The historical threshold used descending rank 5
on 80 separate smooth calibration images, floored at zero.
Located means a strict exceedance and position within 0.3 arcsec.
The intervals compare both_fine minus reference_coarse in fractions. Exploratory 95%
percentile intervals use 5,000 whole-galaxy resamples
with calibration refitted separately, without multiplicity correction.
The rows share controls and cannot be pooled.
[Independent audit](../audits/P6_arc_scale_review.md) · [Original calculations](../../scripts/s3_arc_scale_report.py).

## Prespecified future contrast

[Paired](../research/P6_D472_proposal.md) must pass against both Guarded
banks, Disk, Rival and Swapped. All 6 arms use the same
anonymous crops. Reserve 128 smooth calibration groups and
640 independent evaluation groups. The armwise upper bound
must respect 0.10 at the frozen high cutoff.
Use the closed 0.3 arcsec radius, count all misses,
and report unique nearest-site gains separately. Preserve the adverse
high versus low cutoff comparison, absolute floor, lift and simultaneous
paired bounds. See the [full rules](../research/P6_D472_screen.md)
and [external benchmark definitions](../research/P6_D474_evidence.md).
No matched superiority test has been completed.
