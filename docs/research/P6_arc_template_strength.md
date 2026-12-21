# D-376 · Is the halo distortion too strong or the wrong shape?

[Build plan, branch A](P6_D375_plan.md) · [D-375](../generated/P6_arc_wide_rerank.md)

## Why separate the questions?

[Erler et al.](https://arxiv.org/abs/1809.06446) discuss response to a
known template in the presence of contamination. A scalar can rescale
that template but cannot rotate it. [Minor et al.](https://arxiv.org/abs/1612.05250)
show why the mass constrained by lensing and the inferred total mass
need care. [Tsang et al.](https://arxiv.org/abs/2401.16624) find strong
dependence on concentration and resolution. Our multiplier changes
neither the halo profile nor the length scale of its deflection.
It cannot be read as a mass estimate. A larger searched peak also
requires new calibration before any detection claim, as motivated by
[Gross and Vitells](https://arxiv.org/abs/1005.1891).

## Choices before calculation

Replay the entire D-375 table. Use every wide cubic control and
injection, original supports, grid, scene identities and fitted
operators. Preserve D-373 numerical ties on displayed map rankings.
Use the inherited nearby subset for the decision. Report other
sites separately. Keep observational scores separate from the isolated
simulated signal plus cost. The latter still depends on noisy fits.

For trial k use D-361 energy E and linear term q. Sum the saved
smooth, signal and direct noise projections for observed q. Use only
the signal projection for isolated q. In both cases verify the score
q − E/2 against D-375. Take exact fractions of each stored binary
term before summing and differencing for feasibility. Strength a
applies to the predicted halo template. D-374 scaled the error instead.

- Fixed. Reproduce the original rankings at a = 1.
- Shared within a map. A unique nearest winner j at a positive
  strength requires a (E_k − E_j) > 2 (q_k − q_j) for every rival k.
  Beating the absent halo also requires −a E_j > −2 q_j. Intersect
  strict bounds, retaining ties as exclusions. Report feasibility
  separately without and with the null, and intersection across all
  nearby maps. No oracle-selected strength enters a detector.
- Profiled. Each trial maximizes a q − a² E/2 over a ≥ 0. For E > 0,
  the maximizer is max(q, 0)/E and peak max(q, 0)²/(2E).
  A zero template must have zero response. Its score stays zero
  with multiplier undefined. Keep ties with the null. Report nearest
  wins, wins above zero, radius, and control peak changes. A score
  above zero is only a preference over the null. No search cutoff.
  Report weak-template diagnostics including minimum positive norm
  and largest multiplier. A profiled peak cannot decrease in exact
  arithmetic since the fixed strength is available.

In the isolated injected map let D be the simulated response power
stored as wide. Require q² ≤ DE within numerical precision. For
nonzero norms, report cosine q/√(DE), norm ratio √(E/D) and optimal
multiplier. Squared distance satisfies D + E − 2q = ||d − w||².
With a free nonnegative amplitude the score becomes D times half
the squared positive cosine. A better aligned rival can thus win
even after rescaling. Compare the nearest, strongest fixed rival
and strongest profiled rival on the same map. Undefined directions
and ties provide no evidence for a shape advantage.

If a rival still has strictly greater positive alignment on any
nearby isolated map after profiling, take branch B of the plan
and examine physical template fidelity. If every isolated nearest
wins above zero after profiling, assess whether shared scaling
suffices and follow branch C for residual observed instability.
Keep ambiguous cases explicit. Neither outcome licenses a new
detector, fresh sample or holdout access.
