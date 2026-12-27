# D-438 · How much ambiguity remains after the optical screen?

Exploratory analysis of the [D-437 cohort](../generated/P6_field_photometry.md).
The prior review saw preliminary flag totals. The [analysis plan](P6_D438_plan.md)
and code were committed before the full distance calculation. No
new inputs, coordinates from reserved data or detector predictions.

## Checks

Replay the same field cuts with direct logarithmic magnitudes.
Namespace IDs by release, field and file version. The report hashes
each field's sorted list of release, field, table stem and numeric
ID using compact JSON arrays encoded as UTF-8. Numeric IDs alone
are unsafe across fields. Within each field use a spherical nearest
neighbor search over the entire original table, including rows
that failed the optical screen. Convert unit-vector chord length
to separation using twice the arcsine of the half chord. The
distance to the circular cap edge constrains any future crop.
It cannot establish actual coverage within an irregular mosaic.

The [extraction flag definitions](https://sextractor.readthedocs.io/en/latest/Flagging.html)
distinguish a warning about neighboring light or bad pixels from
the software's decision to separate peaks. Values can contain
multiple warnings. Count each value and each bit. Preserve the
entire candidate list. No object has been matched or deleted.

## Decision

The [zero-warning scenario](../generated/P6_field_ambiguity.md)
falls short before morphology and duplicate checks. Many rows
carry only the deblending bit. Neither accepting them all nor
discarding them all resolves the identity question. Even a clean
flag does not certify independence. No exact repeated position
appears among candidate rows against the full fields. Close or
offset aliases remain possible.

The [field schemas](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf)
provide object shapes and flux errors. Those fields cannot stand
in for [centroid errors](https://sextractor.readthedocs.io/en/latest/Position.html).
[Skelton et al.](https://arxiv.org/abs/1403.3689) describe astrometry
for registration objects. A common shift cancels in a within-frame
difference, while local errors and morphology-dependent offsets
can remain. Alignment scatter alone does not validate an individual
matching radius. The tables lack usable segmentation and stamp
footprints. Stop before identity grouping, assignment or fitting.
[Next evidence needed](P6_D439_plan.md).

## Reproduce

Use the approved [files](../../data/manifests/3dhst_v4_1_photometry.json)
and clean checkout 3fe80fd for a replay with
`.venv/bin/python scripts/s3_field_ambiguity.py`. Existing results
are preserved. The report requires complete history only.

```sh
.venv/bin/python scripts/s3_field_ambiguity_report.py | diff -u docs/generated/P6_field_ambiguity.md -
.venv/bin/python -m pytest -q tests/test_s3_field_ambiguity.py
```
