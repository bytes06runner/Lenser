# D-407 · Independent checks

- A static review of 7ec0f1d checked exterior masks, input isolation,
  draw assignment, control matching, means, covariance projections,
  direct versus whitened calculations, exposure reversal and original
  endpoint agreement. It flagged inherited configuration fields.
  Treat draws, stream and earlier factor labels as ancestor metadata.
  Use the dedicated [registry](../../configs/p6_s3_arc_exterior_repeat_v1.yaml)
  and the recorded stream keys for this experiment.
- The report checks the shard pins, parent roster and geometry,
  regenerates the normal arrays from each key, rejects collisions
  and compares frame hashes across sites. A negative test corrupts
  a recorded hash. These checks supplement the producer's local tests.
- A separate reviewer used the raw JSON, independent array arithmetic
  and no project imports. All trial values and report rows matched,
  including rivals, direction, omitted galaxies and term separation.
  The [matched versus crossed result](../generated/P6_arc_exterior_repeat.md)
  was reproduced. This was an independent analysis of stored fits.
  The reviewer did not rerun the lens optimizer.
- A larger aggregate filter effect can coexist with a stronger
  prediction effect at an individual site. The nearby sample shares
  galaxies, and a positive order statistic need not indicate a stable
  maximum. No independent search, detection threshold or holdout
  evaluation was performed.
