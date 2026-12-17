"""Run the COSMOS low-mass development comparison on a private CPU worker."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--restore-from', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo/'kaggle/jobs/p6_stage2_render'))
    from job import link_cosmos
    if not link_cosmos(args.repo, args.restore_from):
        sys.exit('missing COSMOS dataset')
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               NUMBA_NUM_THREADS='1', MKL_NUM_THREADS='1')
    subprocess.run([sys.executable, 'scripts/s3_positive.py',
                    str(args.out/'s3_positive_v1.json'), '--workers', '3'],
                   cwd=args.repo, env=env, check=True)
