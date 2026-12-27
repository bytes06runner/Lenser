# D-445 · Which position errors are identifiable?

## Model

Follow the [design plan](P6_D445_plan.md). Consider one coordinate
of the same physical component in the same band at several epochs.
For a defined population and common sampling weights let the
measurement be the true position plus an offset and a random error.
Write the error covariance as C. After separately accounting for
bias, differences have variance

    D(i,j) = C(i,i) + C(j,j) − 2 C(i,j).

The unknowns are the diagonal entries followed by the free distinct
off-diagonal entries. Unlisted covariances are assumed zero. Use
all pairwise difference variances for exactly the same population.
Compute rank by exact rational elimination. A particular variance
is identifiable if appending its unit vector as a row leaves rank
unchanged. Otherwise two parameter vectors differing in the null
space give the same differences. Around a positive definite
covariance a sufficiently small perturbation stays admissible.

Compare uncorrelated, internal-pair correlation only, and unrestricted
errors. For the design with a later pair, also free its within-pair
covariance. This sensitivity check is motivated by the common
programme in [D-444](../generated/P6_field_transfer.md). It is
a mathematical possibility, not an observed correlation. Check
common shifts by mapping the covariance of a shared random offset
through the same operator.

[Malkin](https://arxiv.org/abs/1309.7129) discusses correlations
and systematic differences in astrometric catalogue comparisons.
[STScI](https://outerspace.stsci.edu/spaces/HSC/pages/421462929/HSCv4%2BAstrometry)
distinguishes alignment scatter from accuracy. Neither supplies a
numerical calibration for our sources. This exercise makes no
inference from the data beyond the earlier sampling design.

## Result and interpretation

The [rank table](../generated/P6_field_identifiability.md) describes
structural identification assuming the difference variances were
known exactly. It does not assume any have been measured. For
uncorrelated errors the combination D(E,L) + D(E,A) − D(L,A)
equals twice the early variance. A shared early–late covariance
changes this combination. With a separate later pair assumed
uncorrelated with everything else, use E,A,B instead to recover
the early variance, and similarly for L. The [review](../audits/P6_field_identifiability_review.md)
gives a counterexample when both pairs may share errors.

A fixed common sky-map bias disappears in every difference. A
random common displacement adds the same variance to every
entry of C and also disappears. More frames using the same
reference cannot reveal this term just by disagreeing less.
It may cancel for some relative positions. That cancellation
must be demonstrated for the intended frames and sources.

**UDS.** [D-444](../generated/P6_field_transfer.md) found only
one compatible later observation set on supported centres.
Allowing internal correlation removes individual identifiability
from the resulting design. Extra frames within that visit cannot
be counted as uncorrelated registrations without separate evidence.

**AEGIS.** Compatible later pairs make a richer design possible
on part of the field. Within-pair dependence in both programmes
is plausible. The restricted full-rank case relies on assumptions
the exposure inventory cannot test. Do not project those errors
onto UDS, crowded sources or the rest of AEGIS.

For a fixed linear estimator with weights w, its variance is
wᵀ C w. The original [3D-HST detection procedure](https://doi.org/10.1088/0067-0049/214/2/24)
combines multiple bands and extracts sources. Its position is
not established to be a linear average of the available epoch
positions. Even a full-rank per-coordinate model would not
validate a per-source uncertainty ellipse for that procedure.
Do not use a point-source precision or a difference variance
as an automatic matching radius.

## Reproduce

Run `.venv/bin/python scripts/s3_field_identifiability.py` at
`74fb905` in a clean separate checkout predating the result.
The calculation reads tracked records only. At current HEAD
compare `.venv/bin/python scripts/s3_field_identifiability_report.py | diff -u docs/generated/P6_field_identifiability.md -`.
See [requirements to reopen](P6_D446_plan.md). No new
measurements, assignments or selection changes.
