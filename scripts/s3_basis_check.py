"""Rebuild observation hashes and independently check full-frame Student scores."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_sensitivity_pixels as V
from lenser.source_grid import negative_gradient, hats

S = V.S
PATH = ROOT/'results/p6/s3_arc_basis_v1.json'


def full_scores(matrix, sigma, pairs, rank, df):
    """Project first, then rotate the projected vectors, reversing the production order."""
    q,s,_ = np.linalg.svd(matrix[:,1:1+rank], full_matrices=False)
    q = q[:,s>s[0]*np.finfo(float).eps*len(matrix)]
    projected = matrix[:,[0,*range(1+rank,matrix.shape[1])]]
    projected -= q@(q.T@projected)
    energy = (projected**2).sum(0)
    a,b = pairs.T
    for name,right in [('basis',b),('rolled_basis',np.roll(b,len(b)//2)),('unrotated',None)]:
        x = projected.copy()
        if right is not None:
            theta = np.arctan2(sigma[right],sigma[a])[:,None]
            cs,sn = np.cos(theta),np.sin(theta)
            x[a],x[right] = cs*x[a]-sn*x[right],sn*x[a]+cs*x[right]
            np.testing.assert_allclose((x*x).sum(0),energy,rtol=1.e-10)
        yield name,(t.logpdf(x[:,:1]-x[:,1:],df)-t.logpdf(x[:,:1],df)).sum(0)


def check(task):
    row,full = task
    data = []
    V.verify_scene(row,data)
    checked = 0
    model, cfg = S.model,S.cfg['conjugate']
    f = model.f
    for (_,image),fit in zip(data,row['fits'],strict=True):
        pairs = np.array(fit['arc']['pairs'])
        if (fit['arc']['device']!=cfg['device'] or pairs.shape!=(fit['arc']['count'],2)
                or pairs.min()<0 or pairs.max()>=f.n*f.n or pairs.size!=np.unique(pairs).size):
            raise ValueError('invalid pairs')
        if not full:
            continue
        state = model.joint.measure(image)
        obs,w,x,initial,_ = model.fit_null(image,state['source_fit']['params'])
        if initial['vector_sha256']!=fit['initial']['vector_sha256']:
            raise ValueError('different reconstruction')
        u,v,scale,log = model.rays(x,np.zeros_like(model.fields[0]))
        light = hats(u,v,model.n,model.step)@x[13:]
        residual = (obs-model.blur@light)*w
        gx,gy = negative_gradient(u,v,model.n,model.step,x[13:])
        radial = (gx*f.x+gy*f.y)*scale
        j = gx[:,None]*model.dx+gy[:,None]*model.dy
        j[:,2] = radial*(1+x[11])
        lens = w[:,None]*(model.blur@np.column_stack([j,-x[2]*radial*log]))
        templates = w[:,None]*(model.blur@(gx[:,None]*model.fields[:,0].T+gy[:,None]*model.fields[:,1].T))
        matrix = np.column_stack([residual,lens,templates])
        for name,z in full_scores(matrix,1./w,pairs,lens.shape[1],cfg['student_df']):
            raw = fit['maps'][name]
            np.testing.assert_allclose(z,raw,atol=5.e-4,rtol=1.e-5)
            if np.argmax(z)!=np.argmax(raw):
                raise ValueError('different winner')
        checked += 1
    return len(data), checked


if __name__=='__main__':
    cfg,run,_ = V.R.replay(PATH)
    chosen,omitted = S.select(cfg)
    rows = run['rows']
    if (chosen!=[(r['id'][-1],r['galaxy']) for r in rows] or omitted!=run['omitted']):
        raise ValueError('different population')
    # Deterministic subset spanning both splits. Pixel checks cover the entire run.
    rng = np.random.default_rng(cfg['seed'])
    n = cfg['cal_groups']
    subset = {int(i) for group in (np.arange(n),np.arange(n,len(rows)))
              for i in rng.choice(group,int(np.sqrt(len(group))),replace=False)}
    with ProcessPoolExecutor(3,initializer=S.setup,initargs=(cfg,)) as pool:
        result = list(pool.map(check,[(row,i in subset) for i,row in enumerate(rows)]))
    print('Matched image hashes and checked pair integrity, then verified score maps on subset')
    print('images, images with independent full-frame scores',np.sum(result,axis=0).tolist())
