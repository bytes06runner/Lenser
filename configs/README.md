# configs/

One YAML file per run (training, evaluation, data generation). A script reads its
config, and the full config plus its SHA-256 goes into the results file's provenance
(`lenser.provenance.collect`). Never change a config that a committed result used:
copy it to a new name instead, so old results stay reproducible.

P0 has no run configs yet; the first ones arrive in P2/P3.
