"""lenser: calibration and abstention stress test for dark-matter substructure classifiers.

P0 contains only the project's "discipline" utilities:

- provenance   : the stamp (commit, seed, config, versions) every results file must carry
- results_io   : the only sanctioned way to write a results JSON
- hashing      : content hashes and train/val/test overlap checks (leakage guard)
- seal         : refuses evaluation on sealed test sets unless models are frozen and tagged
- checkpoint   : resumable chunked work for long Kaggle jobs

Science code (simulation, models, metrics) arrives in later phases.
"""

__version__ = "0.0.1"
