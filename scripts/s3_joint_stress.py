"""D-206. Smaller halo only, varied source structure and independent subpixel grids."""
import argparse
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_joint as J, s3_joint_cosmos as C
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_joint_stress_v1.yaml'
TRANSFER = ROOT/'results/p6/s3_joint_cosmos_v1.json'
VIEWS = ('fixed','varied')


def evaluate(scores,truth,cfg,cuts):
    n = cfg['groups']
    if n%2 or len(scores)!=2:
        raise ValueError('need paired balanced groups')
    rng = np.random.default_rng(cfg['seed']+1)
    draws = np.hstack([2*rng.integers(n//2,size=(cfg['bootstrap'],n//2))+j for j in (0,1)])
    def interval(delta):
        return dict(mean=delta.mean(),ci=np.quantile(delta[draws].mean(1),[.025,.975]).tolist())
    results, contrasts = {}, []
    for view,groups,records in zip(VIEWS,scores,truth,strict=True):
        if len(groups)!=n or len(records)!=n or any(t['gamma']!=cfg['slopes'][i%2] for i,t in enumerate(records)):
            raise ValueError('incorrect paired strata')
        targets = np.array([t['position'] for t in records])
        arm_counts,positions = {},{}
        for arm in J.ARMS:
            pos = np.asarray([g['lower'][arm]['position'] for g in groups])
            near = np.linalg.norm(pos-targets,axis=1)<=cfg['localization']
            hit = np.asarray([J.flags(g['lower'],arm,cuts) for g in groups])
            false = np.asarray([J.flags(g['negative'],arm,cuts) for g in groups])
            positions[arm] = near.astype(float)
            arm_counts[arm] = dict(near=near.sum(),flagged=hit.sum(),false=false.sum(),
                                   located=(hit & near).sum(),quiet=(hit & near & ~false).sum())
        fine = np.asarray([g['fine']['source']['position'] for g in groups])
        higher = (np.linalg.norm(fine-targets,axis=1)<=cfg['localization']).astype(float)
        delta = positions['source']-positions['reference']
        contrasts.append(delta)
        def capped(s):
            return min(s['start_status']+s['source_fit']['status'])<=0
        results[view] = dict(arms=arm_counts, fine_near=higher.sum(),
                fine_minus_original=interval(higher-positions['source']),
                source_minus_reference=interval(delta),
                source_minus_host=interval(positions['source']-positions['host']),
                capped={k:sum(capped(g[k]) for g in groups) for k in ('lower','negative','fine')})
    return dict(views=results, change_in_gain=interval(contrasts[1]-contrasts[0]))


def run(parent, cfg):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    original = read_results(A.H.P.PARENT)
    old = original['provenance']['config']
    settings,cosmo,probe = A.H.P.B.instrument(old['plan'],old['inherited'])
    _,_,fine = A.H.P.B.instrument(dict(old['plan'],sampling=cfg['fine_sampling']),old['inherited'])
    method,high = [JointLight(A.H.HaloScan(p.fit,cosmo,cfg),cfg) for p in (probe,fine)]
    if not np.array_equal(method.scan.grid, high.scan.grid):
        raise ValueError('changed location grid')
    base = replace(settings[1],supersampling=cfg['truth_sampling'])
    prior = A.H.P.prior_groups(original)+read_results(A.H.PROFILE)['results']['hashes']
    prior += read_results(A.C.STABILITY)['results']['hashes']
    for path in (A.C.I.SCAN,J.R.CONTROL):
        prior.extend(v for side in read_results(path)['results']['truth'] for v in side)
    for path in (J.R.PLACEMENT,J.M.SPENT,J.REFERENCE,C.PARENT,TRANSFER):
        prior += read_results(path)['results']['truth']
    scores,truth = [[],[]],[[],[]]
    lower = dict(cfg,masses=[min(cfg['masses'])])
    def score(im):
        return J.score_image(method,im,method.scan.measure(im,extended=True),cfg)
    for i in range(cfg['groups']):
        gamma = cfg['slopes'][i%2]
        rng = np.random.default_rng(np.random.SeedSequence(cfg['seed'],spawn_key=(1,0,i,103)))
        changed = A.H.P.change_source(base,rng,cfg['variation'])
        for v,s in enumerate((base,changed)):
            sim = A.simulator.dl.DeepLenseLikeSimulator(s)
            images,info = A.draw(sim,cosmo,lower,i,gamma)
            info.update(position=info['positions'][1],source_knots=s.source_knots,
                        source_radius=s.source_r_sersic,knot_amplitude=s.source_knot_amp)
            del info['images'][1]
            del info['positions']
            truth[v].append(info)
            scores[v].append(dict(negative=score(images[0]),lower=score(images[2]),fine=high.measure(images[2])))
        if (i+1)%4==0:
            print('paired groups',i+1,flush=True)
    A.D.check(truth,prior)
    for a,b in zip(*truth,strict=True):
        if any(a[k]!=b[k] for k in ('angular','gamma','position','parent_M200c_msun','concentration','truncation_over_Rs')):
            raise ValueError('unmatched halos')
    return dict(scores=scores,truth=truth,split_hash=A.simulator.digest(truth),
                evaluation=evaluate(scores,truth,cfg,parent['calibration']['cuts']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    profile = ROOT/'configs/p6_s3_profile_v1.yaml'
    parent = read_results(C.PARENT)
    cfg = dict(parent['provenance']['config']['plan'],**yaml.safe_load(CONFIG.read_text()))
    cfg['variation'] = yaml.safe_load(profile.read_text())
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan=cfg,fingerprint=stamp,
                  parents=[file_sha256(p) for p in (C.PARENT,TRANSFER,profile)]),
                  dataset_version='P6 joint scan source variation and sampling development',
                  entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    result = run(parent['results'],cfg)
    if stamp!=provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
