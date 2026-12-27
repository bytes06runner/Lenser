# D-437 · Count candidates before spending time on images

Only after explicit catalogue approval, retrieve the individual
public 3D-HST v4.1 photometric tables for the [passing fields](../generated/P6_fields.md).
No combined archive including excluded fields, images or model
outputs. Save provenance, version, byte counts and digests privately.
Check release schemas, expected rows, missing values and completeness
before using counts to rule out the survey. Stop on a partial download.

Use all field rows. Require unique positive IDs within each release
and field, finite in-range coordinates, the frozen cap, catalogue
use_phot, nonstellar classification, no near-star flag, positive
finite F814W total flux, uncertainty and weight. Use the documented
AB zero point and the original [COSMOS magnitude ceiling](../../configs/p3b_cosmos_inventory_v2.yaml).
Record cumulative counts and reasons per field. This is a necessary
screen for this predeclared population. It cannot certify physical
independence. If the total falls below the hard [group requirement](../generated/P6_field.md),
stop. The attrition allowance is separate from that hard minimum.

If sufficient, keep aliases within physical groups. Use catalogue
positions in a single reference frame. Before matching require
validated astrometric uncertainty per catalogue and registration
uncertainty. Use a conservative radius of five times the quadrature
sum of their positional scales, taking the larger axis for each
ellipse. Treat that factor as a screening convention. Expand for
overlapping object or stamp footprints. Quarantine ambiguous blends,
unresolved positions and missing errors. Use connected components
so transitive aliases cannot cross subsets. Check all rows for
neighbors, including fainter rejected rows. Require content hashes,
near duplicates, masks, band-specific shape fits, twins, PSF and
noise validation at separately approved ingest.

Freeze the complete ledger before any allocation. Canonicalize each
physical group by its sorted release, field and identifier tuples.
Order groups by SHA-256 of canonical JSON containing the frozen
D-435 seed and tuple list. Assign geometry groups first, evaluation
groups next, then lock the excess unused. Publish the group digests
and assignment manifest before scoring. No backfill after assignment.
No change to detector, no access to the sealed holdout.
