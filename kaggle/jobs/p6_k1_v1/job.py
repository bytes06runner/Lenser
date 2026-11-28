"""Stage 2 GPU training job (k1; D-140). Runs from the pinned checkout, only after the prereg-v2 tag (the launcher
checks). Same body as the stage-1 training jobs (kaggle/jobs/p3_job_common.py, lenser.baselines.run_job)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from p3_job_common import main  # noqa: E402

CONFIGS = ["configs/p6_k1_F1_v1.yaml", "configs/p6_k1_F2_v1.yaml", "configs/p6_k1_F3_v1.yaml", "configs/p6_k1_F4_v1.yaml", "configs/p6_k1_R4a_v1.yaml"]

if __name__ == "__main__":
    sys.exit(main(CONFIGS, Path(__file__)))
