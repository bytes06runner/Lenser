# D-449 · Independent checks

[Method](../research/P6_field_passbands.md) · [Line centres](../generated/P6_field_passbands.md)
· [Band intersections](../generated/P6_field_overlap.md)

The literature reviewer checked the STScI band edges, SDSS vacuum
wavelengths, SVO central wavelengths and FWHM values against the
published tables. They verified the filter sets for SPAM and the
public MINERVA UDS-2 listing. The [broader MINERVA survey](https://arxiv.org/html/2507.19706)
includes F162M. Its absence from the reviewed listing says nothing
about other pointings, future releases or the existence of exposures.

The arithmetic reviewer independently reproduced the redshift endpoints
and intersected the Hubble ranges with the complement of each Webb
filter union. An interval inside multiple Hubble bands contributes once
to distinct wavelength coverage. Tied blue edges do not change the
union. The follow-up report verifies both input configurations.

For the [conditional checker](../../src/lenser/spectral_transfer.py)
the reviewer tested mixed signs, uncertain response coefficients,
positive total light and failure of overly tight coordinate limits.
The [regressions](../../tests/test_s3_field_passbands.py) include
a nonzero mixed-sign coordinate example and a comparison with exact
gain extrema. Feasibility must be checked independently. An inconsistent
scene can satisfy all conditional inequalities vacuously.

Both reviewers supported retaining the stop. No real response matrix,
joint noise region, per-source coverage or cross-instrument position
prediction was tested. Numerical reproducibility of these published
specification checks gives no guarantee for individual neighbours.
