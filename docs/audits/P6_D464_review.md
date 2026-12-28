# D-464 · Independent review of the fixed Hubble–MUSE screen

**PASS for the nominal observation calculations. BLOCKED for galaxy
admission.** This is a review of feasibility in development. It confers
no detector result or permission to access science products.

[Screen](../generated/P6_frame.md) · [Shared observation check](../generated/P6_frame_links.md) ·
[Decision](../research/P6_D464.md)

| Question | Evidence | Status | Independent check |
|---|---|---|---|
| Did the selection precede the inventory? | [Frozen plan](../research/P6_D464_plan.md) and [receipts](../../results/p6/s3_frame_v1.json) | PASS | Provenance reviewer compared the selection, plan, configuration and reader byte for byte with `516666b`, checked retrieval times, digests, requests, row counts and distinct IDs. Public release cutoff and local receipt times are distinct. |
| Do the exclusions reconcile? | [Selection](../../scripts/s3_frame.py) and [counts](../generated/P6_frame.md#exclusions-by-first-applicable-reason) | PASS with scope limits | Reviewer verified retired roots, flag and duration handling, excluded shapes, scale and the accessible COSMOS, SLACS, field and retired masks. The Euclid exclusions reconciled by count. Only the primary local replay used the earlier checksummed Euclid coordinates. No new Euclid data acquired. |
| Are the reported pairs real polygon intersections? | [Graph](../../results/p6/s3_frame_v1.json) | PASS for recorded endpoints | Geometry reviewer checked the archived endpoints using alternate tangent origins, a subdivided equal-area projection and spherical arc and winding tests. The edge set and numerical floor agreed. Endpoint verification alone cannot establish completeness of excluded products. |
| Do matching and components reproduce? | [Certificate](../../scripts/s3_frame_report.py) and [fixtures](../../tests/test_s3_frame.py) | PASS | Independent maximum flow, a covering set of equal size and union-find agreed with the sparse solver. Tiny exhaustive fixtures compare matching size with enumeration. |
| Can products in distinct components share observations? | [Link audit](../generated/P6_frame_links.md) and [links](../../results/p6/s3_frame_links_v1.json) | PASS for documented links | Both reviewers identified observation reuse. The geometry reviewer independently reproduced closure across shared ESO tokens. The post-screen diagnostic joins existing endpoints only. Use the smaller count when discussing linked observations. |
| Do these records qualify independent galaxies? | [D-459](../research/P6_D459_director.md#5-what-could-qualify-new-galaxies) and [metadata review](../research/P6_D464.md#stop-and-exact-missing-evidence) | BLOCKED | The reviewer found no independently selected, licensed component reference with the required validation in the specified metadata. Short exposures, chip gaps and shared calibrations can remain. No attempt to infer eligibility from count, scale or positive duration. |
| Is small-halo performance improved? | No detector run | UNTESTED | The holdout remained sealed. |

## Reproduction and fixes

The clean producer `124fd11` wrote the snapshot committed at `d215180`.
The frozen TAP reader matched, but the original lock checker omitted it
from the explicit file list. The check now includes that reader. Local
replay from the unchanged payloads reproduced the entire archive.
The original provenance captured Astropy, Shapely and GEOS. The SciPy
version used locally is also recorded in the follow-up run.

The observation-ID check followed reviewer feedback. It is a sensitivity
analysis, separate from the frozen count. The producer at `faaab33`
parsed only the original ESO metadata with the pinned digest. It splits
comma-separated identifiers and connects all products sharing a token.
A repeated token motivates conservative grouping. It does not by itself
demonstrate identical detector pixels. A different token cannot rule out
shared parentage. The [offline replay](../../scripts/s3_frame_links_report.py)
compares graph traversal with a sparse connectivity check. No threshold,
frame, allocation or frozen result was changed.
