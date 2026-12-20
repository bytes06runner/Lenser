"""D-357. Test true physical responses on fixed D-338 targets, development only."""
import sys
from pathlib import Path

import numpy as np
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_response as R
from lenser import arc_scale
from lenser.positive_refit import _sample

D,L,F = R.D,R.L,R.F
PATH = ROOT/'results/p6/s3_arc_oracle_grid_v1.json'
ARMS = ('native','padded','fit_scan','fit_profile','true_scan','true_profile')


def inputs():
    plan,jobs,seed = R.inputs()
    doc = D.read_results(R.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,R.__file__,seed)!=plan:
        raise ValueError('wrong response archive')
    plan.update(response_sha256=D.file_sha256(R.PATH),banks=list(ARMS),extra='last column supplied center')
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def banks(m,x,peak,parts,grid,row,base):
    meta = D.B.settings['meta']['base']
    yield 'native',F.bank(m,x,peak,grid,meta)
    scan = meta['config']['scan']
    profile = arc_scale.halo(D.B.S.S.cosmo,scan['mass']*meta['fraction'],
                             scan['concentration'],scan['truncation'])
    uv,counts,_ = L.rays(parts,m,x)
    np.testing.assert_allclose(counts,base,rtol=1e-7,atol=1e-6)
    light = LightModel(parts.src_list)
    f = L.O.padded
    lens = arc_scale.TNFW()
    def continuous(u,v):
        return light.surface_brightness(u+x[0],v+x[1],parts.src_kw)*D.B.S.sim.s.pix_scale**2*parts.exp_time
    def fitted(u,v):
        return peak*_sample(u,v,m.n,m.step,x[13:],x[13:],False)
    def field(u,v,kw):
        return lens.derivatives(f.x,f.y,center_x=u,center_y=v,**kw)
    for name,key,sample,kw in [('padded','fitted',fitted,profile),
                               ('fit_scan','fitted',continuous,profile),
                               ('fit_profile','fitted',continuous,row['angular'][0]),
                               ('true_scan','translated',continuous,profile),
                               ('true_profile','translated',continuous,row['angular'][0])]:
        u,v = uv[key]
        before = sample(u,v)
        out = []
        for a,b in grid:
            dx,dy = field(a,b,kw)
            out.append(L.blur@(sample(u-dx,v-dy)-before))
        yield name,np.column_stack(out)


def score(parts,templates):
    energy = (templates*templates).sum(0)
    terms = parts.T@templates
    signal = parts[:,1]
    power = signal@signal
    mismatch = ((templates-signal[:,None])**2).sum(0)
    np.testing.assert_allclose(terms[1]-.5*energy,.5*(power-mismatch),atol=1e-9)
    return dict(terms=terms.tolist(),energy=energy.tolist(),power=float(power))


def measure(item):
    (task,site,records,index),prior = item
    z, = prior['records']
    key = (task[1]['galaxy'],task[3],task[4],site,index)
    if key!=(prior['galaxy'],prior['stream'],prior['digest'],z['site'],z['index']):
        raise ValueError('wrong site')
    image,cols,parts = D.scene(task)
    x,peak,keep,held,masks,cov,ops,_ = R.system(image,site,records)
    target = masks['none']
    metric = cov[np.ix_(target,target)]
    def project(v):
        return F.S.white(metric,v[held][target]-ops['joint'][target]@v[keep])
    fine = records[-1]
    grid = np.vstack([fine['grid'],task[1]['position']])
    data = project(cols[:,1:])
    out = {}
    for name,v in banks(D.B.S.model,x,peak,parts,grid,task[1],cols[:,1]):
        if name=='true_profile':
            np.testing.assert_allclose(v[:,-1],cols[:,2],atol=1e-6,rtol=1e-7)
        out[name] = score(data,project(v))
    native = out['native']
    D.B.D.check(dict(terms=[v[:-1] for v in native['terms']],energy=native['energy'][:-1],
                     power=native['power']),fine['diagnostics']['none'])
    ref = z['arms']['none']['joint']
    for name,template in [('native','center'),('fit_profile','fit_true'),('true_profile','true_true')]:
        k = R.LABELS.index(template)
        np.testing.assert_allclose([out[name]['energy'][-1],out[name]['terms'][1][-1]],
                                   [ref['energy'][k],ref['signal'][k]],rtol=1e-7,atol=1e-7)
    return dict(galaxy=key[0],stream=key[1],digest=key[2],records=[
        dict(site=site,index=index,distances=np.linalg.norm(grid[:-1]-grid[-1],axis=1).tolist(),arms=out)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.setup)
