# D-407 · Do misleading peaks persist after independent exterior refits?

## Plan before any new draws

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) describe how
measurement realizations change fitted lens parameters. A change in
the mass model can alter candidate selection in [Hubble lens searches](https://arxiv.org/abs/2209.10566).
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) found a candidate
sensitive to the representation of the lensed source. Those studies
motivate refitting both the galaxy and the lens. They do not calibrate
our finite templates, position grid or alarm threshold.

[D-371](P6_arc_directional_risk.md) used the original opposite draw.
[D-403](P6_arc_shared_residual.md) showed shared errors under fixed
weights. [D-406](P6_arc_shared_repeat.md) varied only direct held noise.
Now keep held light clean and vary the visible counts entering the fits.

The parent roster comes from the D-307 development disks and D-404
archive. Use each original image identity once per noise draw. Reuse
the same underlying shot and sky deviates for paired control and
injection, and across disks on the same image. Their absolute noise
can differ because shot variance depends on the image. Never seed on
class or candidate. Audit configs, split registry and observation
callers. The original D-371 draws append stream offsets to the parent
identity. D-406 draws projected noise. Reserve a distinct entropy
and key layout for development only in the [noise registry](../../configs/p6_s3_arc_exterior_repeat_v1.yaml).
Draw independent standard Gaussian shot and sky arrays across the
whole frame before cropping and masking. Only exterior counts enter the solver.
Verify compact inputs under poisoning and archive key and vector hashes.

O denotes the original exposure pair. A and B are independent new
pairs. Fit every exposure from scratch with the D-402 routine, fixed
optics, masks, geometry family, prior and finite trial grid. Verify
the original masks, digests, paired light, fits and D-404 endpoints.
Do not tune, replace or omit a failed exposure. Abort on failed checks.
Run sequential short local batches by alternating matched disks in
parent order, four workers, one thread each, sleep inhibition, roughly
three minutes per batch based on D-406 work. No training or GPU needed.

## Measures

For both Native and Cubic, cross each positive prediction set P
with each full filter set F. Pair exposure indices in fixed order.
A filter includes the fitted finite pattern, transfer and covariance.
Project clean held light minus µ_P using the filter from F. Normalize
after averaging the numerators and energies as in D-404. Independently
check the direct and whitened solves, fit reversal and term closure.
Archive the held smooth residual and injected signal separately.
Require agreement of OO with D-404 after removing direct held noise.

Primary comparison is AA versus BB, including every control and
injection. Record pure positive leader persistence, lost or newly
positive peaks, exact location changes, signed order concordance and
both winner sets. Count tied leaders separately from unique matches.
Contrast each fresh run against OO. Check both frozen filters with
new predictions and frozen predictions with new filters. Use D-404
all-pair signed RMS decomposition for O to A, O to B and A to B.
Report per-disk results, equal-galaxy aggregation and omission checks.
Changing F changes the entire fitted filter, not just covariance.

For controls follow each original positive OO peak. For injections
use the nearest grid trial only after projection. Compare signed
positivity, gap to the original competitor and the strongest other
point, unique positive nearest wins, paired changes, and the direct
versus refit split. Separate nearby from all injections. On injections
also compare the fixed OO filters across fresh predictions so the
direct signal term must remain identical. No probability or independent
galaxy claims. These positions were selected previously. Keep the
localization holdout sealed and the original detector unchanged.
