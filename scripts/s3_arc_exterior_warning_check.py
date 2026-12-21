"""D-402 audit. Poison the input images and replay the full prediction path."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_exterior_warning_report as V

E, R, W = V.E, V.R, V.W


def check_profile(cells,original):
    actual,expected = [R.F.measured(x) for x in (cells,original)]
    np.testing.assert_allclose(actual,expected,rtol=1.e-7,atol=1.e-7)
    if W.peaks(actual,range(len(actual)))!=W.peaks(expected,range(len(expected))):
        raise ValueError('changed joint winners or ties')
    if V.positive_peaks(actual)!=V.positive_peaks(expected):
        raise ValueError('changed positive maximum')
    return len(actual)


def verify(item):
    job,expected = item
    ((pair,_),parent) = job
    site = pair[0][0][0][0][1]
    cfg = E.D.B.settings
    e,_,_ = E.arc_sector_error.layout(E.D.B.S.model,E.D.B.grid[site],cfg['widths'],cfg['axes'])
    scene,project = E.D.scene,E.A.project
    measured = []
    def poisoned(task):
        image,cols,parts = scene(task)
        # Leave the separate reference columns intact for post-prediction checks.
        return np.where(e.reshape(image.shape),image,np.nan),cols,parts
    def capture(*args):
        result = project(*args)
        measured.append(result[0])
        return result
    with patch.object(E.D,'scene',poisoned),patch.object(E.A,'project',capture):
        row = E.measure(job)
    if row!=expected:
        raise ValueError('different predictions after masking')
    if len(measured)!=2*len(E.C.ARMS):
        raise ValueError('incomplete replay')
    for i,a in enumerate(E.C.ARMS):
        check_profile(measured[i::len(E.C.ARMS)],parent['records'][0]['scores'][a])
    return site


def run():
    cfg,jobs,seed = E.inputs()
    archive = R.X.S.pinned(E,V.PIN,seed)
    if E.D.B.D.archive(E.D.read_results(E.PATH),E.__file__,seed)!=cfg:
        raise ValueError('changed experiment')
    with ProcessPoolExecutor(4,initializer=E.A.H.E.R.setup,initargs=(cfg,)) as pool:
        checked = list(pool.map(verify,zip(jobs,archive,strict=True)))
    print(f'Full masked replays identical on {len(checked)} scenes. '
          f'Combined scores and winner sets checked on {len(checked)*len(E.C.ARMS)} maps.')


if __name__=='__main__':
    run()
