# D-441 · Independent exposure opportunities

[Method](../research/P6_field_exposures.md) · [Independent check](../audits/P6_field_exposures_review.md) · [Exposure IDs](../../results/p6/s3_field_exposures_v1.json) · [Visit windows](../../results/p6/s3_field_visit_check_v1.json)

89 candidate centres fall in separate archived visits through the same filter. Even one usable group per such centre would leave 834 short of 923. No galaxy has been qualified. These are footprint checks only.

## Screen from January 2015 onward

Field | Bright rows | Exposures | Observation sets | Covered | Multiple sets | Same band | Visit confirmed
---|---:|---:|---:|---:|---:|---:|---:
AEGIS | 836 | 138 | 27 | 117 | 69 | 67 | 67
UDS | 640 | 119 | 24 | 82 | 22 | 22 | 22
Total | 1476 | 257 | 51 | 199 | 91 | 89 | 89

Exposure counts include off-roster pointings in the search cones. Coverage counts distinct catalogue centres within each field. All selected exposures have paired raw and calibrated records.

## Archived same-band visit pairs

Field | Filter | Programme / visit | Programme / visit | Centres
---|---|---|---|---:
AEGIS | F125W | 15103 / 01 | 15103 / 02 | 30
AEGIS | F125W | 15103 / 04 | 15103 / 05 | 19
AEGIS | F125W | 15103 / 07 | 15103 / 08 | 18
AEGIS | F160W | 15103 / 02 | 15103 / 03 | 28
AEGIS | F160W | 15103 / 05 | 15103 / 06 | 19
AEGIS | F160W | 15103 / 08 | 15103 / 09 | 18
UDS | F140W | 15363 / 10 | 15363 / 45 | 22

Centres can recur across bands and pairs. Do not add those rows.

- AEGIS without GO-15103 leaves 0 verified same-band repeats.
- AEGIS has 28 centre-covering exposures outside verified windows or outside the programmes checked. These contribute no verified pairs.
- UDS without GO-15363 leaves 0 verified same-band repeats.
- UDS has 25 centre-covering exposures outside verified windows or outside the programmes checked. These contribute no verified pairs.

## Input accounting and sensitivity

- AEGIS · 2230 archive records, 1089 distinct exposure roots across all bands, 482 vetoed in the detection bands. Exposure counts by screened programme GO-13792 (4), GO-13868 (36), GO-15077 (6), GO-15103 (36), GO-15849 (40), GO-15862 (8), GO-17708 (8).
- UDS · 2560 archive records, 1270 distinct exposure roots across all bands, 540 vetoed in the detection bands. Exposure counts by screened programme GO-14719 (20), GO-14721 (4), GO-15115 (6), GO-15363 (32), GO-15862 (24), GO-16641 (16), GO-16879 (8), GO-17226 (8), GO-18396 (1).

Only the date condition is removed in this supplementary check. The following are possible overlaps, without visit verification.

Field | Exposures | Sets | Covered | Multiple sets | Same band
---|---:|---:|---:|---:|---:
AEGIS | 202 | 43 | 210 | 104 | 92
UDS | 358 | 51 | 104 | 52 | 52

Metadata response bodies including schema, sample and counts · 2,060,408 bytes (0.002060408 GB).

## Exposure ledger by visit with same-band repeats

Only individual roots with a candidate centre in the indicated visit and filter are listed. Individual roots need not cover every centre in the pair. See the full exposure record for all screened roots.

- AEGIS GO-15103 / 01 F125W · idhr01ueq, idhr01upq, idhr01utq, idhr01v5q
- AEGIS GO-15103 / 02 F125W · idhr02igq, idhr02irq
- AEGIS GO-15103 / 02 F160W · idhr02ivq, idhr02j7q
- AEGIS GO-15103 / 03 F160W · idhr03jcq, idhr03jnq, idhr03jrq, idhr03k3q
- AEGIS GO-15103 / 04 F125W · idhr04cvq, idhr04d6q, idhr04daq, idhr04dmq
- AEGIS GO-15103 / 05 F125W · idhr05jlq, idhr05jwq
- AEGIS GO-15103 / 05 F160W · idhr05k0q, idhr05kcq
- AEGIS GO-15103 / 06 F160W · idhr06npq, idhr06o0q, idhr06o4q, idhr06ogq
- AEGIS GO-15103 / 07 F125W · idhr07dnq, idhr07dyq, idhr07e2q, idhr07eeq
- AEGIS GO-15103 / 08 F125W · idhr08piq, idhr08ptq
- AEGIS GO-15103 / 08 F160W · idhr08pxq, idhr08q9q
- AEGIS GO-15103 / 09 F160W · idhr09tvq, idhr09u6q, idhr09uaq, idhr09umq
- UDS GO-15363 / 10 F140W · idpq10fdq, idpq10feq, idpq10fgq, idpq10fiq
- UDS GO-15363 / 45 F140W · idpq45wyq, idpq45wzq, idpq45x9q, idpq45xbq
