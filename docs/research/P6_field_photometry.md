# D-437 · Is the optical source population large enough?

Follow the [catalogue plan](P6_D437_plan.md) and keep the same
[areas](../generated/P6_fields.md) and [group targets](../generated/P6_field.md).
Approval covers public catalogue tables only. No images or fits.

## Release check before counting

The [Skelton et al. paper](https://arxiv.org/abs/1403.3689)
gives field row totals. The [3D-HST manual](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf)
gives column definitions. The GOODS-N table in this release
lacks F814W. Its exclusion applies only to this catalogue.
The [release archive](https://archive.stsci.edu/hlsp/3dhst)
and the UDS erratum specify the corrected v4.2 table for UDS
within the v4.1 photometric release. Corrected the preliminary
configuration before counting. Use AEGIS v4.1 and UDS v4.2 only.
Never substitute a neighboring filter, alternate release or
combined master table. See the [input specification](../../configs/p6_s3_field_photometry_v1.yaml).

Each row must have a unique positive ID within its own field.
Coordinates must be valid. The median position distance is a
sanity check for a wrong field. In the cap, require use_phot,
a galaxy classification and no near-star flag. Require positive
finite F814W total flux, error and weight. The published AB
conversion is m = ZP − 2.5 log10(flux). The minimum flux is
10 raised to 0.4 times the difference between the documented
zero point and the existing magnitude ceiling. Keep equality.
Star, missing measurement, weight and quality exclusions apply
only to this defined population.

A bright row is a possible source. It can still be a duplicate,
a blend, too small, outside the usable stamp region or a poor
twin fit. This is a ceiling for the fixed catalogue selection.
It cannot establish independent membership or support a claim
about the number of galaxies in the sky. No detector scores
or images enter this decision.

## Result

The [screen](../generated/P6_field_photometry.md) leaves more
rows than the design requires. This removes an immediate reason
to reject the survey. It does not clear the independence gate.
The next [ambiguity review](P6_D438_plan.md) must include faint
neighbors and objects outside the cap when checking each candidate.

## Reproduce

Use the [input manifest](../../data/manifests/3dhst_v4_1_photometry.json)
to verify the original tables under data/raw/3dhst_v4_1.
Raw tables stay local. The AEGIS table transferred in one complete
response. The UDS transfer resumed using a byte range with matching
ETag. The complete sizes agree with the original Content-Length
headers. SHA-256 values pin the received bytes locally. The archive
did not supply an independently verified cryptographic checksum.
The release identifiers, headers, counts and classification domains
provide further checks. No datasets were uploaded.

Use the clean producer checkout df930a0, the original tables and
`.venv/bin/python scripts/s3_field_photometry.py` to replay.
Existing results are never replaced. The report uses committed
history without the raw tables.

```sh
.venv/bin/python scripts/s3_field_photometry_report.py | diff -u docs/generated/P6_field_photometry.md -
.venv/bin/python -m pytest -q tests/test_s3_field_photometry.py
```
