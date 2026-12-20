# Do opposite windows trace the same source?

D-334 · [Replay](../../results/p6/s3_arc_sector_rays_v1.json) · [Method](../research/P6_arc_sector_release.md). Transfer **fail**. Lower than both references on 1/6 observed and 1/6 conditional groups.

Mean common ray mass on controls, normalized per window before overlap. Only the reverse-parity mass multiplies the D-331 weight, separately per exposure. Pairs share a fit. Counts of zeros refer to exact zeros on this grid.

Galaxy | Stream | Pairs | Zero reverse | Reverse | Same | Ignoring parity | Max reverse
---|---|---:|---:|---:|---:|---:|---:
40818 | A | 4 | 4 | 0.0000000 | 0.0001550 | 0.0001550 | 0.0000000
40818 | B | 4 | 4 | 0.0000000 | 0.0001020 | 0.0001020 | 0.0000000
135499 | A | 6 | 0 | 0.0092605 | 0.0093135 | 0.0160051 | 0.0256607
135499 | B | 6 | 0 | 0.0119691 | 0.0152135 | 0.0230546 | 0.0292432
38709 | A | 6 | 0 | 0.0292628 | 0.1527164 | 0.1679850 | 0.0688001
38709 | B | 6 | 0 | 0.0254673 | 0.1417134 | 0.1537915 | 0.0719714

Control MSE under common whitening, paired projection after refitting, raw control MSE in counts squared.

Galaxy | Stream | Observed none | Self | Gated | Conditional none | Self | Gated | Paired | Raw
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 7.1036771 | 7.0109680 | 7.1036771 | 6.4141149 | 6.2913190 | 6.4141149 | 0.6637630 | 596514.9230227
40818 | B | 6.6380760 | 6.2545025 | 6.6380760 | 7.0926242 | 6.6934214 | 7.0926242 | 1.1378302 | 636603.2207740
135499 | A | 1.3756918 | 1.3868336 | 1.3757637 | 0.7458194 | 0.7766250 | 0.7459778 | 1.5222442 | 87791.7381052
135499 | B | 1.3469028 | 1.3662572 | 1.3465983 | 0.8892463 | 0.9095216 | 0.8890158 | 0.8281238 | 92535.7746557
38709 | A | 15.1621461 | 13.0657403 | 15.1617255 | 14.9470872 | 12.8528394 | 14.9465373 | 1.1674815 | 13416714.0749998
38709 | B | 15.1177948 | 13.2681570 | 15.1189927 | 14.7610458 | 12.8747573 | 14.7616950 | 1.4007488 | 13588541.3159049
