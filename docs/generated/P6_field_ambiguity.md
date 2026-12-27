# D-438 · Catalogue ambiguity and crowding

[Method](../research/P6_field_ambiguity.md) · [Independent review](../audits/P6_field_ambiguity_review.md)

1476 possible sources. Restricting to zero flags would leave 851, 72 below the required 923 even before shape checks. This is an illustrative restriction only. No identities assigned.

## Extraction diagnostics

Value | AEGIS | UDS | Total
--- | ---: | ---: | ---:
0 | 498 | 353 | 851
1 | 4 | 0 | 4
2 | 168 | 150 | 318
3 | 165 | 136 | 301
19 | 1 | 1 | 2

Bit | AEGIS | UDS | Total
--- | ---: | ---: | ---:
1 | 170 | 137 | 307
2 | 334 | 287 | 621
4 | 0 | 0 | 0
8 | 0 | 0 | 0
16 | 1 | 1 | 2
32 | 0 | 0 | 0
64 | 0 | 0 | 0
128 | 0 | 0 | 0

Values are disjoint. Bits overlap. Bit 1 warns about affected apertures, bit 2 marks deblending and bit 16 signals incomplete or corrupted aperture data. A deblended entry is not necessarily a duplicate.

## Distances in arcseconds

Field | Distance | 0% | 10% | 50% | 90% | 100%
--- | --- | ---: | ---: | ---: | ---: | ---:
AEGIS | nearest | 0.563779 | 1.640576 | 2.700635 | 4.053812 | 7.528012
AEGIS | edge | 2.830088 | 156.678585 | 624.016886 | 968.647237 | 1103.335453
UDS | nearest | 0.647420 | 1.477956 | 2.484498 | 3.871179 | 5.760698
UDS | edge | 413.717308 | 543.015798 | 845.464551 | 1016.151128 | 1113.342227

Nearest uses all rows, including faint neighbors. Edge is the cap boundary, not an image mask. No radius has been chosen.

19 repeated numeric IDs across fields. Catalogue names and field names are required. The following hashes pin the ordered candidate lists before physical identity checks.

Field | Exact position repeats among candidate rows | SHA-256
--- | ---: | ---
AEGIS | 0 | a8e5a8629b23aa2645f5450e513cfdb424244d553b77a7064172ec1d22e898a6
UDS | 0 | 9711886ccdb6989659031d7693eeb0e2b8a6a07eb70a7620ecb57994d1e92139
