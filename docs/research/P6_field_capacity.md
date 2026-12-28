# D-454 · Can evidence on close neighbours qualify the development sample?

**Decision · Keep intake closed.** Published recovery tests add evidence
about *how* blends fail. None reviewed supplies validated physical identities
and differential position errors for the required population in both
fields. The [new bound](../generated/P6_field_capacity.md) shows why
discarding all deblended rows or relying on the strict later visit pairs
for every such row cannot fill the current design. No detector was tested.

[Prior decision](P6_D453_comparison.md) · [Independent review](../audits/P6_field_capacity_review.md)
· [Archived design](../generated/P6_field.md)

## The requirement that the catalogue must meet

Keep [D-435](P6_D435_plan.md) and [D-437](P6_D437_plan.md) unchanged.
The optical F814W cut defines the candidate population. The positions
come from a different measurement, the filtered, locally weighted
F125W, F140W and F160W detection light defined in [D-448](P6_field_centroid.md).
The centre can move when the software changes which pixels belong to
each neighbour. A detection, a correct identity and a well-measured
position are separate outcomes.

This is an exploratory feasibility calculation after examining the
published summaries, without opening a new field or changing any
selection. It uses the [optical counts](../generated/P6_field_photometry.md),
[photometry flags](../generated/P6_field_ambiguity.md) and [compatible
visit counts](../generated/P6_field_transfer.md). The generator checks
the archived parent revisions, roster linkage and metadata. It does
not read raw catalogues, cross-match individual galaxies, repeat
footprint queries or use any detector outputs.

### Why the overlap limit holds

Assume the existing roster alone must supply G disjoint physical groups
with a distinct screened row representing each. For each field f let
N_f count screened rows and D_f count rows carrying the [SExtractor
deblending bit](https://sextractor.readthedocs.io/en/latest/Flagging.html).
Count each row once even when several bits are set. A warning about
aperture light alone is different. Use the optical catalogue version
only, given the [release flag discrepancy](P6_field_positions.md).

At a fixed D-444 margin let P_f count centres with strict internal
support and a verified later visit pair through a compatible filter.
Take the union across bands. A single later frame, a backup frame in
one visit and a pair in another band cannot replace that count.

- At least `max(0, G − sum over other fields of N)` representatives
  must come from field f. These individual bounds need not be attained
  together.
- At most `U = sum_f (N_f − D_f)` rows lack the bit. At least
  `max(0, G − U)` representatives must therefore carry it.
- At most `C = sum_f min(D_f, P_f)` rows can carry the bit and have
  that repeat support, even assigning all possible overlap favourably.
  At least `max(0, G − U − C)` representatives must carry it outside
  that support. This is a counting bound with no assumption of random
  overlap. A group with several eligible aliases consumes multiple
  rows but still contributes at most one independent group.

These limits are sharp given only the separate counts. To minimize
the last requirement, place as many repeat opportunities as possible
among the deblended rows in each field, then use the rows lacking the
bit and the supported deblended rows first. This is a proof by construction
on counts. It does not describe the actual intersection or prescribe
an allocation. Eligibility losses can make the constraint tighter or
the design infeasible. No inference about galaxies outside the roster
or the availability of other observations follows. The margin rows
describe overlapping opportunities and must never be summed.

## New evidence against the actual requirement

| Targeted check | What the study establishes | What is still missing |
|---|---|---|
| **EGS / AEGIS** · [Lai et al., section 6.2 and figures 23–24](https://arxiv.org/html/2609.16982#S6.SS2) | F160W mock pairs with known positions, empirical blur, noise and varying size, separation and contrast. Close pairs can be fitted as one object. A brighter companion can bias a measurement even after both objects are recovered. | This tests GALAPAGOS-2 on simulated pairs. Recovery and structure biases cannot set a safe distance or a directional error limit for the 3D-HST weighted detection image. Do not apply the paper's spacing to the catalogue minima. |
| **UDS** · [Simmons et al., sections 2.1 and 4.2](https://arxiv.org/pdf/1610.03070#page=3) and [interaction comparison](https://arxiv.org/pdf/1610.03070#page=23) | Galaxy Zoo includes UDS. The comparison with CANDELS visual votes illustrates ambiguity between interactions and nearby companions. | Pooled morphology judgements on Hubble images cannot establish UDS-specific positions, a complete roster of missed neighbours or independent identities. The cited sample does not supply an EGS counterpart. |
| **Both fields** · [RUBIES parent catalogue, section 2.3](https://arxiv.org/html/2409.05948#S2.SS3) and [Weibel et al., image processing](https://arxiv.org/pdf/2403.08872#page=3) | Despite substantial catalogue overlap, visual checks found single DJA detections corresponding to multiple W24 components. Both draw on Webb imagery with related reductions. | This is evidence of sensitivity to extraction choices, distinct from the earlier slit coverage review. A quality-flag match radius is not an error bound. The comparison gives neither adjudicated identities nor separate rates transferable to each Lenser field. |
| **Both fields** · [Finkelstein et al., detection](https://arxiv.org/html/2106.13813#S2.SS2) and [selection experiments](https://arxiv.org/html/2106.13813#S6.SS1) | F160W source insertion in the CANDELS fields tests detection. Later multiband recovery uses a positional matching cutoff. | Counting a recovery inside a preset radius cannot validate the radius or exclude swaps. The field-specific completeness estimates do not calibrate our pairwise position errors. |
| **Controlled pairs** · [Boucaud et al., section 2](https://arxiv.org/html/1905.01324#S2) | Known translations of isolated CANDELS cutouts let a method be checked against individual components. | Cleaning the input masks, centring the primary and avoiding inner overlap omit important failure cases. Transfer to real crowded galaxies requires separate validation. |

### Why catalogue errors alone cannot close the gap

[MAST defines Dsigma](https://mast.stsci.edu/api/v0/_h_s_c__matchesfields.html)
as scatter of radial offsets from a match. For the definition on that
page, opposite vectors of equal length give zero radial scatter despite
a nonzero separation. Verify any release-specific schema before use.
[HSC v4 registration](https://outerspace.stsci.edu/spaces/HSC/pages/421462929/HSCv4%2BAstrometry)
also adjusts overlapping frames using the matches. Its [FAQ on doubling](https://outerspace.stsci.edu/spaces/HSC/pages/421462898/HSCv4%2BFAQ%2BHubble%2BSource%2BCatalog)
documents splitting of some detections into multiple IDs. These are
reasons to retain conflicting assignments, not fresh measurements for
this cohort. The [formal centroid errors](https://sextractor.readthedocs.io/en/latest/Position.html)
also omit neighbour contamination, pixel correlations and detection
bias. A common frame shift cancels in the separation. A differential
bias repeated across visits can remain invisible to a repeatability test.

## What evidence would change the decision?

The useful next product would be a **blind component-recovery record**
on a representative reference population, including difficult deblends
outside the repeat footprint. It could be an independent field-specific
reference or a validated transfer with support for these cases.
A new release would need a fresh capacity and provenance review.

1. Demand documented rights, independent parent exposures and reference
   ancestry, field, processing version, footprint and a complete truth
   roster before matching. Include faint components and neighbours
   outside the measured search. Do not allow the catalogue being checked
   to choose its preferred reference. Keep all plausible assignments.
2. Require known-input checks upstream of sky estimation and deblending,
   with independent placement, the correct detection operator and
   controls retaining the original background. Vary orientation, clumps,
   colour, contrast, separation, missing outskirts, masks and boundaries.
   Separately validate on real extended pairs. Keep the [signed sky and
   missing light requirements](P6_field_outskirts.md).
3. For independent validation blocks, report displacement vectors,
   covariance including registration, and all merges, splits, swaps,
   missed neighbours and quarantines. A safe quarantine still costs
   coverage. Group connected frames and calibrations. Errors in shared
   fields cannot be estimated by treating many insertions as independent
   sky observations.
4. Before outcomes, specify a tolerable displacement and budgets for
   correspondence, reference and transfer failure under [D-449](P6_D449_plan.md).
   Count a block failure if any unsafe exclusion or identity error occurs.
   For n representative independent blocks with a common failure rate p,
   the chance of zero failures is `(1 − p)^n`. Inverting this gives the
   [exact one-sided bound](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm)
   `p_upper = 1 − δ^(1/n)` at confidence `1 − δ` when none fail.
   For a rate at most ε this requires at least
   `ceil(log(δ) / log(1 − ε))` such blocks under that zero-failure
   outcome, with ε and δ strictly between zero and one. Use full
   binomial inversion if failures occur and its assumptions hold.
   This is a planning identity. No validation block counts or numerical
   risk allocations have been established.
5. For each stratum s with K_s deployment blocks, bound total deployment
   risk by summing `K_s × p_upper,s` plus separately allocated risks.
   Use simultaneous confidence bounds, budgeting the sum of confidence
   errors separately. A bound on unsafe exclusions does not prove enough
   usable groups. Validate coverage and the [expanded sample design](P6_D453_comparison.md)
   before allocation. Geometry testing remains conditional on qualification.

**Stop here on the current evidence.** No threshold or cohort change.
Do not acquire data, repeat screening, tune on the retired scenes, train
a detector or open v3. No phase change. This feasibility result can
inform methods reporting but supplies no model-performance claim.

### Reproduction

From a full checkout containing generator `cf8027f` and the report,
use the project environment. No original survey files are required.

```sh
.venv/bin/python scripts/s3_field_capacity_report.py | diff -u docs/generated/P6_field_capacity.md -
.venv/bin/python -m pytest -q tests/test_s3_field_capacity.py
```
