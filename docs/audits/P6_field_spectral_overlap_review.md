# D-455 · Independent review of the spectral overlap test

**Decision · Accept the conditional calculation. Keep intake closed.**
Parent `7492162`. See the [evidence review](../research/P6_field_spectral_overlap.md),
[implementation](../../src/lenser/spectral_overlap.py) and
[algebraic tests](../../tests/test_s3_field_spectral_overlap.py).

## Checks and corrections

- The AEGIS reviewer checked DEEP2 redshift attribution, the MOSDEF
  rejected knot and the Hubble peak search. A secure redshift for an
  aperture leaves open which optical patch emitted the line.
- The UDS reviewer checked the VANDELS secondary objects, the CO example
  and the pair compilation. The field reviewers both flagged the scope
  of the Shah examples. The revised table separates the EGS and UDS
  compilation from the combined UDS and COSMOS slit observations.
  No example or rate is transferred to an unverified field.
- The mathematics reviewer checked the inverse interval, common-scale
  cancellation, intersection, minimum over joint alternatives and
  treatment of missing information. A conservative outer box can admit
  extra shared solutions. Any exclusion depends on externally justified
  simultaneous coverage and complete assignments.

The tests compare the endpoint formula with direct enumeration, then
check the predicted wavelengths against observed intervals on a lattice.
They exercise ambiguous lines, swapped components, changing motion
bounds, scale changes, inconsistent lines and absent counterparts.
These fixtures cannot measure extraction completeness or recovery on sky.

## Remaining gap

No reviewed source establishes independently validated trace ownership
for the required catalogue components outside the strict repeat mask.
The [capacity bounds](../generated/P6_field_capacity.md) remain conditional.
No catalogue matching, source assignment, detector trial or holdout
access was part of this review.
