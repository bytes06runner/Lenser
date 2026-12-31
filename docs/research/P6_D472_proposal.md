# D-472 · Can a paired change in local arc shape identify the halo?

**Proposal only. No registration, allocation, implementation or data access.**
[Reason to change method](P6_D471_close.md) · [Design arithmetic](../generated/P6_D471_close.md#proposed-d-472)
· [Inherited physical law and statistical protocol](P6_D471.md).
D-471 is closed. A new comparison with its own controls cannot rescue it.

## Hypothesis

A small change in deflection shifts light along the gradient of the
source, approximately δI = −∇S(β) · δα before blurring. Its sign changes
with source structure. A bright knot can dominate a single map without
changing much between a smooth lens and its injected twin. Learn which
**spatial contrasts change under injection** using both gradient and
curvature features. The objective must favor the true site over distant
sites on the original image too. The data could contain too little signal
for this to work. Blurring, object shot noise and a change in arc
brightness can also create the same features.

[D-262 and the failed branches](P6_D471.md#why-this-experiment) motivate
a nonseparable loss. D-471 transferred a single nuisance coordinate.
Here each matched training pair supplies a difference of full spatial
contrasts. No search for a hard negative or prediction of an unavailable
test companion. The use of a single anonymous map and the unconditional
miss denominator follow the [localization review](P6_D471.md#external-checks-and-rights).
No external weights, new data rights or literature priority assumed.

## One proposed method

Use the [policy constants](../../configs/p6_s3_d471_close_v1.yaml)
under `alternative`. Keep the original blind noisy crop, sky scale and
asinh transform Z. At each listed multiple of the detector Gaussian
PSF width in pixels, compute unit-sum Gaussian smoothing L with
reflection at the boundary. Use centred differences of L multiplied
by the scale for gradient g and by its square for Hessian H. Set
T = H − tr(H)I/2. Per scale use

`L, abs(Z−L), (Z−L)², gᵀg, tr(H), tr(H)², tr(TᵀT), gᵀTg`.

Absolute residuals avoid the structural identity L + (Z−L) = Z repeated
across scales. Check for duplicate or constant channels and report
the raw numerical rank before fitting. These features include
orientation-independent measures of sharpness and bending.
Their use of second differences can amplify noise. Standardize each
channel by the pooled training pixel mean and population deviation,
without labels or test statistics. Reject zero or invalid scales. Fit
a shared-form signed affine score per pixel, with a separate coefficient
vector per arm. Sample by the same bilinear rule at all fine sites.
No test-time normalization, truth, companion, residual from a fitted
source or fitted parameter update. No kernel choice on outcomes.

**Common loss B.** Use squared error to +1 on the original injected
disk and −1 elsewhere including all smooth pixels. Give the two classes
equal total weight. Add the stated ridge coefficient times the squared
norm of all non-intercept coefficients. Keep the original physical
grid, nearest target t, outside mask from the continuous injection and
training blocks. For each outside site j compute the injected score
difference m = z(t)−z(j). Let s be the smooth score difference at the
**recipient's** t and j. Average each penalty first over all outside
sites within injection, then equally over training injections. Require
a nonempty outside set. Use the same margin and overall auxiliary
coefficient as the [earlier design](../../configs/p6_s3_d471_proposal_v1.yaml).

|Learner|Penalty added to B, before multiplying by the auxiliary coefficient|
|---|---|
|Disk regression|None|
|Rival regression|R = mean((margin − m)²)|
|Swapped regression|Half R plus half mean((margin − m + s)²), with the other galaxy's smooth map in the block|
|Paired regression, sole candidate|Half R plus half mean((margin − m + s)²), with the same galaxy's smooth map|

The square contains the cross-product −2ms. Swapping can change the
fit even if the smooth marginal distribution stays fixed. It need not
do so. The recipient's sites and mask can also change the distribution
of the smooth term under swapping. Compare the whole intervention.
The contrast does not identify the cross-product alone. Compute both paired and swapped objective gradients at both
solutions and require a finite, numerically resolved difference on each.
Check on an analytic example that independent losses are swap invariant
and the interaction changes with a shared mask. Separately check different
recipient masks where the smooth marginal term can also change. Keep the common injected-only term because
pair cancellation can obscure failure to locate on a single image.
The preference for a finite margin may penalize a larger correct signal.
Do not tune it after inspection.

Use streaming FP64 sufficient statistics with fixed ordering and
independently checked QR on the weighted design including the ridge
rows. Standardize by an algebraic change of coordinates to avoid caching
all features. Require finite intermediates, full rank of the ridge-augmented design, conditioning and
residual checks, deterministic replay and agreement of two independent
implementations at the inherited elementwise tolerances including
coefficients, scores, objective derivatives and discrete choices.
A numerically unstable solve blocks the study. No iterative training
or stored FP32 weight differences. This is a new estimator with a new
validation obligation. It does not pass the earlier optimizer gate.

## Boundaries before any run

1. Seek approval for a **fresh fixed-algebra implementation and cost
   check only**. First freeze feature boundaries, stencils, scale rounding,
   deterministic reduction and streaming QR, condition and residual
   limits, transfer controls and stop rules. Use independent controls
   for feature symmetries, pair exchange, analytic gradients, unit
   conversion, site ties and a known exact small solve. Compare CPU and
   GPU if a GPU is proposed. A CPU-only protocol needs explicit separate
   review and approval. Do not inherit a readiness pass. No historical
   draws, models or maps. No device job is requested in this review.
2. Before scientific approval, require a conservative end-to-end forecast
   under the remaining joint ledger. Include setup, transfer, fixed
   checks, full stream, rank checks, repeated scoring, failed attempts,
   actual protected fit timings and peak memory and scratch. No speed
   credit for the old sparse projection or Mac timing. If the protected
   path cannot fit, stop. Freeze a fresh namespace and seeds, committed
   ancestry scan, disjoint groups, identical simulator and noise laws,
   aligned blind single-crop rosters, licensing and all original leakage
   and guard checks. Independent review, registration and separate full
   approval are mandatory before draws. Fix coefficients before calibration
   and freeze both cutoffs and predictions before unblinding.
3. Keep both original Guarded mass banks, all four new matched learners,
   all armwise calibration, family-risk and false-alarm rules, and the
   [complete one-shot decision](P6_D471.md#one-shot-decision). Require
   absolute recovery and lift, adverse-cutoff and nearest-site gains with
   positive paired lower bounds against every rival, and lift preservation
   versus every other learner. Report all failures, ties, ordinary H vs H,
   quiet hits, angular errors, uncertainty, subgroups and resources.
   No dropping a rival or replacing the candidate. The generated counts
   are necessary, never sufficient. No claim against the unrun U-Net
   controls, DeepLense or any other unmatched method.
4. A pass could support only blind localization on these new synthetic
   groups conditional on the fixed fits and calibration. Preserve the
   independent real-source gates, unseen rights-cleared image injections,
   and separate real-lens evidence. Keep v3 sealed.
