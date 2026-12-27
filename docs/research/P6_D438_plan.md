# D-438 · Assess ambiguity without selecting a convenient cutoff

Use only the [approved tables](P6_field_photometry.md) and reproduce
the D-437 ceiling exactly. The earlier reviewer has already inspected
preliminary flag totals. This is an exploratory feasibility review.
Do not choose a flag threshold or search radius to meet the target.

Read the [extraction flags](https://sextractor.readthedocs.io/en/latest/Flagging.html)
and [3D-HST documentation](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf).
Report each observed flag value and bitwise warnings separately.
Distinguish neighbors or bad pixels, deblending and more severe
warnings. Count zero-flag rows as a conservative scenario only.
Audit reused integer IDs between fields and duplicate positions.
Namespace every row by release, field and ID. Keep these identifiers
local. Give a reproducible digest of each list.

For each bright candidate measure distance to the nearest distinct
catalogue row, including faint, excluded and out-of-cap objects.
Also measure cap-edge clearance. Report distributions, with no
pass radius. Nearest neighbors can be different galaxies.
Before assigning identities require validated astrometric and
registration errors plus object and stamp footprints. If these
are unavailable, stop at a metadata feasibility report and specify
the minimum missing evidence. No new observations, image reads,
labels, training or holdout access. No further tuning on earlier
development sources.
