"""P3 job: p3_baselines_kaggle_v2. Runs from the pinned checkout. Local test (tiny configs only):
  .venv/bin/python kaggle/jobs/p3_baselines_kaggle_v2/job.py --out /tmp/p3_baselines_kaggle_v2 --allow-dirty
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from p3_job_common import main  # noqa: E402

CONFIGS = ["configs/p3_baselines_kaggle_v2.yaml"]

if __name__ == "__main__":
    sys.exit(main(CONFIGS, Path(__file__)))
