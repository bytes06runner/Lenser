# D-448 · Independent review

[Field evidence and derivation](../research/P6_field_centroid.md) ·
[Exact arithmetic](../../src/lenser/centroid_reference.py) ·
[Regression checks](../../tests/test_s3_field_centroid.py)

**Astronomy.** The literature reviewer distinguished the CEERS reductions
and the different PRIMER alignment chains. Exposure ancestry and position
calibration must be checked per reduction. The review also located
published completeness simulations in both fields and an independent
peak-finding analysis of blended sources in the same Hubble data.
None of the reviewed work established a calibrated centre for the same
combined-image components in both fields. The revised report separates
the expected Hubble light from the noisy detection.

**Mathematics.** An independent exact-rational calculation compared
the sorted sweeps against exhaustive weight corners with signed light.
It checked interior weights, alternate supports, differential frame
errors and invalid inputs. No discrepancy was reported. The committed
tests include a case with coupled coordinates where the outer box
contains a match that no possible simultaneous centre achieves.
The report now specifies both directions of the spectral inequalities
and accounts for projection errors on both sides.

**Scope.** The risk review required common conditioning, simultaneous
bounds for whole search blocks and separate accounting for mistaken
component identity. Those conditions are in the [validation plan](../research/P6_D449_plan.md).
No measurement, response matrix or sky coverage was validated here.
The mathematical checks cannot establish correctness of supplied
pixel limits or completeness of the allowed component hypotheses.
Keep the original source identity stop.
