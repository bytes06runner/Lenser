# results/

Only scripts write here, through `lenser.results_io.write_results`, which stamps
every file with commit, seed, config, dataset version and package versions.
Hand-written JSON fails validation and cannot reach the paper.

- `results/<phase>/...json`                  local runs
- `results/kaggle/<job>/<run_id>/results.json` pulled back from Kaggle (checkpoints not committed)
