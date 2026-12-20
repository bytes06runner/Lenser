# Does tracing beyond the opposite sector locate more common source coverage?

D-335 · [Archive](../../results/p6/s3_arc_sector_trace_v1.json) · [Method](../research/P6_arc_trace.md). Common mass on the fitted source grid, averaged over directed sectors and noise streams. Stable means the same unique positive maximum in both streams. Missing matches stay in the denominator.

Galaxy | Scene | Orientation | Directions | Opposite | Best | Strict gains | No overlap | Stable
---|---|---|---:|---:|---:|---:|---:|---:
40818 | control | reverse | 16 | 0.0000000 | 0.1143679 | 16 | 0 | 7/8
40818 | control | same | 16 | 0.0012481 | 0.0757263 | 13 | 0 | 7/8
40818 | control | any_parity | 16 | 0.0012481 | 0.1843742 | 16 | 0 | 8/8
40818 | small | reverse | 16 | 0.0000000 | 0.1104949 | 16 | 0 | 7/8
40818 | small | same | 16 | 0.0008321 | 0.0746582 | 14 | 0 | 8/8
40818 | small | any_parity | 16 | 0.0008321 | 0.1791093 | 16 | 0 | 8/8
135499 | control | reverse | 24 | 0.0158514 | 0.1453681 | 24 | 0 | 9/12
135499 | control | same | 24 | 0.0168536 | 0.0654720 | 18 | 0 | 9/12
135499 | control | any_parity | 24 | 0.0285818 | 0.1586416 | 24 | 0 | 10/12
135499 | small | reverse | 24 | 0.0169222 | 0.1490161 | 24 | 0 | 8/12
135499 | small | same | 24 | 0.0181872 | 0.0627000 | 18 | 0 | 8/12
135499 | small | any_parity | 24 | 0.0304589 | 0.1577516 | 24 | 0 | 9/12
38709 | control | reverse | 24 | 0.0297697 | 0.1388408 | 24 | 0 | 9/12
38709 | control | same | 24 | 0.1179554 | 0.1606082 | 10 | 0 | 9/12
38709 | control | any_parity | 24 | 0.1345352 | 0.2263494 | 17 | 0 | 11/12
38709 | small | reverse | 24 | 0.0300101 | 0.1374426 | 24 | 0 | 10/12
38709 | small | same | 24 | 0.1169820 | 0.1581279 | 10 | 0 | 8/12
38709 | small | any_parity | 24 | 0.1324443 | 0.2257834 | 17 | 0 | 10/12

## Reversed-orientation pixel matches with brightness and radius controls

Disk pool adds every diagonal window to the original opposite region. Sector pool uses the other diagonals. Common IDs means at least one identical selected high pixel across both streams. All counts include unavailable cases.

Galaxy | Scene | Target | Original eligible | Pool eligible | Pool in both streams | Common IDs | New matches | Lost
---|---|---|---:|---:|---:|---:|---:|---:
40818 | control | sector | 0/16 | 13/16 | 6/8 | 6/8 | 13 | 0
40818 | control | disk | 4/4 | 4/4 | 2/2 | 2/2 | 0 | 0
40818 | small | sector | 0/16 | 12/16 | 6/8 | 6/8 | 12 | 0
40818 | small | disk | 4/4 | 4/4 | 2/2 | 2/2 | 0 | 0
135499 | control | sector | 15/24 | 24/24 | 12/12 | 12/12 | 9 | 0
135499 | control | disk | 6/6 | 6/6 | 3/3 | 3/3 | 0 | 0
135499 | small | sector | 16/24 | 24/24 | 12/12 | 11/12 | 8 | 0
135499 | small | disk | 6/6 | 6/6 | 3/3 | 3/3 | 0 | 0
38709 | control | sector | 13/24 | 24/24 | 12/12 | 11/12 | 11 | 0
38709 | control | disk | 6/6 | 6/6 | 3/3 | 3/3 | 0 | 0
38709 | small | sector | 12/24 | 24/24 | 12/12 | 11/12 | 12 | 0
38709 | small | disk | 6/6 | 6/6 | 3/3 | 3/3 | 0 | 0

These are dependent development exposures and selected sites. No detection rate or localization estimate.
