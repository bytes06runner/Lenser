# D-444 · External checks of internal positions

## Design

The [fixed plan](P6_D444_plan.md) compares sky footprints only.
Rebuild the D-443 strict mask from the original local inputs.
For every previously supported centre, intersect with individual
later D-441 exposures in the same filter. Reapply the edge cut to
every frame. Check programme and exposure disjointness. Require
agreement with the original ledgers, including aggregate coverage
before intersection. Never use positions from a differently coloured
image to fill missing support.

A later single requires one matching frame. A backup requires
multiple such frames in the same observation set. A verified
pair requires overlap in both archived visits of a D-441 pair,
using only roots accepted in the visit check. The latter tests
different observing times. Backup need not involve separate visits.
Count centres once across bands. Removing a programme measures
loss of single-frame coverage. This is a sensitivity check only.

## Finding

The [comparison](../generated/P6_field_transfer.md) shows a
specific obstacle in UDS. Its externally repeated centres have
F140W observations. The internal design uses F125W and F160W.
Source structure can vary with wavelength, so those measurements
are not interchangeable. Compatible later UDS frames come from a
single programme. They do not supply a confirmed repeat pair.
AEGIS has external pairs, also concentrated in a single programme.
Neither field establishes accuracy for the full population.

Stop the claim of comparable external repeats. The
[next question](P6_D445_plan.md) concerns mathematical limits
before requesting any further data. No transfer of errors across
fields, new data, detector change, or identity assignment.

## Reproduction

With D-441 local metadata and photometry, in a separate clean
checkout at `240e243` before the result exists, run
`.venv/bin/python scripts/s3_field_transfer.py`.
At the current revision compare the tracked report with
`.venv/bin/python scripts/s3_field_transfer_report.py | diff -u docs/generated/P6_field_transfer.md -`.
