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
    import shutil
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               NUMBA_NUM_THREADS='1', MKL_NUM_THREADS='1')
    cache = args.out/'partial_cache'
    for part in range(4):
        name = f's3_arc_partial_v1_part{part}.json'
        if (args.out/name).exists():
            sys.exit('refusing to overwrite '+name)
        result = subprocess.run([sys.executable, 'scripts/s3_arc_partial.py', str(part),
                                 '--checkpoints', str(cache)], cwd=args.repo, env=env)
        if result.returncode:
            # Keep successful checkpoints in the private output even on a failed part.
            # The report requires every full part, never this marker.
            (args.out/'INCOMPLETE.txt').write_text(f'part {part} exited {result.returncode}')
            print('INCOMPLETE',part,flush=True)
            sys.exit(0)
        shutil.copy2(args.repo/'results/p6'/name, args.out/name)
