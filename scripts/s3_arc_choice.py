"""D-262. Freeze an explicit no-halo class before testing on disjoint galaxies."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import sys

import numpy as np
import yaml
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_mass_report as V
from lenser import arc_choice as C,provenance
from lenser.hashing import file_sha256,assert_disjoint
from lenser.results_io import read_results,write_results

M = V.M
D,S = M.D,M.S
CONFIG = ROOT/'configs/p6_s3_arc_choice_v1.yaml'
FOLDER = ROOT/'results/p6'


def path(i):
    return FOLDER/f's3_arc_choice_v1_{i}.json'


def plan(i):
    spec = yaml.safe_load(CONFIG.read_text())
    cfg = dict(D.plan(0)['config'],seed=spec['seed'])
    return dict(config=cfg,spec=spec,part=i,parents=M.plan(),transfer=file_sha256(M.PATH),
                model=file_sha256(path(-1)) if i>=0 else None,
                cal=file_sha256(path(0)) if i>0 else None)


def train(meta):
    _,grid,_,ev,truth = M.R.replay()
    trials = read_results(M.PATH)['results']['rows']
    j = meta['parents']['fractions'].index(meta['spec']['mass_fraction'])
    outcomes = []
    for row,ref,t in zip(trials,ev,truth,strict=True):
        if row['galaxy']!=ref['galaxy'] or row['parent']!=ref['images'][1]:
            raise ValueError('wrong training pair')
        positive = row['trials'][j]
        V.verify_profile(t['angular'][0],positive['angular'],meta['spec']['mass_fraction'])
        outcomes.append([C.features(ref['fits'][0]),C.features(positive['fit'])])
    labels = np.array([r['positions'][0] for r in truth])
    return dict(model=C.train(np.asarray(outcomes),labels,grid),grid=grid.tolist(),
                training=[r['galaxy'] for r in truth])


def select(cfg,old):
    S.setup(cfg)
    sims = S.sim
    seen = {g.get('galaxy') for batch in S.previous(cfg) for g in batch}
    seen.update(old['omitted'])
    seen.update(g['galaxy'] for g in old['rows'])
    chosen = []
    n = cfg['groups']+cfg['cal_groups']
    # Account for the remaining fraction after exclusions. First appearances only.
    pool = set(map(int,sims._cosmos_pool().ident))
    if len(pool-seen)<n:
        raise ValueError('insufficient development sources')
    for i in range(len(pool)*cfg['max_draw_factor']):
        seed = S.A.simulator.dl.image_seed(cfg['seed'],1,0,i)
        gid = sims.draw('no_sub',seed).params['source_galaxy']
        if gid not in seen:
            seen.add(gid)
            chosen.append((i,gid))
            if len(chosen)==n:
                return chosen
    raise ValueError('insufficient eligible draws')


def render_views(job):
    item,cal,fraction = job
    # Reuse the original verified scene sampler. Only the random-area view
    # enters the search. Edge and compact controls are discarded before fitting.
    data = []
    row = S.measure((item,cal),score=lambda _,im:data.append(im))
    if not cal:
        seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
        parts = S.sim.draw('no_sub',seed)
        names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL','TNFW']
        lens = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
        x,y = row['positions'][0]
        original = row['angular'][0]
        small = M.profile(S.S.cosmo,original,S.cfg['masses'][0]*fraction,row['concentration'])
        V.verify_profile(original,small,fraction)
        def render(h):
            light = S.sim.render(names,lens+[dict(h,center_x=x,center_y=y)],parts.src_list,
                                 parts.src_kw,parts.exp_time)
            return S.observe(light,S.sim.s.background_rms*parts.exp_time,seed,S.cfg['noise_stream']+1)
        np.testing.assert_array_equal(render(original),data[1])
        data = [data[0],render(small),data[1]]
        row = dict({k:row[k] for k in ('id','galaxy','macro','source','modes','rotation','exp_time')},
                   position=[x,y],angular=[small,original],concentration=row['concentration'])
    row['images'] = [hashlib.sha256(im.tobytes()).hexdigest() for im in data]
    return row,data


def measure(job):
    row,data = render_views(job)
    row['fits'] = [D.arc_null.measure(S.model,im) for im in data]
    return row


def scores(fit,model):
    base = D.arc_null.scores(fit['terms'],fit['rms'])
    learned = C.apply(model,C.features(fit))
    return dict(joint=(base['joint'].max(),int(base['joint'].argmax())),
                guarded=(base['guarded'].max(),int(base['guarded'].argmax())),
                choice=(float(logsumexp(learned)),int(learned.argmax())))


def cuts(rows,model,cfg):
    if len(rows)!=cfg['cal_groups'] or any(len(r['fits'])!=1 for r in rows):
        raise ValueError('wrong calibration')
    outcomes = [scores(r['fits'][0],model) for r in rows]
    return {k:max(0.,sorted(o[k][0] for o in outcomes)[-1-cfg['calibration_flags']]) for k in outcomes[0]}


def read(i,stamp):
    doc = read_results(path(i))
    p = doc['provenance']
    if (p['git_dirty'] or not p['entry_point']['clean'] or p['entry_point']['path']!='scripts/s3_arc_choice.py'
            or p['config']!=dict(plan(i),fingerprint=stamp) or p['seed']!=plan(i)['config']['seed']):
        raise ValueError('different protocol')
    return doc['results']


def verify(rows,prior,chosen):
    if [(r['id'][-1],r['galaxy']) for r in rows]!=list(map(tuple,chosen)):
        raise ValueError('different source sample')
    S.A.D.check([rows],prior)
    assert_disjoint(dict(earlier={g.get('galaxy') for v in prior for g in v},
                         here=[r['galaxy'] for r in rows]))


def run(meta,stamp):
    i,cfg,spec = meta['part'],meta['config'],meta['spec']
    if i==-1:
        return train(meta)
    model = read(-1,stamp)['model']
    _,old,_ = D.W.D.R.replay()
    prior = S.previous(cfg)+[old['rows']]
    c = cfg['cal_groups']
    if not i:
        chosen = select(cfg,old)
        items = chosen[:c]
    else:
        cal = read(0,stamp)
        chosen = cal['chosen']
        prior.append(cal['rows'])
        items = chosen[c+i-1::spec['parts']]
    with ProcessPoolExecutor(4,initializer=S.setup,initargs=(cfg,)) as pool:
        rows = []
        for r in pool.map(measure,[(v,i==0,spec['mass_fraction']) for v in items]):
            rows.append(r)
            if len(rows)%4==0:
                print(i,len(rows),'/',len(items),flush=True)
    verify(rows,prior,items)
    if not i:
        return dict(chosen=chosen,rows=rows,cuts=cuts(rows,model,cfg))
    return dict(rows=rows,cuts=cal['cuts'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int,choices=range(-1,yaml.safe_load(CONFIG.read_text())['parts']+1))
    i = parser.parse_args().part
    meta = plan(i)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-262 location development only',entry_point=__file__,repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or path(i).exists():
        raise ValueError('requires clean code and fresh path')
    result = run(meta,stamp)
    if stamp!=provenance.code_fingerprint(ROOT) or meta!=plan(i):
        raise RuntimeError('changed code or input')
    write_results(path(i),results=result,provenance=prov)


if __name__=='__main__':
    main()
