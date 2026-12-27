# D-444 · Filter compatibility of later checks

[Method](../research/P6_field_transfer.md) · [Review](../audits/P6_field_transfer_review.md) · [Record](../../results/p6/s3_field_transfer_v1.json)

Each triple counts centres with a later frame / backup in a later set / a verified later visit pair. All require strict internal support at the same margin. Backup and a pair are separate tests. A centre is counted once in the union.

Field | Margin (arcsec) | Strict | F125W | F160W | Compatible union | F140W pair excluded
---|---:|---:|---:|---:|---:|---:
AEGIS | 0 | 718 | 60 / 59 / 59 | 69 / 68 / 57 | 69 / 68 / 59 | 0
AEGIS | 1 | 704 | 57 / 56 / 56 | 65 / 65 / 56 | 66 / 65 / 56 | 0
AEGIS | 3 | 657 | 53 / 52 / 49 | 61 / 58 / 51 | 61 / 61 / 51 | 0
UDS | 0 | 631 | 34 / 34 / 0 | 0 / 0 / 0 | 34 / 34 / 0 | 22
UDS | 1 | 616 | 34 / 34 / 0 | 0 / 0 / 0 | 34 / 34 / 0 | 19
UDS | 3 | 562 | 31 / 31 / 0 | 0 / 0 / 0 | 31 / 31 / 0 | 16

## Sensitivity to individual later programmes

Remaining compatible single-frame centres after omitting each programme with a matching filter.

- AEGIS at 0 arcsec · without GO-13868 → 60, without GO-15103 → 9, without GO-17708 → 69.
- AEGIS at 1 arcsec · without GO-13868 → 57, without GO-15103 → 9, without GO-17708 → 66.
- AEGIS at 3 arcsec · without GO-13868 → 53, without GO-15103 → 8, without GO-17708 → 61.
- UDS at 0 arcsec · without GO-14721 → 34, without GO-15115 → 34, without GO-15862 → 0, without GO-16641 → 34, without GO-16879 → 34, without GO-17226 → 34.
- UDS at 1 arcsec · without GO-14721 → 34, without GO-15115 → 34, without GO-15862 → 0, without GO-16641 → 34, without GO-16879 → 34, without GO-17226 → 34.
- UDS at 3 arcsec · without GO-14721 → 31, without GO-15115 → 31, without GO-15862 → 0, without GO-16641 → 31, without GO-16879 → 31, without GO-17226 → 31.

These are footprint opportunities. No precision, position-error or identity claim.
