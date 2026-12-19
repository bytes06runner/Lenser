"""Verify archived constrained optimizations in the original CPU environment."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--restore-from', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo/'kaggle/jobs/p6_stage2_render'))
    from job import link_cosmos
    if not link_cosmos(args.repo, args.restore_from):
        sys.exit('missing COSMOS dataset')
    result = Path('results/p6/s3_arc_dual_v1.json')
    dest = args.out/result.name
    if dest.exists() or (args.repo/result).exists():
        sys.exit('requires a fresh destination')
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               NUMBA_NUM_THREADS='1', MKL_NUM_THREADS='1')
    subprocess.run([sys.executable, '-u', 'scripts/s3_arc_dual.py'],
                   cwd=args.repo, env=env, check=True)
    shutil.copyfile(args.repo/result, dest)


if __name__ == '__main__':
    main()
