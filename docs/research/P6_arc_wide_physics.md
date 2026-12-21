# D-377 · Which physical ingredient changes the alignment?

[Previous test](P6_arc_template_strength.md) · [Research survey](P6_D375_plan.md)

[Minor](https://arxiv.org/abs/2408.11090) tests pixel integration in
a real lens. [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
show how angular lens structure can cause false positives.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) study how
source regularization can absorb perturbations. [Tsang et al.](https://arxiv.org/abs/2401.16624)
show that concentration and resolution can change sensitivity.
These motivate separate interventions. None determines the culprit here.

## Before running

Keep all D-361 control and injected wide cubic fits, masks, weights,
positions and streams. Recover the positive spline coefficients from
the original exterior once per exposure and site. Replay the native
fit, energy, signed terms, projected power and score. Reproduce
D-375 and D-376 before interpretation. Use matching archive hashes.
Verify both smooth simulator counts and the supplied injected change
at the supplied center before and after the exterior subtraction
and whitening. For controls use the paired profile and position only
as diagnostic template metadata. Their signal column stays zero.

Render finite changes in source brightness from the deflection at
every trial. Keep the fitted origin for both ray maps. Restore the
origin only for the simulator source. The fitted spline coefficients
already include the brightness scale. Integrate before convolution.
Compare native sampling to simulator sampling at the native crop,
then add the simulator border at unchanged fine sampling. Keep the
same point spread function. This is an integration and edge test,
not a general telescope validation.

With padded optics cross supplied source light (S), translated true
smooth rays (G), and injected angular halo profile (P) in every
combination. A missing letter keeps the fitted or scan value.
Use a common projection R and covariance C within each map. Store
scores, energies and signed linear terms as in D-361. Include a
diagnostic center column excluded from all rankings. For possible
later tests store the template inner products and fresh-noise
covariance for the native and fully supplied banks, including the
center. Use the actual scene mean for the Gaussian shot and sky
variance as in D-371. Do not use those matrices to tune a score.

## Reading rule

For the inherited nearby group, identify any cases where a rival
has higher positive isolated alignment than the nearest trial under
D-376. Freeze that rival. Compare signed nearest-minus-rival cosine
gaps before and after each substitution. Also re-rank the whole
grid in every arm. A fixed-rival reversal alone need not give a
nearest win. Use D-373 numerical ties. Undefined cosines cannot
support an attribution. Report fixed strength and profiled isolated
rankings, observed fixed rankings, distances, control peaks and the
sign of the nearest score against the null. Retain off-region cases
separately. No physical mass, alarm or independent detection claim.

Report exact differences in the gap for each optics step. For the
padded factorial report every marginal change holding the other
ingredients fixed and the inclusion-exclusion interactions relative
to the padded baseline. A factor is sufficient on the difficult
views only if changing it alone restores a unique profiled isolated
nearest win in every such view. Check regressions elsewhere. Call
its direction consistent only if its marginal gain is strictly
positive in every difficult view and every context. This is a
conditional template test. It cannot tell us which change a detector
can learn from the data.

If the supplied grid still misses despite center closure, check
angular sampling versus image-space distinguishability. Otherwise
inspect the implicated ingredient and test how much of its advantage
survives observed errors. Retain all controls and the original detector.

## Outcome

[Results](../generated/P6_arc_wide_physics.md) · [Review](../audits/P6_arc_wide_physics_review.md)

Only the supplied background light passes the stated single-ingredient
test. It improves the difficult site's fixed cosine gap under every
configuration of rays and profile, in each stream. It restores all
nearby isolated nearest wins with amplitude fitting. At unit strength
it still leaves a miss. Neither the sampling change nor the added
border reverses the difficult ordering. Geometry helps in some
contexts and hurts in others. Profile changes also have mixed signs.

Even with every ingredient supplied the observed map still misses
the exact nearest location throughout. Many control maxima rise.
All arms use the original residual and weighting. In particular,
supplying true light to construct a template does not remove smooth
error from the data. The comparison identifies a weakness in the
response shape on a repeated site. It does not validate an improved
detector or isolate a universal cause of localization failures.

## Reproduction

Use the [thread limits](../HANDOFF.md). The producer ran at 34fc228
with the original local development assets. It refuses an existing
result. The archive is at 74e674f. Replay the report at e995d8e or
later with full repository history. Run only the last command with
the archive present.

```sh
.venv/bin/python scripts/s3_arc_wide_physics.py
.venv/bin/python scripts/s3_arc_wide_physics_report.py
```
