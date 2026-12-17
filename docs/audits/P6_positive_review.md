# Review of the positive source and lens refit

## Numerical verification

Independent calculations reproduced the polar deflections, the
zero-padded interpolation, the optical operator on impulses and its
transpose, the penalised objective and the preliminary response over
the search grid. Finite differences checked the source coefficients,
translations, angular terms, Einstein radius, radial slope and halo
strength. The reviewer checked opposite slope signs and multiple
subpixel sampling levels. The [regression tests](../../tests/test_s3_positive.py)
compare the forward model with the earlier ray model, its sparse
interpolation matrix and direct pixel integration.

The independent check also reproduced the no-halo restart. It prevents
crediting a candidate for an improvement the null model can match
when restarted from that solution.

## Limitations identified before interpreting the job

- A tiny numerical fixture changed winning positions when the stopping
  tolerance changed, despite successful solver status. This is a warning
  about the method. It does not measure the prevalence of this effect on
  COSMOS galaxies. Repeat at tighter settings before making a stable
  detection claim.
- An iteration-limited candidate can win. The original numerical check
  leaves out the joint initialiser and calibration. D-215 adds both and
  checks the effect of withholding decisions with any incomplete fit.
  The original records remain intact.
- A zero score still has a winning grid index. Use the eligible position
  count for interpretation. The primary endpoint also requires a flag.
- The shortlist can lose true positions before refitting. Compare the
  negative companion's ranking at the same injected position to check
  how often the galaxy itself produces similar guesses.
