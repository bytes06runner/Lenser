# D-436 · Where can we look for independent sources?

The [fixed plan](P6_D436_plan.md) covers AEGIS, GOODS-N and UDS.
The [centres](../../configs/p6_s3_fields_v1.yaml) use EGS, GOODS-N
Deep and UDS in the [CANDELS survey table](https://doi.org/10.1088/0004-6256/148/1/13).
These circular areas restrict future selection even where survey
coverage extends beyond them. Only sources with complete stamps
inside the cleared region can be considered. The full D-435 vetoes,
coordinate checks, inventory and group targets remain in force.

## Finding

[All proposed areas clear](../generated/P6_fields.md) the prior
list and one another. Retain them all. This establishes spatial
separation under the documented bounds. It cannot establish
the number of suitable galaxies, or certify that every prior
source has traceable provenance. No information was taken from
the science images. The existing detector and sample rules stay fixed.

## Why a catalogue count is the next useful check

The [3D-HST catalogues](https://arxiv.org/abs/1403.3689) give
positions and photometry across these fields. The near-infrared
detection selection differs from COSMOS and can change the kinds
of galaxies included. F814W total flux can screen for brightness.
The catalogue detection radius cannot replace a fitted F814W
half-light radius or Sérsic index. Magnitude, radius and index
cuts must still be verified at the same wavelength and with
comparable definitions. Matched photometry does not mean matched
morphology. Do not treat a mosaic already blurred to infrared
resolution as a clean optical source.

[Next](P6_D437_plan.md), estimate a necessary upper bound before
any costly image work. If too few objects survive photometry,
there is no reason to spend compute fitting or rendering them.

## Reproduce

With complete Git history, the committed report is sufficient
to check every margin. The producer at aeb4bf4 requires the
local checksummed U11 CSV and the original clean checkout before
the new result exists. Run it with `.venv/bin/python scripts/s3_fields.py`.

```sh
.venv/bin/python scripts/s3_fields_report.py | diff -u docs/generated/P6_fields.md -
.venv/bin/python -m pytest -q tests/test_s3_field.py tests/test_s3_fields.py
```
