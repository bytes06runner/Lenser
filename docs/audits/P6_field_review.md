# D-435 · Independent verification

An independent reviewer used Astropy sky coordinates to recompute
the minimum separations from the checksummed local U11 Euclid
catalogue, the HST fetch targets and the published COSMOS centre.
The [archived margins](../generated/P6_field.md) agree. The Euclid
conflict persists even with a grade-A restriction. No change was
made to the all-entry rule. This establishes a field-level veto.
The actual cutouts need not contain the same galaxy.

A separate set comparison using the packed train and validation
records confirmed complete prior inclusion in the union of the K1
training manifests. The field rule excludes the full survey before
ID matching. This avoids evaluating any reserved source or relying
on the availability of source IDs in every earlier simulation.

The conservative per-contrast precision arithmetic was independently
recomputed. It assumes independent physical groups. Overlapping
stamps, repeat exposures or shared calibration errors can invalidate
that assumption. Field-specific estimates and sensitivity to common
systematics remain necessary. No data rights or individual identities
were cleared. No holdout access, detector tuning or image reads.
