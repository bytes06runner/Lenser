# Multiple-image development review

[Design](../research/P6_conjugate.md) · [Matched pairs](../generated/P6_conjugate.md) · [Signal replay](../generated/P6_arc_replay.md)

## Contrast only

An independent reviewer recomputed the calibration cutoffs, alarm
counts, correctly located flags, quiet outcomes and negative-companion
controls from the saved maps. The reviewer also checked fitted statuses,
unique matched pixels, group identifiers and disjoint image hashes
against earlier location experiments. No discrepancy was found.

| Question | Outcome | Reason |
|---|---|---|
| Do matched differences improve random-area detection? | FAIL | Neither primary arm recovered any random-area injections |
| Are false alarms demonstrably lower? | UNCLEAR | The exact paired differences include too few discordant cases |
| Does correspondence beat scrambled matching? | FAIL | No improvement established for the primary outcome |
| Did the numerical replay reproduce the search? | PASS | Pixel digests, matches, winners and empirical flags agreed |

In response to review, the replay checks the calibration uncertainty
of the double-precision score comparison, including the score defining
the cutoff. It separately calibrates tighter matches. The double-precision
distance search uses the same inferred geometry as production. Replay
uses the same simulator and some derivative helpers. It does not provide
an external validation of the forward model or the physical truth of
each proposed match. The fitted ray map may be wrong.

## Full pair basis

The reviewer independently reconstructed the [basis comparison](../generated/P6_arc_basis.md)
and [different-galaxy ranking](../generated/P6_basis_summary.md) for the
weighted reference, basis, rolled basis and unrotated methods. Cutoffs,
flags, correct locations and ranking fractions agreed. Galaxy identifiers
were distinct between calibration and evaluation and disjoint from
the preceding contrast experiment. Detection failed.

The [image check](../../scripts/s3_basis_check.py) reproduced every
observation digest, replayed sample selection and checked pair integrity.
A seeded subset of observations from both splits passed an alternate
calculation that projects before rotation and uses the Student density
in double precision. This checks numerical implementation. It shares
the original fitted model and does not validate it on real lenses.
