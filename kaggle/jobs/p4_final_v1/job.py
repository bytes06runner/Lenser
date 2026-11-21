"""P4 final-model training job (pre-registration §2, D-076, D-081). Runs from the pinned checkout.

The run is split across Kaggle sessions: each session's launcher passes --only with its chunk ids; the assembly
session passes --only "" and restores every chunk. Local test (tiny configs only):
  .venv/bin/python kaggle/jobs/p4_final_v1/job.py --out /tmp/p4_final --only resnet18__s0 --allow-dirty
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from p3_job_common import main  # noqa: E402

CONFIGS = ["configs/p4_final_models_v1.yaml"]

if __name__ == "__main__":
    sys.exit(main(CONFIGS, Path(__file__)))
