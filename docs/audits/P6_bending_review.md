# Development review of the bending and placement tests

This is a numerical and methods review within P6. The full phase audit is
still pending. The results do not qualify as registered paper claims.

| Check | Evidence | Result | Scope |
|---|---|---|---|
| Opposite-side prediction and profile experiments | [Replay](../generated/P6_bending.md) | PASS for reproduction | Independent calculations checked the development comparisons. The source forecast failed. The profile change limits the classification gain. |
| Location calibration | [Scan controls](../generated/P6_scan.md) | PASS for reproduction | Recomputed whole-image thresholds and location counts. The larger-mass gain is concentrated in smooth sources. |
| Annular placement | [D-196 scores](../../results/p6/s3_placement_v1.json) | PASS for reproduction | An independent review rebuilt positions from seeds and compared the counts, Wilson intervals, paired intervals and figure. Matching and overlap checks passed against the earlier development groups. |
| Residual-based cutoff | [D-199 replay](../generated/P6_residual.md) | FAIL for advancement | Independent recalculation reproduced the paired gain, thresholds, false alarms and decision. The false flag ceiling failed for smooth sources with a changed main lens slope. |
| Matched calibration | [D-201 replay](../generated/P6_matched.md) | PASS for the development screen | Independent checks recovered thresholds, false flags, localisations, quiet twins, paired intervals and the decision. Seeds, input digests and overlap checks against prior archives passed. |

## What the checks cover

The location scan estimates the change in image light from a deflection.
Removing locally fitted directions reduces sensitivity to the assumed
source and main lens. The response is a ranking statistic. It is not a
posterior mass or a detection significance. A spherical slope derivative
only approximates an elliptical change. Fit bounds and bright knots can
leave coherent residuals.

Each lens contributes a matched group. The same random position is used
under changes to the lens and source. The near-peak placement in D-196
can change with the view. Both brightness guesses and the negative-twin
control reuse the search flags. The stored maxima support a count replay.
Recomputing the brightness maxima from pixels would require regenerating
the images. Parameter bounds and iteration limits are separate checks.

The D-199 split almost identifies the simulated source recipe. Its conditional
interval omits calibration uncertainty and does not correct for repeated
development choices. A low false-alarm rate in one population gives no
assurance about a population with different source structure.

D-201 uses those earlier negatives for calibration and evaluates fresh
groups. Relative to the old split, false alarms dropped and some successful
locations were lost. The number of correct localisations with quiet twins
changed little. The gain over matched pooling comes from smooth sources.
Some calibration cells are empty or contain only one example. No general
false-alarm guarantee or external model ranking follows.
