# D-435 · One candidate sky field, before selection

## Eligibility protocol

The [plan](P6_D435_plan.md) requires independent physical sources.
Test only the GOODS-South Hubble Legacy Field (HLF). It offers ACS
F814W at the same nominal sampling as the current COSMOS stamps.
Use the [STScI release](https://archive.stsci.edu/prepds/hlf/)
and [Whitaker et al.](https://arxiv.org/abs/1908.05682) for the
survey definition. Pin the southern photometric catalogue v2.1
separately from southern imaging v2.0. No images, new catalogue
files, reserved IDs, model predictions or parameter selection in
this step. This is a new survey and a separate development test.

Use the [field settings](../../configs/p6_s3_field_v1.yaml) and
[script](../../scripts/s3_field.py). All coordinates are in degrees
in the equatorial J2000 frame. Restrict any subsequent sample to
the stated square's circumscribed cap with a small margin. The
cap is a search bound. Actual coverage still needs checking.
Subtract both radii from each nearest great-circle separation.
Require positive clearance everywhere. A field pass cannot admit
a single object by itself.

### Prior-use ledger

- Exclude the whole [COSMOS field](https://cosmos.astro.caltech.edu/page/astronomers)
  with a conservative circular veto around the survey centre,
  including all earlier simulations with real COSMOS sources,
  bank indices, pilots, validation, calibration, training, exams,
  archived failures and twins. Do not inspect reserved splits.
  Confirm packed train and validation identifiers against the
  union of the K1 training lists. See [previous inventory](../generated/P6_arc_source_inventory.md).
- Use every SLACS fetch target and every row of the checksummed
  Euclid catalogue. Centre vetoes exceed the half diagonals of the
  [U11 cutouts](../../configs/u11_protocol_v1.yaml), including
  off-centre controls. Repeated bands remain inside those footprints.
  These are conservative bounds on the used cutouts, not survey-wide
  image polygons. Reject unknown coordinates or changed inputs.
- Parametric sources have no celestial ID. Galaxy10 was an upstream
  comparison. The third-party Kaggle copy lacks traceable source
  provenance. Exclude weights, labels and products derived from it
  from this track. Independence can only be stated against traceable
  inputs. A project-wide guarantee remains unavailable.
- Preserve the hashes of all consumed manifests and the parent
  revision. Before accepting any new source, audit changes since
  this snapshot and resolve aliases, content hashes and field overlap.

### Population and precision

Target resolved, isolated F814W galaxies with valid photometry,
usable exposure, matching magnitude, size and Sérsic limits from
the [COSMOS selection](../../configs/p3b_cosmos_inventory_v2.yaml).
Retain both smooth and structured sources. Require a reproducible
complexity label independent of the detector before subgroup claims.
Keep angular sizes as observed. Exclude stars, masked objects,
blends, incomplete stamps, unresolved duplicates and invalid twin
fits before assignment. Log every exclusion. Require a compatible
point spread function and noise treatment before approving ingest.

Treat a physical source group as the sampling unit. Fix one clean
geometry comparison per group by averaging reciprocal strip losses
and draws within each source. A win requires the specified relative
decrease in clean exterior MSE over the fitted geometry, with both
fits valid, positive baseline loss and the existing coverage rule
satisfied. Failures count against success. Require a lower confidence
bound above a majority before prioritizing a geometry correction.
This diagnostic may use smooth simulated rays only for the reference
refit. Freeze the base fit, masks, source basis, prior and optics.

For a later single independent evaluation, compare paired nearest
location wins of a frozen image-only method and Native. Score each
galaxy once by averaging its paired differences. No automatic
promotion. Require the planned gain, a lower bound above zero and
separately locked false-alarm and signed transfer checks. Charge
method failures as misses, report failures separately and never
remove unfavorable groups after assignment.

For each primary contrast independently, plan the fixed sample using
Hoeffding's bound, n = ceil(log(2/alpha) × range² / (2 × half-width²)).
Geometry wins span one unit and paired differences span two.
This is a conservative precision target under independent group
sampling. It provides neither joint confidence nor a power guarantee.
It does not remove common-field or instrument systematics. Use an
attrition allowance before allocation only. Freeze non-overlapping
membership by deterministic seeded group ordering after eligibility.
No peeking or replacement. Stop for unresolved provenance, inadequate
independent groups or rights. See the [research on adaptive reuse](https://arxiv.org/abs/1506.02629).

## Decision and reproduction

[The field fails](../generated/P6_field.md). The Euclid veto
intersects the proposed cap. We included all catalogue entries,
even those never evaluated in U11. Thus this is a conservative
exclusion, not evidence of a shared galaxy. Do not trim the
field or substitute a different catalogue covering the same sky.
No source files were fetched or qualified. Keep the detector frozen.

Verify with full history, or replay at 044c15e in a clean separate
checkout with the checksummed local U11 catalogue already present.
The replay command is `.venv/bin/python scripts/s3_field.py`.
Do not remove existing results.

```sh
.venv/bin/python scripts/s3_field_report.py | diff -u docs/generated/P6_field.md -
.venv/bin/python -m pytest -q tests/test_s3_field.py
```
