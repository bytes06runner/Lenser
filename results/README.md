# results/

Only scripts write here, through `lenser.results_io.write_results`, which stamps every
file with commit, entry-point script, seed, config (+ hash), dataset version and package
versions, and refuses to write from uncommitted code.

A results file can reach the paper only if `scripts/make_macros.py` accepts it: valid
provenance values, `git_dirty: false`, the file itself committed with no later edits, and
its provenance commit an ancestor of HEAD. A hand-written file that copies the format
still passes these checks if someone fakes every field and commits it; the defence then is
review (the audit re-runs the script and compares).

- `results/<phase>/...json`                    local runs
- `results/kaggle/<job>/<run_id>/results.json` pulled back from Kaggle (checkpoints not committed)
