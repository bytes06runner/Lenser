# D-436 · Independent field review

A separate reviewer parsed the sexagesimal sky positions with
Astropy SkyCoord, then reproduced each [margin](../generated/P6_fields.md)
on the sphere against the U11 metadata and COSMOS veto. Mutual
separations also agree. The implementation uses vector products
and a separate angle parser. Tests cover wrap-around, negative
minutes, overlapping caps and a changed parent ledger.

The checks used the same cap, veto radii, complete prior target
sets, parent archive and precision design as D-435. The southern
field stays excluded. The input hashes match the prior manifest.
This checks the arithmetic of a spatial veto. Regions outside
the specified caps, traceability gaps in third-party material
and individual membership remain unresolved. Actual galaxy counts
require approved catalogue access. No sealed material was used.
