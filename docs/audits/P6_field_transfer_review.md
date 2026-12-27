# D-444 · Independent compatibility check

Independent reviewers for AEGIS and UDS rebuilt the earlier
rosters, strict internal masks and later verified visit pairs.
They matched every [field, band and margin](../generated/P6_field_transfer.md)
and the loss of single-frame overlap when each programme is
removed. Tests separately exclude off-band pairs, omitted
visits, cross-block pooling and support split between visits.

The reviewers traced all compatible UDS single coverage to a
single observation set. Its backup frames cannot provide a second
visit. AEGIS verified pairs all rely on the same external programme.
No extrapolation across filters, no measurement of centroid errors
and no detector inference.
