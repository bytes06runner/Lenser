"""D-434. Independently check native sampling alignment and the translation convention."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_correspondence as A


def check(m,source):
    parts,u,v,_ = A.reference(m,source)
    sim = A.D.B.S.sim
    lens = sim._lens_model(['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL'],None)
    pars = parts.lens_kw[:2]+A.D.B.S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    rx,ry = lens.ray_shooting(m.f.x,m.f.y,pars)
    x = np.zeros_like(m.lo)
    x[2] = 1.
    x[:2] = [m.step,-2*m.step]
    # Check translation columns against the fitted ray implementation.
    zeros = np.zeros_like(m.fields[0])
    p,q = m.rays(x,zeros)[:2]
    x[:2] = 0.
    p0,q0 = m.rays(x,zeros)[:2]
    np.testing.assert_allclose([p-p0,q-q0],np.broadcast_to([[-m.step],[2*m.step]],(2,len(u))),
                               rtol=0.,atol=1.e-12)
    np.testing.assert_allclose([u-m.step,v+2*m.step],[rx+p-p0,ry+q-q0],rtol=0.,atol=1.e-12)


if __name__=='__main__':
    seen = set()
    for part in range(A.R.yaml.safe_load(A.X.CONFIG.read_text())['shards']):
        cfg,jobs,_ = A.J.inputs(2*part)
        A.J.setup(cfg)
        for job,_ in jobs:
            ((item,_),_),_,_ = job
            pair = item[0][0][0]
            row = pair[0][0][0][0][0][1]
            key = tuple(row['id'])
            if key not in seen:
                check(A.D.B.S.model,row)
                seen.add(key)
    print('Native ray and translated-frame checks passed for',len(seen),'development identities.')
