# D-439 · Are these independent position measurements?

[Method](../research/P6_field_positions.md) · [Review](../audits/P6_field_positions_review.md) · [Record](../../results/p6/s3_field_positions_v1.json)

All 85,302 rows matched by within-field ID. No centroid error columns or evidence of independent positions. No matching radius, membership assignment or mask download.

Field | Rows | Exact x,y pairs | Exact sky pairs | Outside envelope x,y / sky | Different flags
---|---:|---:|---:|---:|---:
AEGIS | 41200 | 7 | 0 | 0 / 0 | 152
UDS | 44102 | 44102 | 0 | 0 / 0 | 78

230 warning values differ. Keep the previously used photometric flags unchanged.

Field | Sky columns | Max absolute x / y (pixels) | Median / max separation (arcsec)
---|---|---:|---:
AEGIS | ALPHA_J2000 / DELTA_J2000 | 0.05 / 0.05 | 0.0092201615 / 0.01794581
UDS | X_WORLD / Y_WORLD | 0 / 0 | 0.0014330371 / 0.0025168506

## Post hoc representation check

Component mismatches after printing detection values at photometry precision. Each cell lists x, y, right ascension and declination in that order.

Field | Direct | Via binary32
---|---|---
AEGIS | 51, 145, 41181, 41087 | 0, 0, 0, 0
UDS | 0, 0, 0, 0 | 43560, 43618, 32479, 5232

Formatting alone can reproduce every coordinate with a single rule per field. The offsets cannot calibrate astrometric errors. Storage history remains unverified.

- New detection tables · 49,478,294 bytes (0.049478 GB)
- Including photometry · 131,497,165 bytes (0.131497 GB)
