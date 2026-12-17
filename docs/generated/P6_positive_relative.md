# Image-relative peak on spent search maps

Post hoc replay by `scripts/s3_positive_relative.py`. The threshold 2.5649 flags 2/40 earlier negative COSMOS images. Each view has 32 paired groups.

Subtract the map mean and divide by the population standard deviation of the map. The response is a relative contrast. The empirical cutoff applies to the maximum over the image.

| View | Flags | Located | Quiet | False | Incomplete initial fits among located |
|---|---:|---:|---:|---:|---:|
| COSMOS | 5 | 3 | 0 | 6 | 0 |
| Smooth copy | 6 | 0 | 0 | 7 | 0 |

Quiet requires an unflagged negative companion. Failed fits are retained. This reuses the [development results](P6_positive.md) that motivated the rule.
