# D-440 · Can we verify separate Hubble observations?

**Documentation review complete. The exposure check remains blocked.**
The [plan](P6_D440_plan.md) asks whether different measurements could
calibrate position errors for the same extended galaxies. Public
documentation identifies a possible route. It does not establish a
repeat sample in either field. No catalogue query, file transfer,
membership decision or model evaluation took place.

## Which measurements count?

- The [Hubble Source Catalog FAQ](https://outerspace.stsci.edu/spaces/HSC/pages/421462898/HSCv4%2BFAQ%2BHubble%2BSource%2BCatalog)
  describes positions from a detection image combined across filters
  for a detector in a visit. A summary position aggregates observations.
  The detailed table can have multiple filter rows for one detection.
  MatchID is a lookup key. Neither separate rows nor a catalogue
  association certify independent observations or physical identity.
- [DrizzlePac catalogue generation](https://drizzlepac.readthedocs.io/en/latest/mast_data_products/catalog_generation.html)
  and the [WFC3 handbook](https://hst-docs.stsci.edu/wfc3dhb/chapter-2-wfc3-data-structure/2-1-types-of-wfc3-files)
  distinguish the combined detection product, individual filters
  and exposure identifiers. Recover the full parent set of each
  detection image, including filters other than the one being read.
  An ordinary exposure association need not describe the entire
  detection stack. Reject a parent list of unknown completeness.
- [Skelton et al.](https://arxiv.org/abs/1403.3689) describe the input
  observations for [3D-HST](https://archive.stsci.edu/hlsp/3dhst).
  We could not verify an exhaustive exposure-ID crosswalk from the
  original AEGIS and UDS detection stacks to the survey inputs from
  these references. This is a limit on available evidence. Coverage
  by independent later visits is unknown.

## Decision rule for the next check

Let O denote the union of exposure IDs feeding the original detection
bands in a field. For each repeat visit let V denote the union feeding
its detector-level detection image. Use nonempty, complete sets. Each
V must be disjoint from O and from every other retained V. A verified
superset of inputs can conservatively rule out overlap if disjoint.
An intersection of supersets alone cannot prove shared pixels.
Require actual coverage at the target. Collapse duplicate filter rows
before calculating any scatter. Keep distinct visits. Test registration
on separate controls and model common frame errors as in the
[plan](P6_D440_plan.md). Differences in filter mix can move the apparent
centres of extended galaxies even with disjoint exposures.

## Smallest useful follow-up

Before downloading any more rows, locate an official input ledger
or a metadata-only source for the original band's parent identifiers
for each mosaic. The [STScI processing FAQ](https://www.stsci.edu/scientific-community/software/drizzlepac/frequently-asked-questions)
describes input header tables in some products. We have no evidence
yet that these particular releases retain them. Check for preserved
provenance through intermediate coadds. If available, specify the
exact manifest or header endpoints, caps and checksums or release
identifiers for separate approval. Exclude image pixels and stop if
the server cannot return metadata alone. Do not download a full survey
to test this assumption.

Only after verifying the original inventory, scope a visit-level
footprint query with instrument, detector, programme, visit,
product, parent identifiers, exposure times, filter mix, sky coverage,
astrometric reference and quality metadata. Check for possible
overlap with the frozen caps before requesting individual positions.
If lineage cannot be established, preserve the stop and report
what is missing. Do not relax the [identity rules](P6_D437_plan.md)
or return to the retired development sample.
