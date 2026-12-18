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

## Independent replay of the original comparison

A separate calculation verified the image and galaxy split, search
positions, scores, calibration cutoffs, detection counts, intervals
and failure guards. It also reproduced the [shortlist comparison](../generated/P6_positive_positions.md),
[relative score](../generated/P6_positive_relative.md) and
[calibration tail](../generated/P6_positive_audit.md). The position
response on COSMOS is exploratory. None of its inspected list lengths
cleared the multiplicity adjustment. The relative score produced
matches on galaxies whose negative companions also triggered alarms.

## Shared null correction

The earlier D-219 job stopped in calibration. Even with strength fixed
at zero, the earlier routine supplied a gradient in the fixed coordinate
that depended on the trial deflection. An independent numerical fixture
reproduced divergence of converged solutions and found identical
solutions after removing that gradient. The precise sequence of steps
inside the failed worker is unavailable.

D-220 removes the trial field from the initial, continued and restarted
no-halo optimisations. The extended and targeted searches share the
initial fitted vector and common continuation. The winning alternative
determines the separate restart for each search. Tests reverse the search
order and perturb the stored starting vector. The comparison with the
historical method includes this solver change.

## Corrected Kaggle output

Independent recomputation from the archived scores verified the pinned
revision, configuration, image-hash records, galaxy separation and
common initial and continued fit digests. The [recovery table](../generated/P6_strength.md)
and [position contrast](../generated/P6_position_contrast.md) reproduce,
including the unrelated-galaxy control and paired intervals. The review
compared archived digests. It did not obtain the worker's raw pixels or
fitted parameter vectors for separate hashing.

Both corrected methods passed the solver completion check. Neither
returned a flag at a correct location in either view. Several successfully
terminated fits have large projected steps, so the check is evidence of
termination only. The location gain from subtraction requires counterfactual
images and originally included common noise draws.

## Independent noise check

A separate review of the pinned code and [archived maps](../../results/p6/s3_contrast_noise_v1.json)
reproduced every count and paired interval in the [noise comparison](../generated/P6_contrast_noise.md).
The reviewer checked scene parameters against the parent experiment, distinct
per-galaxy seeds, image and fit digests, and the shared and crossed pairings.
The local image hashes were distinct from those recorded on Kaggle.
Raw pixels were unavailable for independent hashing.

The review averaged noise draws within each galaxy before resampling
galaxies. Under independent noise, subtraction gained and lost the same
number of nearby guesses. The interval allows both improvement and harm.
The excess over halo-free pairs is exploratory location evidence. No
detection threshold was tested in this comparison.
