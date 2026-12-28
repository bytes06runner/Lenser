# D-463 · Capacity of the MUSEQuBES parent survey

[Decision and design](../research/P6_D463.md) · [Audit](../audits/P6_D463_review.md) · [Directions](../../data/manifests/d463_fields_v1.yaml) · [Exposure IDs and receipts](../../results/p6/s3_muse_fields_v1.json) · [Geometry rule](P6_D459_geometry.md)

[Parent](https://arxiv.org/pdf/2409.15423v1#page=3) reports 413 foreground galaxies in [16 fields](https://arxiv.org/pdf/2303.16933v2#page=4). This is the loose host ceiling. Exact eligible host count unknown. No host admitted. No additional credit for subsets, repeated sightlines or other surveys.

**BLOCKED.** Even granting every field outside the veto an eligible representative, the shortfall is at least 170 independent groups.

Counting rule | Upper bound on independent representatives | Required | Shortfall at least
--- | ---: | ---: | ---:
All discovery fields, even before exclusions | 16 | 185 | 169
Intact discovery cubes after prior vetoes | 15 | 185 | 170
Also keep entire intersecting Hubble stacks together | 14 | 185 | 171
Sensitivity only, ignore cubes and spend one exclusive ACS exposure per group | 68 | 185 | 117

These limits are alternatives. The last row applies only to the retrieved inventory. Each grants all unresolved identity, coverage, quality and rights checks in the survey’s favour. Any failures can only lower the corresponding capacity.

## Pointings and ACS/WFC F814W intersections

Guarded radius 0.028452°. Search cone 60″. All margins in degrees. Other is the nearest extra centre screen. A nonpositive prior margin vetoes the pointing. An exposure intersection alone cannot certify a usable stamp.

Field | COSMOS | SLACS | Euclid | Other | Exposures | HST programs
--- | ---: | ---: | ---: | ---: | ---: | ---
HE 0435-5304 | 83.282251 | 46.908429 | 2.413176 | 27.513600 | 2 | 13024
HE 0153-4520 | 110.164878 | 37.125493 | 18.361749 | 25.582992 | 2 | 13024
RXS J02282-4057 | 105.681572 | 32.777546 | 15.039956 | 18.269583 | 2 | 13024
PKS 0405-12 | 85.647278 | 6.197120 | 15.894907 | 17.323191 | 2 | 13024
HE 0238-1904 | 106.580322 | 12.041119 | 12.531529 | 14.422292 | 4 | 14660
3C 57 | 116.427845 | 4.903141 | 24.349937 | 7.093841 | 4 | 14660
PKS 0552-640 | 77.145051 | 60.908519 | 4.848240 | 42.211399 | 4 | 14269
PB 6291 | 129.561851 | 7.401557 | 40.065733 | 16.708438 | 4 | 14660
Q 0107-0235 | 129.575014 | 7.398377 | 40.064250 | 16.718091 | 4 | 14660
HE 0439-5254 | 82.755645 | 46.868803 | 1.878571 | 27.637176 | 6 | 13024, 14269
HE 1003+0149 | -1.606035 | 2.577011 | 65.111276 | 31.453142 | veto | unqueried
TEX 0206-048 | 114.792964 | 3.982387 | 28.220670 | 1.758637 | 24 | 12564, 14660, 9760
Q 1354+048 | 56.140720 | 4.686218 | 71.298571 | 30.452256 | 4 | 14660
Q 1435-0134 | 66.403170 | 1.764630 | 73.701858 | 38.015214 | 2 | 13024
PG 1522+101 | 77.711685 | 8.699620 | 58.834207 | 44.483657 | 4 | 14269
PKS 0232-04 | 108.405311 | 6.131491 | 25.426638 | 4.170771 | 4 | 14269

30 retained CSV responses, 44,977 bytes of accepted payload. 15 fields with intersections. 144 product rows pair into 72 field–exposure memberships and 68 distinct exposures.

## Cross-field links

- PB 6291 / Q 0107-0235 has a guarded margin of -0.035382°. Mutual clearance fails.
- PB 6291 / Q 0107-0235 share `jd8e02lrq`, `jd8e02lsq`, `jd8e02m0q`, `jd8e02m2q`.

A shared exposure links observation histories. It cannot establish a host match. No ingest or geometry test took place.
