# D-423 · Is pairing the exposures weakening the response?

## Frozen design

[D-422](P6_arc_lens_scale.md) found a scale ambiguity in assigning
score changes to a weighted projection and a divisor.
[Zackay and Ofek](https://arxiv.org/abs/1512.06872) distinguish
filtering individual exposures from combining them for point-source
detection. Here the target is extended and the same clean hidden
light is reused. Their optimality result cannot be assumed.

With p exposures the existing signed score can be written

    r_i = q_i / sqrt(E_i)
    w_i = sqrt(E_i) / sqrt(p sum_i E_i)
    z = sum_i w_i r_i = mean(q_i) / sqrt(mean(E_i))

The squared weights sum to 1/p. The weights need not sum to unity.
They are coefficients, not probabilities. Both factors are invariant
to multiplying the entire template at either endpoint by any positive
constant shared over its exposures. Scaling one exposure alone can
change the weights. Validate reversal, common endpoint scaling and
the identity at each trial. Average effects across both replacement
orders. Use R for normalized response and W for exposure weight.
Report fixed and moving competitors, halo and smooth contributions,
matched control clearance, signed and absolute effects, counts of
declines and their main negative contribution. Keep D-422 groups,
native endpoints, D-421 checks, omissions and primary nearby III
change B to J. Require magnitude agreement over orders and omissions
as in D-422. For each primary nearby decline check the direction of
the normalized response in each exposure separately.

As a diagnostic, replace the coefficients by equal weights 1/p at
both endpoints and in the original matched control. Compare the
direct target and nearest margin, direct and full nearest wins,
losses and gains, and control clearance to the native combination.
Count whether declines versus the respective B persist, appear or
disappear. Keep a change in response separate from a win. All
comparisons are dependent simulations on existing D-420 outputs.
No fitted weights, new observations, change to the live search or
holdout. A response change still combines geometry and weighting
within an exposure. It is not a pure shape measurement.
