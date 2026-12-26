# D-424 · Weighted signal length or pattern alignment?

## Frozen matched replay

[D-423](P6_arc_lens_pairing.md) isolated the change within each
exposure. D-420 kept the cross product q and template energy E but
did not store the signal energy D for every weighting. Recover that
missing scalar for each exposure and covariance using only the same
development inputs and the same D-420 exterior reconstruction.
Reproduce the keys, masks, identifiers, all template energies and all
projection rows. No new draws, fitting choices or changed algorithm.
Use the existing short local batches. Stop on any mismatch.

[Normalized overlap](https://arxiv.org/pdf/gr-qc/0612100#page=6)
separates response length and shape in matched filtering. This is
a mathematical analogy across applications. [Erler et al.](https://arxiv.org/abs/1809.06446)
discuss spatial templates and contamination. [D-376](P6_arc_template_strength.md)
used a related angle on different data. Here K is the fitted
covariance. For hidden direct injection h and transferred pattern t,

    D = hᵀ K⁻¹ h
    q = tᵀ K⁻¹ h
    E = tᵀ K⁻¹ t
    r = q/√E = √D × (q/√(E D))

Require finite positive powers, Cauchy–Schwarz and agreement of a
triangular whitening with a direct solve. Check the resulting cosine
against explicit normalized vector products. Reject undefined
directions. No truth in a search decision. Evaluate the pooled
identity using means of D, E and q, equivalent to stacking exposures
with a common scale. A scalar length shared across all trials cannot
change their direct ordering. Check this against the original maps.
Both length and angle depend on the fitted weighting, even though the
actual signal and trial pattern stay fixed during a block switch.

## Reading rules

Use the D-423 groups, contexts and switches. Primary is nearby III
B to J. Split each exposure response into length and cosine effects
by averaging both switch orders. Multiply these effects by the mean
of the two D-423 exposure weight vectors and sum over exposures to
recover the D-423 response effect. Verify it and keep the separate
weight change. Independently split the pooled direct target and
direct gap into length and alignment, checking every trial and the
strongest rival including zero. Report both orders, signed and mean
absolute effects, individual declines, galaxy omissions and competing
locations. Stable magnitude requires agreement over both paths,
the mean and every omission within a context. Check the direct
cosine at the true nearest trial against the best rival and report
unchanged full wins and matched control clearance. Separate the
contribution to score changes from a persistent wrong location.
No threshold, chosen scale, training or holdout.
