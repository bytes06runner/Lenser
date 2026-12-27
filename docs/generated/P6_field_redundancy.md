# D-443 · Does overlap survive a missing frame?

[Method](../research/P6_field_redundancy.md) · [Review](../audits/P6_field_redundancy_review.md) · [Archive](../../results/p6/s3_field_redundancy_v1.json)

Backup requires at least two distinct frames in each period in the same band. Strict requires both filters with backups in one visit per period, in the same block. The margin is inward from each frame edge.

Field | Margin (arcsec) | D-442 either | F125W backup | F160W backup | Either | Both | Strict
---|---:|---:|---:|---:|---:|---:|---:
AEGIS | 0 | 771 | 743 | 744 | 769 | 718 | 718
AEGIS | 1 | 761 | 729 | 730 | 755 | 704 | 704
AEGIS | 3 | 720 | 682 | 682 | 707 | 657 | 657
UDS | 0 | 635 | 632 | 631 | 632 | 631 | 631
UDS | 1 | 631 | 628 | 628 | 629 | 627 | 616
UDS | 3 | 580 | 566 | 566 | 570 | 562 | 562

- 0 arcsec · 1,401 either, 1,349 both, 1,349 strict.
- 1 arcsec · 1,384 either, 1,331 both, 1,320 strict.
- 3 arcsec · 1,277 either, 1,219 both, 1,219 strict.

The study needs 923 eligible groups. Counts here describe geometric opportunities only. No identities qualified.

## Exposure balance on joint support before the strict visit check

Shorter / longer period exposure time. Each filter gives minimum, median and maximum. An object can appear in overlapping blocks. Do not sum counts across blocks.

Block | Margin (arcsec) | Centres | F125W | F160W
---|---:|---:|---|---
EGS-A | 0 | 430 | 0.444812 / 1.000000 / 1.000000 | 0.440332 / 1.000000 / 1.000000
EGS-B | 0 | 290 | 0.436290 / 0.947699 / 1.000000 | 0.472315 / 0.903101 / 1.000000
EGS-A | 1 | 420 | 0.444812 / 1.000000 / 1.000000 | 0.440332 / 1.000000 / 1.000000
EGS-B | 1 | 284 | 0.500000 / 0.947699 / 1.000000 | 0.500000 / 0.907752 / 1.000000
EGS-A | 3 | 394 | 0.444812 / 1.000000 / 1.000000 | 0.440332 / 1.000000 / 1.000000
EGS-B | 3 | 263 | 0.500000 / 0.947699 / 1.000000 | 0.500000 / 0.926247 / 1.000000
UDS | 0 | 631 | 0.498954 / 0.998954 / 1.000000 | 0.444854 / 0.940797 / 1.000000
UDS | 1 | 627 | 0.656143 / 0.998954 / 1.000000 | 0.687383 / 0.940797 / 1.000000
UDS | 3 | 562 | 0.997908 / 0.998954 / 1.000000 | 0.888151 / 0.941383 / 1.000000
