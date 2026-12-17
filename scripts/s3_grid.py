"""D-210. Matched empirical cuts for regularised residual light in COSMOS scenes."""
import argparse
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_joint_cosmos as C, s3_joint_signal as S
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

J = C.J
CONFIG = ROOT/'configs/p6_s3_grid_v1.yaml'
STRESS = ROOT/'results/p6/s3_joint_stress_v1.json'
ARMS = ('baseline','source','detector')


def arms(cfg):
    return ARMS+('updated',) if cfg.get('update_gradient',False) else ARMS


def lock(negative,cfg):
    cuts = {}
    k = cfg['calibration_flags']
    for arm in arms(cfg):
        z = np.array([g[arm]['score'] for v in negative for g in v])
        if not np.isfinite(z).all() or not 0<k<len(z):
            raise ValueError('bad calibration')
        cut = np.sort(z)[-1-k]
        if (z>cut).sum()!=k:
            raise ValueError('cutoff ties')
        cuts[arm] = cut
    return cuts


def evaluate(scores,truth,cfg,cuts,grid):
    C.check(truth,cfg)
    n = cfg['groups']
    draws = np.random.default_rng(cfg['seed']+1).integers(n,size=(cfg['bootstrap'],n))
    def interval(d):
        return dict(mean=d.mean(),ci=np.quantile(d[draws].mean(1),[.025,.975]).tolist())
    views = {}
    for key,groups,records in zip(C.VIEWS,scores,truth,strict=True):
        if len(groups)!=n or any(len(g)!=3 for g in groups):
            raise ValueError('bad groups')
        target = np.array([g['position'] for g in records])
        idx = np.linalg.norm(grid[None,:,:]-target[:,None,:],axis=2).argmin(1)
        table,events = {},{}
        for arm in arms(cfg):
            pos = np.array([[s[arm]['position'] for s in g] for g in groups])
            z = np.array([[s[arm]['score'] for s in g] for g in groups])
            if not np.isfinite(z).all() or not np.isfinite(pos).all():
                raise ValueError('invalid scan')
            near = np.linalg.norm(pos-target[:,None,:],axis=2)<=cfg['localization']
            hit = z>cuts[arm]
            found = near & hit
            events[arm] = dict(near=near[:,1:],found=found[:,1:],false=hit[:,0])
            table[arm] = dict(near=near[:,1:].sum(0).tolist(),located=found[:,1:].sum(0).tolist(),
                false=int(hit[:,0].sum()),flags=hit[:,1:].sum(0).tolist(),
                quiet=(found[:,1:] & ~hit[:,:1]).sum(0).tolist(),
                negative_twin=(near[:,:1] & hit[:,1:]).sum(0).tolist(),
                rms=np.median([g[0][arm]['rms'] for g in groups]),
                retained=np.median([g[0][arm]['retained'][i] for g,i in zip(groups,idx,strict=True)]))
        contrasts = {}
        candidate = 'updated' if cfg.get('update_gradient',False) else 'source'
        for ref in arms(cfg):
            if ref == candidate:
                continue
            delta = {k:v.astype(float)-events[ref][k] for k,v in events[candidate].items()}
            contrasts[ref] = {k:[interval(x) for x in delta[k].T] for k in ('near','found')}
            contrasts[ref]['false'] = interval(delta['false'])
        views[key] = dict(arms=table,contrasts=contrasts,
                          capped=[sum(g[j]['capped'] for g in groups) for j in range(3)],
                          boundary=[sum(g[j]['boundary'] for g in groups) for j in range(3)])
    checks = dict(lower=all(v['found'][0]['ci'][0]>0 for v in views['cosmos']['contrasts'].values()),
                  false=all(v['arms'][candidate]['false']/n<=cfg['max_false_rate'] for v in views.values()))
    return dict(views=views,checks=checks,passed=all(checks.values()))


def run(cfg,old,exclude=None):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    from lenser.source_grid import GridScan
    original = read_results(A.H.P.PARENT)
    plan = original['provenance']['config']
    settings,cosmo,probe = A.H.P.B.instrument(plan['plan'],plan['inherited'])
    C.verify_files(ROOT/settings[0].cosmos_root)
    scan = A.H.HaloScan(probe.fit,cosmo,cfg)
    joint = JointLight(scan,cfg)
    engine = GridScan(joint,cfg)
    sims = [A.simulator.dl.DeepLenseLikeSimulator(replace(settings[0],source_model=k,
            cosmos_buckets=(cfg['bucket'],))) for k in C.VIEWS]
    prior = A.H.P.prior_groups(original)+read_results(A.H.PROFILE)['results']['hashes']
    prior += read_results(A.C.STABILITY)['results']['hashes']
    for path in (A.C.I.SCAN,J.R.CONTROL):
        prior.extend(v for side in read_results(path)['results']['truth'] for v in side)
    for path in (J.R.PLACEMENT,J.M.SPENT,J.REFERENCE,C.PARENT,S.TRANSFER,STRESS):
        prior += read_results(path)['results']['truth']
    earlier = old['results']
    used = {r['galaxy'] for r in earlier['truth'][0]}
    if exclude is not None:
        prior.extend(exclude['truth'])
        used.update(r['galaxy'] for r in exclude['truth'][0])
    negatives = []
    for sim,rows,groups in zip(sims,earlier['truth'],earlier['scores'],strict=True):
        cal = []
        for row,g in zip(rows,groups,strict=True):
            _,obs = S.render(sim,old['provenance']['config']['plan'],row)
            record = engine.measure(obs,g[0]['source_fit'])
            np.testing.assert_equal(record['baseline']['position'],g[0]['source']['position'])
            cal.append(record)
        negatives.append(cal)
    cuts = lock(negatives,cfg)
    print('locked',cuts,flush=True)
    truth,scores,skipped = [[],[]],[[],[]],[]
    for i in range(10*cfg['groups']):
        seed = A.simulator.dl.image_seed(cfg['seed'],1,0,i)
        gid = sims[0].draw('no_sub',seed).params['source_galaxy']
        if gid in used:
            skipped.append(i)
            continue
        used.add(gid)
        for j,sim in enumerate(sims):
            images,info = J.R.draw_pair(A,sim,cosmo,cfg,i,None)
            truth[j].append(info)
            group = []
            for image in images:
                fit = joint.measure(image)
                state = fit['source_fit']
                record = engine.measure(image,state)
                np.testing.assert_equal(record['baseline']['position'],fit['source']['position'])
                record.update(boundary=state['boundary'],capped=min(fit['start_status']+state['status'])<=0,
                              params=state['params'])
                group.append(record)
            scores[j].append(group)
        if len(truth[0])%4==0:
            print('paired',len(truth[0]),flush=True)
        if len(truth[0])==cfg['groups']:
            break
    A.D.check(truth,prior)
    return dict(negatives=negatives,cuts=cuts,scores=scores,truth=truth,skipped=skipped,grid=scan.grid.tolist(),
                evaluation=evaluate(scores,truth,cfg,cuts,scan.grid))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    old = read_results(S.TRANSFER)
    cfg = dict(old['provenance']['config']['plan'],**yaml.safe_load(CONFIG.read_text()))
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan=cfg,fingerprint=stamp,
             parents=[file_sha256(p) for p in (S.TRANSFER,STRESS,C.MANIFEST)]),
             dataset_version='P6 COSMOS light grid development',entry_point=__file__,repo_root=ROOT)
    if cfg['bucket']!=7 or prov['git_dirty'] or old['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires development pool, clean code and new output')
    result = run(cfg,old)
    if stamp!=provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
