# D-450 · Review of spatial spectroscopy and position bounds

[Research note](../research/P6_field_spectroscopy.md) · [Calculated margins](../generated/P6_field_spectroscopy.md)

| Question | Independent check | Result |
|---|---|---|
| Do the settings span the interval? | Recalculated the signed differences from the instrument descriptions and pinned filter edges. Checked the [MSA-3D redshifts](https://arxiv.org/html/2408.08350) using the [vacuum line wavelength](https://classic.sdss.org/dr7/algorithms/linestable.php) and printed precision. | Arithmetic agrees. The redshift perturbation illustrates rounding only. |
| Is there spatial information in EGS? | Reviewed [GO-7014](https://arxiv.org/html/2612.24664) and MSA-3D. Distinguished companion identification, scan coverage and point-like line recovery. | Yes. No calibration of the requested extended-pair position errors found. |
| Does the UDS example show the required recovery? | Checked [Himiko](https://arxiv.org/html/2504.03156v2), [KROSS](https://arxiv.org/html/1707.02302) and [KMOS3D](https://arxiv.org/html/1909.11096). | Unresolved. The revised text distinguishes G395H clumps from PRISM coverage. The table identifies the ESO common band explicitly. |
| Can the exact checker distinguish invisible changes? | Compared the solver against an independent integer-minor calculation, including dependent rows, pivot orders, constant coordinates and changes in total alone. Checked returned scene pairs directly. | Pass for the stated nonnegative cone. The code now uses rational entries throughout the witness. |
| Does the missing-light bound cover both displacement directions? | Independently checked the derivation and ran the extremum test against the earlier pixel method with fractional inputs, zero limits and invalid inputs. | Pass for simultaneous limits, common weights, positive captured flux and fixed membership. No field limits supplied. |

The [report script](../../scripts/s3_field_spectroscopy_report.py)
checks both pinned archives, compares the stored configuration and
recomputes the table before printing. The report reproduced exactly.
Run the [focused tests](../../tests/test_s3_field_spectroscopy.py)
for rank, ambiguity, conditioning and missed-light checks.

**Scope.** This is a literature and mathematical review. No survey
files were acquired. No empirical estimate of contamination, per-source
error, or improvement in small-halo detection follows. Both source
identity decisions remain blocked. The holdout stayed sealed.
