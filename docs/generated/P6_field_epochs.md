# D-442 · Paired internal observations

[Method](../research/P6_field_epochs.md) · [Review](../audits/P6_field_epochs_review.md) · [Complete visit losses and exposure roots](../../results/p6/s3_field_epochs_v1.json)

On the same 1,476 bright rows, 1,406 centres have internal same-filter overlap. D-441 found 89 external repeat opportunities. The designs overlap and cannot be added. The group requirement remains 923. No identities assigned.

Field | Margin (arcsec) | F125W | F160W | Either | Both in one block | Max lost | Worst visit(s)
---|---:|---:|---:|---:|---:|---:|---
AEGIS | 0 | 746 | 768 | 771 | 743 | 32 | F5, FN
AEGIS | 1 | 735 | 757 | 761 | 731 | 32 | F5, FN
AEGIS | 3 | 693 | 711 | 720 | 684 | 31 | F5, FN
UDS | 0 | 635 | 635 | 635 | 635 | 46 | 2K
UDS | 1 | 630 | 631 | 631 | 630 | 47 | 2K
UDS | 3 | 573 | 576 | 580 | 569 | 43 | 0R, 2K

Loss counts previously covered centres after one visit is removed, using either band.

- 0 arcsec · 1,406 either, 1,378 both.
- 1 arcsec · 1,392 either, 1,361 both.
- 3 arcsec · 1,300 either, 1,253 both.

## Within-block coverage

Block | Margin (arcsec) | Filter | Early | Late | Shared
---|---:|---|---:|---:|---:
EGS-A | 0 | F125W | 510 | 501 | 458
EGS-A | 0 | F160W | 507 | 527 | 480
EGS-B | 0 | F125W | 327 | 335 | 294
EGS-B | 0 | F160W | 328 | 335 | 293
EGS-A | 1 | F125W | 504 | 495 | 451
EGS-A | 1 | F160W | 502 | 520 | 472
EGS-B | 1 | F125W | 320 | 327 | 286
EGS-B | 1 | F160W | 320 | 326 | 287
EGS-A | 3 | F125W | 477 | 471 | 422
EGS-A | 3 | F160W | 475 | 496 | 440
EGS-B | 3 | F125W | 301 | 307 | 271
EGS-B | 3 | F160W | 300 | 305 | 271
UDS | 0 | F125W | 637 | 638 | 635
UDS | 0 | F160W | 637 | 638 | 635
UDS | 1 | F125W | 634 | 634 | 630
UDS | 1 | F160W | 634 | 635 | 631
UDS | 3 | F125W | 598 | 602 | 573
UDS | 3 | F160W | 596 | 605 | 576

## Visit accounting

- AEGIS · 341 retained exposures from 86 visits. Excluded 0 failed exposures. Archived visits absent in the cone extract · EP, EQ, FA, FB.
  - 84 visit(s) with F125W / F160W counts of 2 / 2.
  - 1 visit(s) with F125W / F160W counts of 0 / 2.
  - 1 visit(s) with F125W / F160W counts of 2 / 1.
- UDS · 352 retained exposures from 88 visits. Excluded 4 failed exposures. Archived visits absent in the cone extract · none.
  - 88 visit(s) with F125W / F160W counts of 2 / 2.

Absence in the extract does not imply failure. Overlap only tests position on the sky.
