"""D-355. Change the finite template only, over every D-338 target and trial."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_response as R
from lenser import arc_scale, arc_spline

D,F = R.D,R.F
PATH = ROOT/'results/p6/s3_arc_spline_v1.json'
ARMS = ('original','linear','cubic')


def inputs():
    plan,pairs,seed = R.M.inputs()
    jobs = []
    for pair in pairs:
        for task,ref,old,trace,fine,_ in (pair[0],pair[1]):
            for site,*records in zip(task[-1],*(r['records'] for r in (ref,old,trace,fine)),strict=True):
                if any(r.get('site',site)!=site for r in records):
                    raise ValueError('changed disk')
                jobs.append((task,site,records))
    plan.update(templates=list(ARMS),mask='none',fit='positive exterior, original gradient and grid')
    return plan,jobs,seed


def compare(image,site,records):
    x,peak,keep,held,masks,cov,ops,var = R.system(image,site,records)
    target = masks['none']
    m = D.B.S.model
    meta = D.B.settings['meta']['base']
    cfg = meta['config']
    scan = cfg['scan']
    fine = records[-1]
    grid = np.array(fine['grid'])
    np.testing.assert_allclose(grid,D.B.grid[site]+F.offsets(fine['step'],cfg['localization']))
    kw = arc_scale.halo(D.B.S.S.cosmo,scan['mass']*meta['fraction'],scan['concentration'],scan['truncation'])
    lens = arc_scale.TNFW()
    fields = [lens.derivatives(m.f.x,m.f.y,center_x=u,center_y=v,**kw) for u,v in grid]
    g = R.L.gradient(m.n,m.cfg['smooth_width'])
    y = image.ravel()
    cov = cov[np.ix_(target,target)]
    def residual(z):
        return F.S.white(cov,z[held][target]-ops['joint'][target]@z[keep])
    r = residual(y)
    banks = {'original':D.P.C.templates(m,x,peak,fields)}
    fits = {}
    for k,order in [('linear',1),('cubic',3)]:
        banks[k],fits[k] = arc_spline.templates(m,x,peak,keep,y,var,fields,g,order)
    maps = {}
    for k,bank in banks.items():
        t = residual(bank)
        energy = (t*t).sum(0)
        scores = r@t-.5*energy
        maps[k] = dict(scores=scores.tolist(),energy=energy.tolist())
        banks[k] = t
    np.testing.assert_allclose(maps['original']['scores'],fine['arms']['none']['scores'],
                               rtol=1e-7,atol=1e-7)
    def diagnose(cols):
        d = residual(cols[:,1:])
        for k,t in banks.items():
            terms = d.T@t
            np.testing.assert_allclose(terms.sum(0)-.5*np.array(maps[k]['energy']),maps[k]['scores'],
                                       rtol=1e-7,atol=1e-7)
            maps[k]['terms'] = terms.tolist()
        power = float(d[:,1]@d[:,1])
        D.B.D.check(dict(terms=maps['original']['terms'],energy=maps['original']['energy'],power=power),
                    fine['diagnostics']['none'])
        return dict(site=site,fits=fits,maps=maps,power=power)
    return diagnose


def measure(job):
    task,site,records = job
    image,cols,_ = D.scene(task)
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],
                records=[compare(image,site,records)(cols)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.T.R.P.M.setup)
