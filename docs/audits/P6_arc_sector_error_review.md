# Review of cross-sector error prediction

[Method](../research/P6_arc_sector_error.md) · [D-327](../generated/P6_arc_sector_error.md) · [D-328](../generated/P6_arc_sector_pairs.md)

- The design review called for simultaneous masking with optical
  guards and a check on injected signal. The algebra review flagged
  the dependence of the smooth diagnostic on noisy training data.
  Tests compare the regularized solver with augmented least squares,
  blank the validation data, and perturb the input under a fixed fit.
- Separate archive recounts checked the baseline and restored
  comparisons. The paired review confirmed the validation indices,
  shared reference residuals and lens-bound counts. Count the shared
  fit once per site and exposure, the restored fits once per pair.
- One recount weighted windows by pixel count. Recomputing both ways
  from the saved control errors explains the discrepancy for the
  middle galaxy in stream A of D-327. Pixel weighting changes that
  observed loss into a win. The preselected equal-window rule stands.
  Neither weighting changes the decision or the restored win counts.
- Restoring exterior information reduces the frequency of fits at
  parameter limits. The raw error often falls even without learning.
  Compare the learned adjustment with both references on the same fit.
  It still loses in both streams of the middle galaxy. In the last
  galaxy's stream B the paired projection nearly vanishes despite a
  positive frozen response. The archive does not isolate the cause.
- Both archives are complete with clean producer provenance. The
  reporting setup error was fixed at `33afbe8` without changing results.
  The reviews checked code and archives, with no independent sky sample.
  Keep the baseline and holdout intact.
