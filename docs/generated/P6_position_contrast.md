# Is the small halo changing the position map?

Simulation-only diagnostic from `scripts/s3_position_contrast.py`. The matched comparison requires a second image of exactly the same galaxy, foreground lens and noise draws with the injected halo removed. That image is unavailable for an observed lens.

Each row uses the same 32 simulated injections. A guess counts if the largest response is positive and within 0.3 arcsec. No alarm threshold is applied. The maps are the preliminary lens-projected responses before candidate refitting. These counts are not detections.

| Galaxy light | Fit | Blind | Matched subtraction | Unrelated subtraction | Gained | Lost | Paired change in percentage points, 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|
| COSMOS | Original | 7 | 19 | 10.6% | 15 | 3 | +37.5 [+15.6, +59.4] |
| COSMOS | Extended | 7 | 18 | 11.2% | 13 | 2 | +34.4 [+12.5, +53.1] |
| COSMOS | Targeted | 7 | 16 | 10.5% | 11 | 2 | +28.1 [+9.4, +46.9] |
| Smooth copy | Original | 4 | 12 | 6.5% | 9 | 1 | +25.0 [+9.4, +40.6] |
| Smooth copy | Extended | 6 | 13 | 6.4% | 9 | 2 | +21.9 [+3.1, +40.6] |
| Smooth copy | Targeted | 3 | 11 | 5.5% | 8 | 0 | +25.0 [+9.4, +40.6] |

Blind uses only the injection image. Matched subtracts its own negative score map. Unrelated uses the mean success fraction over all off-diagonal pairings. Those pairings share galaxies and are descriptive. Intervals resample galaxy IDs for matched minus blind. They are exploratory and unadjusted. The template gradients and nuisance fits vary across the pair, so subtraction includes changes in the fit as well as the physical response.

Sharing noise draws can cancel noise that would remain in a real observation. A gain here would motivate learning to suppress background structure. It cannot determine a physical sensitivity limit or validate a deployable detector.

[Actual alarm and recovery counts](P6_strength.md)
