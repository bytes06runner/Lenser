# D-457 · Plan for an advantage that survives fair alarm thresholds

**Next permitted work is mathematical planning.** No access to prior
scores for design, new field survey, acquisition, assignment, training,
threshold tuning, sealed run or submission. Keep the [D-455 evidence
stop](P6_field_spectral_overlap.md#evidence-required-to-reopen).

## Decision for the research programme

The main question is whether a learned or physics-based correction
can improve blind small-halo location on unfamiliar complex galaxies
at a controlled cost in false alarms. The [previous audit](P6_D452_scope.md)
does not answer this. A paper targeting a machine learning audience
should show a transferable improvement and explain when it works.

| Milestone | Test and action |
|---|---|
| Design first | Price robustness to calibration as described below. Report both setup cost and uncertainty. Do not adopt the smallest [D-456 example](../generated/P6_comparison_budget.md) just because it fits an optimistic ceiling. |
| Independent evidence | Require the blind component record in [D-456](P6_comparison_budget.md), validated signed position errors, rights and no prior use. Carry unresolved neighbours together. A fresh release must meet the same standard. No crosswalk without evidence review and approval. |
| Prospective allocation | Freeze the population, group assumptions, all roles, attrition, minimum effects, uncertainty and multiplicity before assignment. Require independent training, model choice and calibration data in addition to geometry and evaluation. Preserve surplus and the single-use evaluation. Reconcile all [D-453 requirements](P6_D453_comparison.md). |
| Identify the mechanism | On qualified geometry groups only, compare supplied smooth rays with fitted rays on identical reciprocal strips. No hidden pixels enter the fit. If the registered geometry gain passes, test a constrained exterior lens correction. Otherwise investigate source brightness prediction. Check covariance only after the mean. |
| Improve the responsible component | Compare each change with its off control on separate development material. Reject a lower background error that also suppresses signed injected response. Verify fixed-filter response and independent refit lift. Lock all choices before evaluation. |
| Test for an actual win | Compare with unchanged Native on nearest wins and with both spatial rivals on unconditional alarm-plus-location. Include both smooth alarms and halos missed outright. Require lower bounds, useful effects, safe transfer, coverage and failure limits. Report every attempt and retire the cohort. |
| Separate classifier test | The [DeepLense comparison inventory](P6_D453_comparison.md#whole-image-classification) needs matched data, labels and selection rules. Preserve the Stage 3 classifier criteria. A position win cannot establish an overall classifier win. |

## Build sheet for the next account

**Can a fair comparison still detect a useful advantage?** The strict
cutoff in [D-456](P6_comparison_budget.md) might suppress genuine hits.
Derive a score-independent power sensitivity analysis before seeking
a larger sample. Use symbolic contrasts or generated design curves
with explicit assumptions only. Do not estimate a model gain from
the retired galaxies.

- Write the ideal paired population gap as Δ. For each model bound
  how many correct hits could move when the smooth cutoff varies
  across its allowed interval. Charge the candidate's lost hits and
  the rival's extra hits to a combined penalty b. With frozen cutoffs,
  the adverse endpoint has mean at least Δ−b. For ties or gaps in
  smooth-score support a small smooth probability interval need not
  imply a small penalty. Show a counterexample. Without a justified
  sensitivity envelope leave b unknown.
- For the adverse endpoint in [−1,1], if the required empirical cutoff
  is T and Δ−b exceeds T, a conditional failure bound is
  `exp(−e (Δ−b−T)²/2)`. Derive supported effects versus e and b.
  If the gap is insufficient, mark the guarantee uninformative.
  T must include the effect rule and confidence deduction. Treat
  the original Native nearest test, geometry and the spatial rivals
  separately. Account for calibration and any failure of the sensitivity
  envelope when removing the conditioning. Do not interpret confidence
  as power. Include all required pass events in any joint guarantee.
- Compare additional controls with additional evaluation groups using
  only externally supportable assumptions. Require explicit information
  on both tails, shared field errors and sharp jumps in localized
  recovery. Independently verify any optimization by enumeration on
  small problems. Publish an assumption ledger and the cost of an
  inconclusive result. A planning calculation does not release data.

## Physics to test only after qualification

[Angular complexity in strong lenses](https://arxiv.org/abs/2310.10714)
motivates matched smooth lenses with and without low-order departures
from an ellipse. These can resemble a halo. Track where sensitivity
disappears as well as where the threshold improves. A recent
[differentiable simulator study](https://arxiv.org/abs/2608.18224) examines
degeneracies of unresolved populations. For an individual halo, measure
how much of its predicted image perturbation lies along the directions
the nuisance fit can change. Compare this local prediction with actual
finite injections after refitting. Its agreement is a diagnostic only.

If source prediction is implicated, prioritize consistency of light
reconstructed from different arcs before changing network capacity.
A [polar representation study](https://arxiv.org/abs/2607.02663) motivates
a later representation control. A mass-regression gain does not establish
position recovery. Match interpolation, angular sampling, compute and
centre errors against a Cartesian control. Avoid extra variants without
disjoint selection resources.

## Venue decision

The [ICML 2027 schedule](https://icml.cc/Conferences/2027/Dates)
lists the abstract on 14 January and full paper on 22 January 2027
Anywhere on Earth. Follow the [call](https://icml.cc/Conferences/2027/CallForPapers)
and the [prior owner decision gate](P6_D453_plan.md#venue-decision--checked-27-december-2026).
Do not target this cycle for a superior-model claim on current evidence.
There is no defensible completion date for the missing reference data.

Plan for NeurIPS 2027 conditionally. The [official future meetings
list](https://neurips.cc/Conferences/FutureMeetings) does not establish a
paper deadline. Recheck the call, track, authorship, disclosure and
overlap policies before owner review. No simultaneous overlapping
submissions. No outreach or submission here.
