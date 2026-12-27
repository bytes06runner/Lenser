# D-447 · Can neighbour distances bypass absolute position uncertainty?

**A common translation cancels from the pair vector.** A common rigid
rotation also preserves its length, though it can change its direction. The reviewed evidence still
leaves the differential error uncalibrated in both fields. This is an
analytical check. No catalogue matching or halo scoring was performed.

## What the observations establish

The relevant pairs are a candidate and every potential neighbour in the
same field, including faint rejected rows and links through other rows.
The target is the distance between consistently defined components of
the combined near-infrared detection image. A split or merged source
can invalidate that correspondence before any positional calculation.

| Evidence | Relevance to the pair |
|---|---|
| [Skelton et al., image alignment](https://arxiv.org/html/1403.3689#S2.SS1.SSS3) | AEGIS used ACS F814W as an alignment reference and UDS used WFC3 F160W. The uncertainty quoted for extended objects comes from position differences for objects used in alignment. We need separate validation of pairs from the final detection stack. |
| [Koekemoer et al., relative alignment](https://arxiv.org/html/1105.3754#S5.SS3) and [Stefanon et al., EGS astrometry](https://arxiv.org/html/1703.05768#S3) | The former explicitly distinguishes image shifts from individual positions. The latter shows offsets varying across EGS. A tile-averaged offset cannot bound the steepest local change. |
| [Galametz et al., UDS extraction comparison](https://arxiv.org/html/1305.1823#S3.F4) | The same clumps can appear as separate detections or one object. This demonstrates a possible failure mechanism. It gives no error rate for the Lenser sample. |
| [SExtractor position uncertainties](https://sextractor.readthedocs.io/en/latest/Position.html) | The photon calculation leaves out detection bias, neighbouring light and pixel correlations. It supplies no hard upper bound for this purpose. |

The [stored positions](../generated/P6_field_positions.md) can agree
through formatting alone. The [later visits](../generated/P6_field_transfer.md)
supply coverage information. Neither supplies validated differences for
these pairs. The [reference review](P6_field_references.md) also
found no demonstrated equivalent external centroid.

## Conditional calculation

Use common tangent-plane coordinates with the same angular units.
For component i write the measured position as
$y_i=x_i+t+f(x_i)+e_i$. A common translation t leaves the vector
$y_i-y_j$ unchanged. Different frames require a bound on differential
registration. Include projection error when converting to sky distances.

Let s be the length of the true pair vector and q the measured length.
Suppose the differential distortion obeys
$\|f(x_i)-f(x_j)\|\le Ls$ and all remaining differential errors
together have norm at most b. The reverse triangle inequality gives
$|q-s|\le Ls+b$. With nonnegative limits, the feasible range is

$$
\max(0,(q-b)/(1+L))\le s\le (q+b)/(1-L)\qquad (L<1).
$$

For $L\ge1$ the lower bound still holds and the upper bound is
unbounded under these assumptions. Collinear vectors realize any
allowed length for a single pair by splitting the discrepancy between
distortion and the residual budget. This says nothing about jointly
attaining endpoints for many pairs. Even an identical stretch in every
visit changes a distance while producing zero repeat disagreement.

For a pre-existing proximity limit h, exclusion by distance alone
would require $q>(1+L)h+b$. Equality leaves contact possible. This
form gives a requirement for validation over *all* pairs that could be
close, including objects measured too far apart to enter a naive search.
No h, L or b has been chosen. A missing limit cannot be set to zero.
The [exact arithmetic helper](../../src/lenser/pair_separation.py) and
[forward checks](../../tests/test_s3_field_relative.py) are separate
from matching and accept no catalogue inputs.

## Why a scatter estimate cannot supply the limit

For position error vectors with covariance blocks C, the difference
has covariance $C_{ii}+C_{jj}-C_{ij}-C_{ji}$, by linear
[uncertainty propagation](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty).
If E and R are the catalogue and reference pair errors for the same
components, then the measured vector contrast D equals E minus R.
Write S for the root mean squared norm after centring, using the same
population and weights. If $S(R)\le r$, the triangle inequality
applied to $E=D+R$ and to $D=E-R$ gives

$$
\max(0,S(D)-r)\le S(E)\le S(D)+r.
$$

This needs no independence. Aligned or opposed centred errors attain
the extremes, including cancellation when r permits. Centring hides
constant bias. An average permits rare large errors. Even exact
population scatter cannot guarantee an individual error limit.

## Decision

Keep [D-437](P6_D437_plan.md) unchanged. Its quadrature screen has no
established simultaneous coverage here. All proposed pair decisions
remain unresolved. Require field-specific evidence for the actual
estimator on reserved extended sources, including differential bias,
crowding, wrong components and missed neighbours. For a probabilistic
route we propose a predeclared simultaneous error budget and validation
of the full search, including selection and shared pointings. A hard
bound would need independent justification of its support. Neither
route bypasses footprint checks, ambiguous-blend quarantine, transitive
grouping or [the calibration requirements](P6_D446_plan.md).
