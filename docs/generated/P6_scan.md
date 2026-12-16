# Blind localisation of a simulated extended halo

Generated from public per-image results by `scripts/s3_scan_evidence.py`. Every rate below counts whole images. Each lens has several matched versions. These are controlled simulated injections, not observed detections.

## D-194 · Development screen

Parent masses before truncation are 1e+09 and 1e+10 solar masses. An injection counts as located if it triggers a flag within 0.3 arcsec of the true position. The search evaluates 80 locations without access to the injection label or position.

| Source and lens | Adjustment | False flags | Located, lower mass | Located, upper mass |
|---|---|---:|---:|---:|
| Smooth | Light fit | 0/32 | 0/32 | 0/32 |
| Smooth | Light + slope | 0/32 | 0/32 | 0/32 |
| Smooth | Light + scale | 0/32 | 0/32 | 5/32 |
| Smooth | All three | 0/32 | 0/32 | 24/32 |
| Clumpy | Light fit | 1/32 | 1/32 | 0/32 |
| Clumpy | Light + slope | 2/32 | 1/32 | 1/32 |
| Clumpy | Light + scale | 0/32 | 0/32 | 0/32 |
| Clumpy | All three | 4/32 | 1/32 | 4/32 |
| Smooth, varied slope | Light fit | 0/32 | 0/32 | 1/32 |
| Smooth, varied slope | Light + slope | 0/32 | 0/32 | 0/32 |
| Smooth, varied slope | Light + scale | 7/32 | 2/32 | 5/32 |
| Smooth, varied slope | All three | 0/32 | 0/32 | 24/32 |
| Clumpy, varied slope | Light fit | 7/32 | 1/32 | 1/32 |
| Clumpy, varied slope | Light + slope | 3/32 | 1/32 | 0/32 |
| Clumpy, varied slope | Light + scale | 2/32 | 0/32 | 0/32 |
| Clumpy, varied slope | All three | 6/32 | 1/32 | 0/32 |

## D-196 · New groups with no changes to the thresholds

Only the larger halo was tested. Peak cases were placed near a bright arc. Area cases were placed uniformly by area in the annulus. The brightness control uses the brightest observed pixel. The twin control uses the maximum from the matched negative. Both keep the same flag decision as the search. Located counts include all injections in the denominator.

| Source and lens | Placement | False flags on matched negatives | Grid accessible | Flagged | Located | Brightest pixel | Negative twin |
|---|---|---:|---:|---:|---:|---:|---:|
| Smooth | peak | 0/48 | 48/48 | 31/48 | 31/48 | 28/48 | 3/48 |
| Smooth | area | 0/48 | 48/48 | 25/48 | 25/48 | 3/48 | 0/48 |
| Clumpy | peak | 6/48 | 48/48 | 11/48 | 6/48 | 10/48 | 4/48 |
| Clumpy | area | 6/48 | 48/48 | 11/48 | 3/48 | 0/48 | 0/48 |
| Smooth, varied slope | peak | 0/48 | 48/48 | 35/48 | 35/48 | 32/48 | 5/48 |
| Smooth, varied slope | area | 0/48 | 48/48 | 25/48 | 25/48 | 3/48 | 0/48 |
| Clumpy, varied slope | peak | 9/48 | 47/48 | 14/48 | 2/48 | 12/48 | 1/48 |
| Clumpy, varied slope | area | 9/48 | 48/48 | 10/48 | 0/48 | 0/48 | 0/48 |

### Paired differences in localisation

Percentage points with 95% intervals resampling independent groups within slope assignment. The same negative is reused for both placements. Intervals condition on the fixed thresholds.

| Source and lens | Area minus peak | Area minus brightness | Area minus negative twin |
|---|---:|---:|---:|
| Smooth | -12.5 [-29.2, +4.2] | +45.8 [+33.3, +60.4] | +52.1 [+37.5, +66.7] |
| Clumpy | -6.2 [-16.7, +4.2] | +6.2 [+0.0, +14.6] | +6.2 [+0.0, +14.6] |
| Smooth, varied slope | -20.8 [-37.5, -4.2] | +45.8 [+33.3, +58.3] | +52.1 [+39.6, +64.6] |
| Clumpy, varied slope | -4.2 [-10.4, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

Fits at the iteration limit · D-194 0, D-196 0. All cases retained.

[Methods and scope](../research/P6_bending.md)
