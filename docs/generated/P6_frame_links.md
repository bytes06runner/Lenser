# D-464 · Cross-check of shared MUSE observations

[Initial screen](P6_frame.md) · [Archived links](../../results/p6/s3_frame_links_v1.json) · [Review](../audits/P6_D464_review.md)

**Post-screen audit.** The sky cuts and original exposure pairs are unchanged. Each shared ESO observation ID now links the corresponding cube products.

Among 4,301 intersecting cubes, 393 list multiple observation IDs. Of 2,905 distinct IDs, 92 span more than one original component, touching 36 components.

Intact grouping | Nominal blocks | Geometry minimum | Combined minimum | Combined shortfall
--- | ---: | ---: | ---: | ---:
Product overlap | 607 | 185 | 923 | 316
Plus shared observation IDs | 586 | 185 | 923 | 337

These rows describe the same observations. Never add them. Shared ID links provide a precaution against counting reused observations. The remaining blocks can still share raw data, calibrations or physical sources. No host has passed the independent identity and validation requirements.
