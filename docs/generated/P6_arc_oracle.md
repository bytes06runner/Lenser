# Can the physical grid locate the injection with the galaxy and lens supplied?

D-288 · [Archive](../../results/p6/s3_arc_oracle_v1.json) · [Earlier masked search](P6_arc_factor.md) · Development simulations only.

Search over 280 positions per mass (1e+09 and 5e+08 solar masses). Near means within 0.3 arcsec. Repeats give nearby peaks among 128 new noise draws on each fixed scene. Same draws for both pixel sets.

COSMOS | Pixels | Count | Expected error (″) | Observed error (″) | Repeat near | Expected gap | Observed gap | Best expected | True bound | Control peak
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | full | 3136 | 0.0786 | 0.1144 | 105 | +2.6795 | +0.1636 | 8.8967 | 9.3043 | 0.8159
40818 | windows | 528 | 0.0786 | 0.9869 | 90 | +1.2932 | -0.0006 | 5.2041 | 5.4190 | 2.3895
135499 | full | 3136 | 0.0507 | 0.1577 | 99 | +1.6711 | +1.3201 | 8.0516 | 8.1513 | 0.1159
135499 | windows | 528 | 0.0507 | 0.2355 | 51 | +0.3714 | +0.2538 | 3.2666 | 3.3092 | 1.1222
38709 | full | 3136 | 0.0565 | 0.0970 | 128 | +20.4596 | +24.6770 | 86.0713 | 87.6470 | -16.3743
38709 | windows | 528 | 0.0565 | 0.0970 | 127 | +11.2514 | +18.7835 | 47.0485 | 48.3585 | -6.6555

Expected error is the distance to the maximum of the expected log likelihood ratio. Gap is the best nearby score minus the best distant score. True bound uses the injected profile and position only after the search. The control peak is the maximum log ratio on the matched no-halo exposure. No alarm threshold. These are forced positions. Windows are the union of the earlier target pixels, with a supplied model and direct likelihood.
