"""P6 fix 3 training job (realism augmentation, configs/p6_fix3_aug_v1.yaml, D-120). Runs from the pinned checkout.

Local test (tiny configs only): see tests/test_p6_fix3.py; the full config is a Kaggle GPU run.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from p3_job_common import main  # noqa: E402

CONFIGS = ["configs/p6_fix3_aug_v1.yaml"]

if __name__ == "__main__":
    sys.exit(main(CONFIGS, Path(__file__)))
