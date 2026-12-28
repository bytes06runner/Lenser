# D-464 · Closed observing frame

Public observation metadata only, from [D-463](P6_D463.md#single-alternative-for-approval).
Before the census, lock the [date, archive predicates, radii and tolerances](../../configs/p6_s3_frame_v1.yaml)
and [selection](../../scripts/s3_frame.py). Schema checks and individual
format probes precede this lock. Do not inspect any population counts
before the lock. This is a feasibility screen. No model results.

- Take a single release-date cut at the start of the current UTC day.
  Retain the first complete query payload from each table, cross-check
  the row count, reject conflicting IDs or truncation and record digests.
  Retry only transport or format failures for the same selection. Do
  not change the filters, backfill or add surveys. This is a snapshot
  of returned public products with a release cutoff, not a historical
  recreation of archive holdings.
- Use CADC calibrated single-exposure ACS/WFC F814W metadata. Use ESO
  public reduced MUSE cubes with [wide-field-compatible sampling](https://www.eso.org/sci/facilities/paranal/instruments/muse/overview.html).
  [Raw MUSE records](https://archive.eso.org/tap_obs/tables) have only
  pointing positions. Do not invent squares. Pixel scale alone cannot
  establish observing mode. Retain reasons for exclusions. The frame
  covers simple polygons with positive exposure. Quarantine bad flags,
  missing or ambiguous footprints and numerically unresolved contacts.
- Rotate ESO J2000 polygons to ICRS. Use enclosing spherical caps for
  rejection only. Apply the earlier vetoes with a guard around the
  whole product, including SLACS, Euclid, COSMOS, past field centres,
  MACS1206, the earlier Frontier directions and every D-463 field.
  Exclude previously returned D-463 Hubble roots even if positions move.
  Require mutual positive area of the nominal polygons in a common
  gnomonic projection. No claim of full usable stamp coverage.
- Produce a graph of intersecting observation IDs. One exclusive Hubble
  exposure and one exclusive MUSE cube are necessary per independent
  representative in this design. Maximum bipartite matching bounds
  the number of such pairs under idealized separate histories. Report
  the connected components of the whole observation graph separately,
  retaining bridges. This is conditional on keeping all intersecting
  products together. Neither calculation establishes independent hosts.
- Independently check whether these metadata supply the licensed
  component reference, attempted denominator and validation blocks
  required by [D-459](P6_D459_director.md#5-what-could-qualify-new-galaxies).
  Without them stop after this observation inventory. No population
  screen, galaxy assignments, additional searches, ingest, training,
  detector trials or holdout access. Only a separately cleared cohort
  can count towards the [fixed minima](../generated/P6_field.md#fixed-planning-targets).
