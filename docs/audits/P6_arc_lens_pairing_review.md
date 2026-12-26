# D-423 · Independent checks

An independent calculation from the D-420 exposure records and
the inherited development geometry reproduced the primary response
and weight contributions, individual nearby changes, fixed and
moving rival comparisons, unchanged nearby decline counts and lack
of new nearest wins. It used no project imports or new report.

The static review confirmed normalization, switch ownership,
per-exposure pairing and aggregation. The [report](../generated/P6_arc_lens_pairing.md)
now also checks the no-halo reference directly against the raw
control projection and includes galaxy omissions in the equal-weight
counts. The displayed clearance rule uses the full map.

Unit tests address positive rescaling, unequal and equal exposure
energies, and invalid inputs. Exchanging exposure order preserves
the result. Exposure-specific scaling can change relative weights
even when each exposure response is unchanged. This analysis reuses
examined scenes and does not validate physical lens recovery.
