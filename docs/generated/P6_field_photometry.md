# D-437 · Optical photometry screen

[Method](../research/P6_field_photometry.md) · [Audit](../audits/P6_field_photometry_review.md) · [Input versions and hashes](../../data/manifests/3dhst_v4_1_photometry.json)

Field-specific ASCII tables. F814W AB magnitude at most 22.5. A row passing these cuts might still be a blend or an unusable source.

Field | Bytes | Rows | In cap | Galaxy and quality | Valid band | Bright
--- | ---: | ---: | ---: | ---: | ---: | ---:
AEGIS | 44228525 | 41200 | 37731 | 12963 | 12932 | 836
UDS | 37790346 | 44102 | 44102 | 13382 | 10357 | 640
Total | 82018871 | 85302 | 81833 | 26345 | 23289 | 1476

Exclusions are incremental. Missing means a nonfinite value or the -99 sentinel. The remaining invalid band measurements have nonpositive flux, error or weight.

Field | Outside | Quality or classification | Missing | Other invalid | Fainter
--- | ---: | ---: | ---: | ---: | ---:
AEGIS | 3469 | 24768 | 0 | 31 | 12096
UDS | 0 | 30720 | 3009 | 16 | 9717

The ceiling is 1476 catalogue rows for 923 required groups. Planning target before losses is 1154. Difference from the hard minimum is +553. 0 groups qualified.

GOODS-N was excluded because of the following release limitation — F814W flux, error and weight absent from v4.1 field schema.
