# D-409 · How far off are the missed positions?

## Before measuring distances

[D-408](P6_arc_refit_blend.md) excluded matched convex rescue at the
nearest trial. It says nothing about how far away the leading trial
lies. [Euclid sensitivity maps](https://arxiv.org/abs/2211.15679)
motivate conditioning on position. [Spatial segmentation](https://arxiv.org/abs/2009.06639)
illustrates why a spatial output can answer a different question
from a class label. Neither supplies a comparable alarm rate for this
restricted experiment. Retain the prior [D-398 rule](../generated/P6_arc_source_cubic.md)
and the original nearest criterion side by side.

Retrieve distances and the tolerance from the inherited development
roster. Check both exposure orders, nearest indices and the prior
nearby flag. Distinguish disks selected as nearby from grids having
any trial within tolerance. Report the fraction of trials inside as
geometry only. A broad acceptance area can include unrelated peaks.
Do not assign a true halo position to a control. Instead ask whether
its own peak already fell inside the paired injection's region.

Use both matched fresh pairs separately and their equal signed mean.
Keep Native and Cubic separate and include the equal endpoint average
as in D-408. Compare direct held signal, paired change and full signed
response. A win requires a unique positive leader. Show exact offsets,
the strongest inside versus outside margin including zero, and whether
the full inside leader exceeds the whole control peak. Give absent
winners or empty inside sets no artificial distance or gap.

Check each disk for repeatable inside leadership across AA and BB,
and repeatable inside leadership above the matched control peaks with
both control leaders outside or absent. Treat control ties conservatively.
Retain all disks, show nearby separately, and never count repeated
disks as independent galaxies. Keep detector, input files and holdout
unchanged. No data generation or training.

If inside wins also appear in controls, prioritize a negative control
for chance spatial agreement before any detector change. If direct
peaks are consistently distant despite accessible trials, test the
pattern transfer. If only full maps shift out, follow the residual
against the strongest outside rival. No passing result here qualifies
as blind detection.

## [Measured offsets](../generated/P6_arc_refit_radius.md)

Some grids cannot reach the old tolerance. Conversely the nearby
grids put much of the search inside it. Direct and paired peaks
land inside on every nearby fresh refit. The full response rarely
does so repeatedly while clearing the paired control.

At 135499/114 Cubic selects trial 25 on both fresh pairs, inside
and above both corresponding controls. The nearest is trial 30.
The averaged control itself selects 25. This is a reason to check
spatial coincidence, especially given the broad radius. It does
not rescue the nearest result. See the geometry table and the
individual rows for each control, injection and component.

Reproduce with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/s3_arc_refit_radius_report.py`.
