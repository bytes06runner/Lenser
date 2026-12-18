"""Rebuild joint alarms and inspect bounds on their local source and lens adjustments."""
from concurrent.futures import ProcessPoolExecutor
import argparse
from pathlib import Path
import sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_search_report as R
from lenser import provenance
from lenser.source_grid import hats
from lenser.hashing import file_sha256
from lenser.results_io import write_results, read_results

B = R.B
S = B.S
OUT = ROOT/'results/p6/s3_arc_bounds_v1.json'


def replay_alarm(image, fit, *, bounded=False, qr_check=False):
    model = S.model
    start = model.joint.measure(image)['source_fit']['params']
    obs,w,x,rec,_ = model.fit_null(image,start)
    if rec['vector_sha256'] != fit['initial']['vector_sha256']:
        raise ValueError('changed fit')
    u,v,_,_ = model.rays(x, np.zeros_like(model.fields[0]))
    k = int(np.argmax(fit['maps']['joint']))
    a,b = model.fields[k]
    # Integrate directly using the reference optical implementation.
    def render(s,t):
        return model.f.project(hats(s,t,model.n,model.step)@x[13:]).ravel()
    base = render(u,v)
    shift = w*(render(u-a,v-b)-base)
    residual = w*(obs-base)
    plus, minus, lens = B.D.A.operators(model,x,1.)
    design = sparse.diags(w)@sparse.hstack([lens, plus+minus])
    side = model.n
    diff = sparse.diags([-1.,1.],[0,1],shape=(side-1,side))
    eye = sparse.eye(side)
    d = sparse.vstack([sparse.kron(eye,diff), sparse.kron(diff,eye)])/model.cfg['smooth_width']
    d = sparse.hstack([sparse.csr_matrix((d.shape[0],lens.shape[1])),d])
    matrix = sparse.vstack([design,d],format='csc')
    par = np.r_[x[:12], x[13:]]
    rhs = np.column_stack([np.r_[residual,-d@par], np.r_[residual-shift,-d@par]])
    h = (matrix.T@matrix).tocsc()
    right = matrix.T@rhs
    beta = splu(h).solve(right)
    rel = np.linalg.norm(h@beta-right,axis=0)/np.linalg.norm(right,axis=0)
    if not np.all(rel<1.e-7):
        raise ValueError('unstable winning fit')
    losses = np.sum((matrix@beta-rhs)**2,axis=0)/2
    score = (losses[0]-losses[1])/max(1.,residual@residual/len(residual))
    np.testing.assert_allclose(score, fit['maps']['joint'][k], atol=1.e-6, rtol=1.e-7)
    def describe(z):
        slack = np.minimum(z[:12]-model.lo[:12],model.hi[:12]-z[:12])
        return dict(lowest=float(z[12:].min()), negative=int(np.sum(z[12:] < -1.e-9)),
                    lens_violations=int(np.sum(slack < -1.e-9)),
                    lens_margin=float(slack.min()))
    if bounded:
        from lenser.bounded_profile import solve
        lo = np.r_[model.lo[:12], model.lo[13:]]-par
        hi = np.r_[model.hi[:12], model.hi[13:]]-par
        adjustment, costs, gaps, steps = solve(matrix,rhs,lo,hi,model.cfg['initial_steps'])
        scale = max(1.,residual@residual/len(residual))
        if (costs+1.e-6<losses).any() or (gaps/scale>1.e-4).any():
            raise ValueError(('check bound or gap',costs-losses,gaps/scale))
        audit = {}
        if qr_check:
            from lenser.bounded_profile import qr_gap
            audit = dict(qr=qr_gap(matrix,rhs,lo,hi,adjustment),unbounded=losses.tolist())
            if max(audit['qr']['gaps'])/scale > 1.e-4:
                raise ValueError('large QR gap')
        return dict(**audit, index=k, original=float(score), score=float((costs[0]-costs[1])/scale),
                    costs=costs.tolist(), gaps=gaps.tolist(), scale=float(scale), steps=steps,
                    null=describe(par+adjustment[:,0]), halo=describe(par+adjustment[:,1]))
    return dict(index=k, score=float(score), residual=rel.tolist(),
                null=describe(par+beta[:,0]), halo=describe(par+beta[:,1]))


def check(task):
    row, cut = task
    data = []
    B.P.V.verify_scene(row, data)
    return [dict(galaxy=row['galaxy'],case=S.CASES[i], **replay_alarm(image,fit))
            for i, ((_,image),fit) in enumerate(zip(data,row['fits'],strict=True))
            if max(fit['maps']['joint'])>cut]


def plan():
    return dict(parent=file_sha256(B.PATH), config=B.plan()['config'])


def run():
    meta = plan()
    cfg, archive, _ = R.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 blinded joint alarm bound audit', entry_point=__file__, repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or OUT.exists():
        raise ValueError('requires clean code and new output')
    rows = archive['rows'][cfg['cal_groups']:]
    tasks = [(row,archive['cuts']['joint']) for row in rows]
    with ProcessPoolExecutor(3, initializer=S.setup, initargs=(cfg,)) as pool:
        alarms = [a for group in pool.map(check,tasks) for a in group]
    if stamp != provenance.code_fingerprint(ROOT) or plan() != meta:
        raise RuntimeError('changed inputs')
    write_results(OUT, results=dict(alarms=alarms), provenance=prov)


def report():
    doc = read_results(OUT)
    p = doc['provenance']
    if p['git_dirty'] or not p['entry_point']['clean'] or any(p['config'][k]!=v for k,v in plan().items()):
        raise ValueError('modified inputs')
    alarms = doc['results']['alarms']
    cfg, archive, _ = R.replay()
    expected = [(r['galaxy'],S.CASES[i],int(np.argmax(f['maps']['joint'])))
                for r in archive['rows'][cfg['cal_groups']:] for i,f in enumerate(r['fits'])
                if max(f['maps']['joint'])>archive['cuts']['joint']]
    if expected != [(a['galaxy'],a['case'],a['index']) for a in alarms]:
        raise ValueError('different alarms')
    print('# Are the local adjustments physically feasible?\n')
    print('Generated by `scripts/s3_arc_bounds.py` from [winning fits](../../results/p6/s3_arc_bounds_v1.json). '
          'Every above-threshold joint evaluation score was reproduced using a direct loss comparison. '
          'An alarm can violate both constraints. These counts concern the local adjustments, '
          'not the starting nonlinear reconstruction. No alarm was removed.\n')
    galaxies = {a['galaxy'] for a in alarms}
    print(f"The {len(alarms)} flagged exposures came from {len(galaxies)} distinct galaxies across "
          "all placements including negatives. Repeated views of a galaxy are dependent.\n")
    print('| Placement | Alarms | Null negative light | Halo negative light | Null lens outside bounds | Halo lens outside bounds |')
    print('|---|---:|---:|---:|---:|---:|')
    for case in S.CASES:
        selected = [a for a in alarms if a['case']==case]
        counts = [sum(a[k][key]>0 for a in selected) for key in ('negative','lens_violations') for k in ('null','halo')]
        print(f'| {case} | {len(selected)} | '+ ' | '.join(map(str,counts))+' |')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run',action='store_true')
    run() if parser.parse_args().run else report()
