# D-424 · Independent checks

The implementation review covered the [replay](../../scripts/s3_arc_lens_norm.py),
the covariance indexing, pooled and within-exposure contributions,
both replacement orders, and hierarchy. The report now distinguishes
tied contributions from an absent decline and checks the D-423
response and weight identities at every trial. Exact cosine rivals
are separate from score decisions with a tolerance.

A separate calculation using the raw D-420 and D-424 files and the
D-409 geometry used no project imports or new report. It verified
parent hashes and draw identities. It reproduced the nearby target
declines and their drivers, the direct gap changes, the preferred
neighbor on the difficult disk and the magnitude ordering under
galaxy omissions. See the [tables](../generated/P6_arc_lens_norm.md).
The all-disk set can have a different leading term at the target.

Scalar files alone cannot verify the whitening of the image arrays.
The producer checks this during replay against linear solves and
explicit normalized products. Tests cover signed cosines, invalid
powers, impossible overlaps, reversing the switch, exposure weights
and tied or zero rivals. Regenerating the report from the archive
gave identical bytes. These checks concern arithmetic on examined
simulations. They supply no independent sample of galaxies.
