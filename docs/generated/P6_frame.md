# D-464 · Where do the public observations overlap?

[Decision](../research/P6_D464.md) · [Frozen plan](../research/P6_D464_plan.md) · [Exposure graph and receipts](../../results/p6/s3_frame_v1.json) · [Independent audit](../audits/P6_D464_review.md)

**Eligibility blocked.** These are nominal intersections. Physical host identities, usable stamp coverage and independent component validation remain unverified. No host or geometry group admitted.

Public release cutoff before 2026-12-28T00:00:00 UTC. Accepted metadata payload 16,590,975 bytes across both row and count responses, excluding schema checks and transport overhead.

Inventory | Returned | Retained | Intersecting products
--- | ---: | ---: | ---:
Hubble calibrated exposure | 40,012 | 31,099 | 5,730
MUSE reduced cube | 24,810 | 20,953 | 4,301

92,744 positive-area exposure–cube pairs above the numerical floor. 0 positive intersections at or below it.

Question | Count | Scope
--- | ---: | ---
Maximum disjoint product pairs | 2,546 | Every product used at most once, shared histories unresolved
Whole graph components | 607 | Keep all overlapping product chains intact
Geometry requirement | 185 | Independently qualified groups
Separate evaluation requirement | 738 | Additional disjoint groups
Combined requirement | 923 | Before training, calibration or any pilot

The matching has a certificate. A set of 1,558 cubes and 988 exposures touches every edge, so no matching can exceed 2,546 pairs. This limit applies only to the archived graph.

Even one qualified representative from every intact component would leave a shortfall of 316 for geometry plus evaluation in this frame. The number that would qualify for geometry alone is unknown.

## Exclusions by first applicable reason

Screen | Hubble exposures | MUSE cubes
--- | ---: | ---:
`COSMOS` | 2,791 | 464
`D463` | 18 | 94
`Euclid` | 802 | 59
`SLACS` | 272 | 46
`exposure_time` | 1,148 | 0
`prior_centres` | 3,814 | 669
`retired_id` | 68 | 0
`unsupported_polygon` | 0 | 43
`unverified_sampling` | 0 | 2,482

Unsupported polygons remain outside the frozen frame. A released product may contain shared observations or unusable pixels. Repeated observations and derived products confer no extra host credit.
