"""Fresh development galaxies, independently noisy low-mass injections."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_strength as S, s3_placement as A
from lenser import provenance
from lenser.hashing import assert_disjoint, file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_sensitivity_v1.yaml'
NOISE = ROOT/'results/p6/s3_contrast_noise_v1.json'
ARMS = ('screen', 'adjusted', 'weighted')
LOCAL = ROOT/'configs/p6_s3_local_variance_v1.yaml'
PRIOR = ROOT/'results/p6/s3_sensitivity_v1.json'
SECOND = ROOT/'results/p6/s3_local_variance_v1.json'
REPEAT = ROOT/'configs/p6_s3_position_repeat_v1.yaml'
CONJUGATE = ROOT/'configs/p6_s3_conjugate_v1.yaml'
REPEATED = ROOT/'results/p6/s3_position_repeat_v1.json'
ARC_BASIS = ROOT/'configs/p6_s3_arc_basis_v1.yaml'
ARC_RESULT = ROOT/'results/p6/s3_conjugate_v1.json'
CASES = ('negative', 'area', 'edge', 'compact')


def methods(cfg):
    if cfg.get('arc_basis'):
        return ARMS+('arc','scrambled','basis','rolled_basis','unrotated')
    if 'conjugate' in cfg:
        return ARMS+('arc','scrambled')
    if 'residual_width_psf' in cfg:
        return ARMS+tuple('local_'+a for a in ARMS)
    return ARMS


def plan(local=False, repeat=False, conjugate=False, basis=False):
    from lenser.sim.deeplense_like import COMPONENTS
    meta = S.plan()
    override = yaml.safe_load(CONFIG.read_text())
    cfg = dict(meta['small'], **override)
    extra = []
    if conjugate or basis:
        settings = yaml.safe_load(CONJUGATE.read_text())
        if (local or repeat or set(settings)!={'seed','groups','cal_groups','conjugate'}
                or settings['seed'] in {cfg['seed'],yaml.safe_load(LOCAL.read_text())['seed'],
                                        yaml.safe_load(REPEAT.read_text())['seed']}):
            raise ValueError('invalid conjugate split')
        cfg.update(settings)
        extra = [file_sha256(p) for p in (CONJUGATE,PRIOR,SECOND,REPEATED)]
    if basis:
        addition = yaml.safe_load(ARC_BASIS.read_text())
        if (set(addition)!={'seed','arc_basis'} or addition['arc_basis'] is not True
                or addition['seed'] in {cfg['seed'],meta['small']['seed'],override['seed'],
                                      yaml.safe_load(LOCAL.read_text())['seed'],
                                      yaml.safe_load(REPEAT.read_text())['seed']}):
            raise ValueError('invalid basis comparison')
        cfg.update(addition)
        extra.extend([file_sha256(ARC_RESULT),file_sha256(ARC_BASIS)])
    if repeat:
        settings = yaml.safe_load(REPEAT.read_text())
        if local or set(settings)!={'seed','groups','position_repeat'} or settings['seed'] in (
                cfg['seed'],yaml.safe_load(LOCAL.read_text())['seed']):
            raise ValueError('conflicting design')
        cfg.update(settings)
        extra = [file_sha256(p) for p in (REPEAT,PRIOR,SECOND)]
    if local:
        settings = yaml.safe_load(LOCAL.read_text())
        if set(settings)!={'seed','residual_width_psf'} or settings['seed']==cfg['seed']:
            raise ValueError('changed comparison')
        cfg.update(settings)
        extra = [file_sha256(LOCAL),file_sha256(PRIOR)]
    if cfg['seed'] == meta['small']['seed'] or cfg['groups'] < 2 or cfg['cal_groups'] < 2:
        raise ValueError('invalid development split')
    streams = [cfg['position_stream']] + [cfg['noise_stream']+i for i in range(len(CASES))]
    if len(set(streams)) != len(streams) or set(streams).intersection(COMPONENTS.values()):
        raise ValueError('random stream collision')
    cfg['calibration_flags'] = int(np.floor(cfg['calibration_fraction']*cfg['cal_groups']))
    return dict(config=cfg, parents=meta['parents']+[file_sha256(p) for p in (CONFIG, NOISE)]+extra)


def previous(cfg):
    parent = read_results(S.OLD)['results']
    prior = S.P.archives()
    for key in ('cal','rows'):
        for view in parent[key][0]:
            prior.append([r[view]['scene'] for r in parent[key]])
    noise = read_results(NOISE)['results']['rows']
    prior.append([dict(row, images=[s['image'] for p in row['pairs'] for s in p]) for row in noise])
    if cfg.get('arc_search'):
        from scripts import s3_refined_report
        prior.append(s3_refined_report.replay()[1]['rows'])
    if 'refinement' in cfg:
        fifth = read_results(ROOT/'results/p6/s3_arc_basis_v1.json')
        if fifth['provenance']['git_dirty'] or fifth['provenance']['config']['config']!=plan(basis=True)['config']:
            raise ValueError('invalid basis cohort')
        prior.append(fifth['results']['rows'])
    if cfg.get('arc_basis'):
        fourth = read_results(ARC_RESULT)
        if fourth['provenance']['git_dirty'] or fourth['provenance']['config']['config']!=plan(conjugate=True)['config']:
            raise ValueError('invalid prior arc experiment')
        prior.append(fourth['results']['rows'])
    if 'conjugate' in cfg:
        third = read_results(REPEATED)
        if third['provenance']['git_dirty'] or third['provenance']['config']['config']!=plan(repeat=True)['config']:
            raise ValueError('invalid repeat')
        prior.append(third['results']['rows'])
    if 'position_repeat' in cfg or 'conjugate' in cfg:
        second = read_results(SECOND)
        if second['provenance']['git_dirty'] or second['provenance']['config']['config']!=plan(True)['config']:
            raise ValueError('invalid second cohort')
        prior.append(second['results']['rows'])
    if 'residual_width_psf' in cfg or 'position_repeat' in cfg or 'conjugate' in cfg:
        first = read_results(PRIOR)
        if first['provenance']['git_dirty'] or first['provenance']['config']['config']!=plan()['config']:
            raise ValueError('invalid earlier population')
        prior.append(first['results']['rows'])
    return prior


def verify(rows, cfg, omitted):
    from lenser.sim.sources import pool_bucket
    n = cfg['cal_groups']
    if len(rows) != n + cfg['groups']:
        raise ValueError('incomplete split')
    seen = previous(cfg)
    ids = [r['galaxy'] for r in rows]
    if len(set(ids)) != len(ids) or any(pool_bucket(g) != cfg['bucket'] for g in ids):
        raise ValueError('duplicate or wrong galaxy pool')
    assert_disjoint(dict(prior={g.get('galaxy') for v in seen for g in v} | set(omitted),
                         calibration=ids[:n], evaluation=ids[n:]))
    A.D.check([rows[:n]], seen)
    A.D.check([rows[n:]], seen + [rows[:n]])
    if len({tuple(r['id']) for r in rows}) != len(rows):
        raise ValueError('duplicate scene')
    for i, r in enumerate(rows):
        cases = CASES[:1] if i<n else CASES
        if len(r['images']) != len(cases) or len(r['fits']) != len(cases):
            raise ValueError('incomplete conditions')
        if i>=n:
            if len(r['positions']) != len(cases)-1 or r['positions'][0] != r['positions'][2]:
                raise ValueError('changed compact position')
            radii = np.linalg.norm(r['positions'],axis=1)
            np.testing.assert_allclose(radii,radii[0])
            if r['gradients'][0] > r['gradients'][1] or not np.isfinite(r['gradients']).all():
                raise ValueError('bad edge')
            if r['angular'][0] != r['angular'][1] or r['angular'][0]['r_trunc'] != r['angular'][2]['r_trunc']:
                raise ValueError('changed matched profile')


def matrix(rows, arm, grid):
    z = np.asarray([[f['maps'][arm] for f in r['fits']] for r in rows])
    if z.ndim != 3 or z.shape[-1] != len(grid) or not np.isfinite(z).all():
        raise ValueError('invalid score map')
    return z.max(-1), grid[z.argmax(-1)]


def lock(rows, cfg, grid):
    k = cfg['calibration_flags']
    if len(rows)!=cfg['cal_groups'] or not 0<k<len(rows) or any(len(r['fits'])!=1 for r in rows):
        raise ValueError('invalid calibration split')
    cuts = {}
    for arm in methods(cfg):
        z = matrix(rows, arm, grid)[0][:,0]
        cut = np.sort(z)[-k-1]
        if (z>cut).sum()!=k:
            raise ValueError('ambiguous calibration')
        cuts[arm] = float(cut)
    return cuts


def setup(config):
    global cfg, sim, model
    cfg = config
    S.setup(dict(long=cfg,small=cfg))
    sim, model = S.sims['cosmos'], S.models['small']


def select(config):
    from dataclasses import replace
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, image_seed
    settings = S.P.instrument()[0][0]
    S.P.G.C.verify_files(ROOT/settings.cosmos_root)
    source = DeepLenseLikeSimulator(replace(settings,source_model='cosmos',cosmos_buckets=(config['bucket'],)))
    old = S.P.plan()['plan']
    omitted = [source.draw('no_sub',image_seed(old['seed'],1,0,i)).params['source_galaxy']
               for i in old['smoke_indices']]
    seen = {g.get('galaxy') for v in previous(config) for g in v} | set(omitted)
    chosen = []
    n = config['groups']+config['cal_groups']
    for i in range(n*config['max_draw_factor']):
        gid = source.draw('no_sub',image_seed(config['seed'],1,0,i)).params['source_galaxy']
        if gid not in seen:
            chosen.append((i,gid))
            seen.add(gid)
            if len(chosen)==n:
                return chosen, omitted
    raise ValueError('too few fresh galaxies')


def observe(mu, sky_sigma, seed, stream):
    rng = np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(stream,)))
    shot, sky = rng.standard_normal((2,*mu.shape))
    return mu + np.sqrt(abs(mu))*shot + sky_sigma*sky


def measure(task, score=None):
    from lenser.local_sensitivity import edge_location
    if score is None:
        from lenser.local_sensitivity import measure as score
    (index, gid), calibration = task
    seed = A.simulator.dl.image_seed(cfg['seed'],1,0,index)
    parts = sim.draw('no_sub',seed)
    if parts.params['source_galaxy']!=gid:
        raise ValueError('changed source')
    modes = A.simulator.angular(parts,'MULTIPOLE_ELL')
    params = parts.lens_kw[:2]+modes
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    def render(extra):
        return sim.render(names+['TNFW']*len(extra),params+extra,parts.src_list,parts.src_kw,parts.exp_time)
    mu = render([])
    stamp = parts.src_kw[0]['image']
    source = [dict(parts.src_kw[0],image=dict(shape=stamp.shape,dtype=str(stamp.dtype),
                   sha256=hashlib.sha256(stamp.tobytes()).hexdigest()))]
    row = dict(id=list(seed.spawn_key),galaxy=gid,source=A.simulator.digest(source),
               macro=A.simulator.digest(params[:2]),modes=modes,exp_time=parts.exp_time,
               rotation=parts.params['source_rotation'],images=[],fits=[])
    noise = sim.s.background_rms*parts.exp_time

    def record(light):
        image = observe(light,noise,seed,cfg['noise_stream']+len(row['images']))
        row['images'].append(hashlib.sha256(image.tobytes()).hexdigest())
        row['fits'].append(score(model,image))
    record(mu)
    if calibration:
        return row
    rng = np.random.default_rng(np.random.SeedSequence(seed.entropy,
                                spawn_key=seed.spawn_key+(cfg['position_stream'],)))
    angle = rng.uniform(0,2*np.pi)
    radius = np.sqrt(rng.uniform(*np.square(cfg['annulus_arcsec'])))
    area = (radius*np.array([np.cos(angle),np.sin(angle)])).tolist()
    edge, gradients = edge_location(mu,area,sim.s.pix_scale,cfg['angle_samples'],cfg['gradient_sigma_pixels'])
    c,tau = rng.uniform(*cfg['concentration']),rng.uniform(*cfg['truncation'])
    mass = cfg['masses'][0]
    hp = A.H.halo(S.cosmo,mass,c,tau)
    compact = dict(A.H.halo(S.cosmo,mass,max(cfg['concentration']),tau),r_trunc=hp['r_trunc'])
    row.update(positions=[area,edge,area],gradients=gradients,concentration=c,
               angular=[hp,hp,compact],strength=[])
    for (x,y),profile in zip(row['positions'],row['angular'],strict=True):
        inj = render([dict(profile,center_x=x,center_y=y)])
        record(inj)
        # Simulation-only full-frame change, never supplied to the detector.
        row['strength'].append(float(np.linalg.norm((inj-mu)/np.sqrt(abs(mu)+noise**2))))
    return row


def run(config, workers):
    chosen, omitted = select(config)
    n = config['cal_groups']
    grid = np.array(S.P.load('grid')[0]['grid'])
    with ProcessPoolExecutor(workers,initializer=setup,initargs=(config,)) as pool:
        def batch(items, calibration):
            rows = []
            for row in pool.map(measure,[(item,calibration) for item in items]):
                rows.append(row)
                if len(rows)%4==0:
                    print('calibration' if calibration else 'evaluation',len(rows),'/',len(items),flush=True)
            return rows
        cal = batch(chosen[:n],True)
        cuts = lock(cal,config,grid)
        print('locked',cuts,flush=True)
        rows = cal+batch(chosen[n:],False)
    verify(rows,config,omitted)
    return dict(rows=rows,omitted=omitted,cuts=cuts,grid=grid.tolist(),cases=list(CASES))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=3)
    parser.add_argument('--local-variance',action='store_true')
    parser.add_argument('--position-repeat',action='store_true')
    parser.add_argument('--conjugate',action='store_true')
    parser.add_argument('--arc-basis',action='store_true')
    args = parser.parse_args()
    meta = plan(args.local_variance,args.position_repeat,args.conjugate,args.arc_basis)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='P6 COSMOS position and concentration development',
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
        entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and a fresh output')
    result = run(meta['config'],args.workers)
    if stamp != provenance.code_fingerprint(ROOT) or meta != plan(args.local_variance,args.position_repeat,args.conjugate,args.arc_basis):
        raise RuntimeError('changed inputs')
    write_results(args.out,results=result,provenance=prov)
