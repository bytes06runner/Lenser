"""D-261. Vary parent mass on the same images without changing the search."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import sys

import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_background as A
from lenser import provenance
from lenser.halo_scan import halo
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

R,D,S = A.R,A.D,A.D.S
PATH = ROOT/'results/p6/s3_arc_mass_v1.json'


def plan():
    return dict(**A.plan(),fractions=[.5,.25],fit=file_sha256(A.PATH))


def profile(cosmo,original,mass,c):
    tau = original['r_trunc']/original['Rs']
    pars = halo(cosmo,mass,c,tau)
    _,_,recovered,_,actual = cosmo.nfw_angle2physical(pars['Rs'],pars['alpha_Rs'])
    np.testing.assert_allclose([actual/mass,recovered/c],[1.,1.],rtol=1.e-3)
    return pars


def measure(task):
    row,fractions = task
    data = []
    D.W.D.B.P.V.verify_scene(row,data)
    cfg = S.cfg
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    params = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL','TNFW']
    x,y = row['positions'][0]
    def render(p):
        light = S.sim.render(names,params+[dict(p,center_x=x,center_y=y)],parts.src_list,
                             parts.src_kw,parts.exp_time)
        return S.observe(light,S.sim.s.background_rms*parts.exp_time,seed,cfg['noise_stream']+1)
    original = row['angular'][0]
    np.testing.assert_array_equal(render(original),data[1][1])
    result = []
    for scale in fractions:
        pars = profile(S.S.cosmo,original,cfg['masses'][0]*scale,row['concentration'])
        image = render(pars)
        result.append(dict(angular=pars,image=hashlib.sha256(image.tobytes()).hexdigest(),
                           fit=D.arc_null.measure(S.model,image)))
    return dict(galaxy=row['galaxy'],parent=row['images'][1],trials=result)


def main():
    meta = plan()
    cfg = meta['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-259 same-scene mass transfer',entry_point=__file__,repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if p['git_dirty'] or PATH.exists():
        raise ValueError('requires clean code and fresh path')
    parents = R.replay()[-1]
    rows = []
    with ProcessPoolExecutor(4,initializer=S.setup,initargs=(cfg,)) as pool:
        for row in pool.map(measure,[(r,meta['fractions']) for r in parents]):
            rows.append(row)
            if len(rows)%4==0:
                print(len(rows),'/',len(parents),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or meta!=plan():
        raise ValueError('changed inputs')
    write_results(PATH,results=dict(rows=rows),provenance=p)


if __name__=='__main__':
    main()
