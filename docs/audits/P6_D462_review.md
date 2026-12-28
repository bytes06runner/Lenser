# D-462 · Independent review and corrections

**BLOCKED.** This is an audit of documentary evidence and the [calculation](../generated/P6_public_sample.md).
No galaxy was admitted. No new performance data exist.

## What the reviewer checked

- Recomputed the [geometry minimum and decision](../generated/P6_D459_geometry.md)
  from the archived design. The lower confidence bound must exceed a
  majority. The exact alternative remains illustrative. The later
  [paired comparison](../research/P6_D453_comparison.md#contract-for-a-future-registered-test)
  has separate calibration, uncertainty and multiplicity requirements.
- Checked published counts from Dutta et al. against the [manifest](../../data/manifests/d462_literature_v1.yaml),
  recomputed the great-circle separation, checked the STScI program
  digest and reviewed the initial code, tests, producer and archive.
  The counts by survey agree with the number of pairs less the extra
  sightlines. No completeness assumption about the listed pointings
  or the wider parent survey is justified.
- Confirmed that the optical segmentation dependencies and artificial
  completeness tests in the [parallel-field evidence](../research/P6_D462.md)
  cannot identify real missed companions. Recovery of inserted light
  away from known objects does not measure false splitting within them.
- Checked the distinction between archive access and item-level reuse.
  Collection DOI metadata do not grant rights over all downstream
  measurements. The review covers published documents only.

## Corrections after review

The [initial archive](../../results/p6/s3_public_sample_v1.json) tagged
the input numbers as FK5 in code. The [official program](https://www.stsci.edu/hst/phase2-public/14269.pro)
lists J2000 with reference frame ICRS. The [corrected producer](../../scripts/s3_public_sample.py)
uses ICRS, logs Astropy and preserves the initial result. Neither
calculation precesses the coordinates or transforms them between
frames. The archive centre is a numerical exclusion centre. The
[replay](../../scripts/s3_public_sample_report.py) checks the two
pinned results and permits roundoff in angular separation only.
The ceiling, separation and decision agree. The survey overlap
description now separates the COS-Halos contribution. The follow-up
edits were checked locally. This is a transcription check, without
on-demand remote authentication of the documents.

Before a future geometry run, extend the [old coverage check](../../scripts/s3_arc_detail_report.py)
to include both mappings on **the same draws**. Individually acceptable
fractions can fail on intersection. Require an adversarial fixture
with disjoint missing draws. Keep both directions and both scenes
in coverage, count failed groups as losses and score only fixed smooth
pixels. This is a precondition for future work. The geometry runner
was never invoked here.

## Replay without new data

```sh
.venv/bin/python scripts/s3_public_sample_report.py | diff -u docs/generated/P6_public_sample.md -
.venv/bin/python scripts/s3_geometry_power.py | diff -u docs/generated/P6_D459_geometry.md -
.venv/bin/python -m pytest -q tests/test_s3_public_sample.py tests/test_s3_geometry_power.py tests/test_s3_field.py
```

The [results](../../results/p6/s3_public_sample_v2.json) contain the exact
producer commit, dependencies and parent digests. To regenerate the
corrected calculation in a fresh checkout of `3cfe548` with full
history and the project environment, run
`.venv/bin/python scripts/s3_public_sample.py`. Existing outputs are refused.
