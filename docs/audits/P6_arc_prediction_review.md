# Shared-source development review

The reviewer checked the local equations independently, then evaluated
the saved quantities without importing the project scoring code. The
location development samples use observed COSMOS morphologies in
simulated lensing experiments. The phase audit and sealed test remain
separate.

| Check | Evidence | Finding |
|---|---|---|
| D-241 mask | `src/lenser/patch_prediction.py` and `src/lenser/arc_prediction.py` | PASS. Changing excluded pixels left predicted covariance and compensated template unchanged. Scoring necessarily reads the hidden light afterwards. |
| D-241 physical model | `tests/test_arc_prediction.py` | PASS. The exterior fit uses the original gradient penalty. Independent finite differences checked the lens derivatives. An augmented least-squares calculation confirmed that the absorbed halo component must be subtracted. |
| D-241 numerical replay | [Prediction table](../generated/P6_arc_prediction.md) | PASS. Reconstructed scores and losses from saved triangular factors, change vectors and pixels. Independent log determinants agree. Positive patch covariance does not by itself guarantee a well-conditioned exterior solve. |
| D-241 interpretation | [Methods](../research/P6_arc_prediction.md) | LIMITED. Sharing lowered predictive loss versus detector noise but splitting the orientation corrections lowered it further. Fitted brightness is common across methods. Overlap can saturate because even a small optical weight counts. Joint ranking was selected from several exploratory comparisons. |
| D-242 local objective | `tests/test_arc_search.py` | PASS. Direct augmented minimisation checks the signs and the prior on the adjusted galaxy. The starting fit is bounded. The local response permits infeasible values. |
| D-242 blinding | `scripts/s3_arc_search.py` | PASS. The scan gets one noisy image and the common model. Separate negative groups supply the maximum cutoffs. No injected coordinates enter the scan. |
| D-242 blind counts | [Search table](../generated/P6_arc_search.md) | PASS for numerical replay. The reviewer checked location-study exclusions, map identities, thresholds, negative companions, ranks and paired differences. The blind criterion failed. The earlier weighted scores were taken from archived maps. |
| D-243 independent repeat | [Targeted results](../generated/P6_arc_repeat.md) | PASS for numerical replay. Independent pixel and covariance reconstruction confirmed the loss comparisons and fit flags. Bootstrap comparisons excluded every copy of the same galaxy. The improvement criterion failed. |
| D-244 physical checks | [Feasibility](../generated/P6_arc_bounds.md) | FAIL for unconstrained local feasibility. Every joint alarm matched a blind winner. Both local hypotheses allowed negative brightness. The direct loss replay also uses normal equations and cannot rule out all numerical conditioning issues. |

Reproducing the original nonlinear fit from a fresh rendering required
the local COSMOS cache. All D-242 evaluation pairs were re-rendered
and hashed during D-243. The independent reviewer used the archived
pixel predictions and score maps for the reported numerical checks.
These are development results. No calibration or paper promotion.

The D-245 reviewer independently reconciled the original alarm selection,
objective values and [bounded scores](../generated/P6_arc_bounded.md).
The gap derivation holds in exact arithmetic. A deliberately ill-conditioned
fixture showed that forming the normal matrix can underestimate this gap
even with a small solve residual. The reported values are numerical
estimates. Recheck conditioning separately before relying on them.
