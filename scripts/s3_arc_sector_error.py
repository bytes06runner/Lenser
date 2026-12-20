"""D-327. Development-only cross-sector bias prediction."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fixed as D
from lenser import arc_sector_error as S

PATH = ROOT/'results/p6/s3_arc_sector_error_v1.json'


def inputs():
    plan,jobs,seed = D.inputs()
    del plan['relax']
    plan['transfer'] = dict(prior='unit around self',basis='source grid low and high',
                            folds='diagonal quarter turns',metrics=['observed','conditional','smooth'])
    return plan,jobs,seed


def setup(plan):
    D.B.setup(plan['meta'])


def measure(job):
    task,ref = job
    image,cols,_ = D.scene(task)
    recs = []
    cfg = D.B.settings
    for p,old in zip(task[-1],ref['records'],strict=True):
        try:
            z = S.evaluate(D.B.S.model,image,cols[:,1:3],D.B.grid[p],cfg['widths'],cfg['axes'])
            if z['available']!=len(old['masks'][0]):
                raise ValueError('wrong exterior size')
            recs.append(dict(site=p,**z))
        except Exception as exc:
            recs.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=recs)


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,setup)
