# D-444 · Can later visits check the same positions?

Use the local D-441 primary exposure ledger and the frozen
[D-443 strict support](../generated/P6_field_redundancy.md).
No new data. [STScI astrometry guidance](https://outerspace.stsci.edu/spaces/HSC/pages/421462929/HSCv4%2BAstrometry)
explains why scatter within a fitted reference system cannot
by itself validate positional accuracy.

- Reproduce the D-443 masks and D-441 confirmed repeat counts.
  Require the same centre, separate exposure roots and programme,
  and the same filter. Keep all earlier margins. Never substitute
  another infrared band for a missing one. Compare each field
  separately.
- Count strict internal centres in later individual footprints,
  those in a later observation set with backup in that filter,
  and those appearing in both members of a D-441 verified pair
  in that filter. Apply margins to each frame. A later individual
  exposure is a possible third measurement. It is not equivalent
  to a pair of independently repeated later visits.
- Report results by band and deduplicated across bands. Explain
  losses from incompatible filters. For single later coverage
  remove each contributing programme separately and report the
  remaining union. Do not infer independence of positional errors
  or spatial representativeness from exposure independence.
- Before any pixel request, assess whether both fields have
  comparable external checks. Stop on absent support and outline
  what is missing. No cross-filter extrapolation, allocation,
  masking, detector evaluation or holdout access.
