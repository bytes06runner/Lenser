"""D-403. Recheck development exposure components independently of fitting."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_residual_report as R

S = R.S


def check():
    cfg, jobs, seed = S.inputs()
    rows = R.V.R.X.S.pinned(S, R.PIN, seed)
    if R.D.B.D.archive(R.D.read_results(S.PATH), S.__file__, seed) != cfg:
        raise ValueError('changed replay')
    S.A.H.E.R.setup(cfg)
    pairs = {}
    for (((pair, _), parent), _), row in zip(jobs, rows, strict=True):
        record, = row['records']
        key = (row['galaxy'], record['site'])
        scene = row['scene']
        if any(parent[k] != row[k] for k in ('galaxy', 'scene', 'digests')):
            raise ValueError('changed development pair')
        a, b = [S.D.scene(job[0][0][0])[1] for job, _ in pair]
        np.testing.assert_array_equal(a[:, 1:3], b[:, 1:3])
        if S.A.digest((a[:, 0]+b[:, 0])/2) != record['mean']:
            raise ValueError('changed measurement')
        if scene not in (0, 1) or scene in pairs.setdefault(key, {}):
            raise ValueError('invalid pair')
        if bool(np.any(a[:, 2])) != bool(scene):
            raise ValueError('unexpected injection')
        pairs[key][scene] = a[:, 1]
    for pair in pairs.values():
        np.testing.assert_array_equal(pair[0], pair[1])
    print(f'Exposure component checks passed for {len(rows)} scenes. '
          f'Smooth targets matched across {len(pairs)} control and injection pairs.')


if __name__ == '__main__':
    check()
