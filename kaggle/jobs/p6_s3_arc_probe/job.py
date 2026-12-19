"""Run the COSMOS template sensitivity comparison on a private CPU worker."""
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
    result = subprocess.run([sys.executable,'scripts/s3_arc_probe.py','--out',str(args.out)],
                            cwd=args.repo,env=env)
    if result.returncode:
        (args.out/'INCOMPLETE.txt').write_text(f'probe exited {result.returncode}')
        print('INCOMPLETE',flush=True)
