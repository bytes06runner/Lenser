"""Independently check D-386 full block fingerprints and D-387 exterior metadata."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_design as Y

D, X = Y.D, Y.X


def check(item):
    (job,row), old, info = item
    task, site, records = job[0][0]
    image = D.scene(task)[0]
    if row['digest'] != task[4]:
        raise ValueError('exposure mismatch')
    _, peak,e,h,var,prior,source,_,cov,_,_ = X.H.E.exterior(image,site,records)
    if peak != info['peak'] or Y.A.digest(var[e]) != info['variance']:
        raise ValueError('changed exterior input')
    _, meta = X.recover(source,prior,e,h,image.ravel(),var,cov)
    for actual,saved in zip(meta['components'],old['components'],strict=True):
        if any(actual[k]!=saved[k] for k in ('block','digest')):
            raise ValueError('changed D-386 matrix')
    return len(meta['components'])


def main():
    cfg, jobs, seed = Y.inputs()
    data = D.read_results(Y.PATH)
    if not data['results']['complete'] or D.B.D.archive(data,Y.__file__,seed)!=cfg:
        raise ValueError('invalid archive')
    tasks = []
    for ((pair,_),parent),row in zip(jobs,data['results']['rows'],strict=True):
        if parent['digests']!=row['digests']:
            raise ValueError('pair mismatch')
        tasks.extend(zip(pair,parent['records'][0]['blocks'],row['records'][0]['fits'],strict=True))
    with ProcessPoolExecutor(4, initializer=X.H.E.R.setup, initargs=(cfg,)) as pool:
        counts = list(pool.map(check,tasks))
    print(f"Recomputed {sum(counts)} matching D-386 covariance block digests "
          f"from {len(tasks)} exterior fits. All peak and variance checks passed.")


if __name__ == '__main__':
    main()
