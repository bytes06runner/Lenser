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
