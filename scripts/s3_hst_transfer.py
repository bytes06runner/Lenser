"""Transfer the saved angular review rules to the independent development archive."""
from pathlib import Path
import sys

import numpy as np
import yaml
from scipy.special import expit, logsumexp, softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser.hashing import assert_disjoint,file_sha256
from lenser.results_io import read_results

BASE = ROOT/'results/p6/s3_hst_gate_v1.json'
TRANSFER = ROOT/'results/p6/s3_hst_readout_v1.json'
VIEWS = ('nominal','knots','blur')


def load():
    a,b = [read_results(p) for p in (BASE,TRANSFER)]
    for doc,kind in zip((a,b),('gate','readout'),strict=True):
        p = doc['provenance']
        if (p['entry_point']['path']!=f'scripts/s3_hst_{kind}.py'
                or p['seed']!=p['config']['plan']['seed']
                or p['git_dirty'] or not p['entry_point']['clean'] or
                p['config']['plan']!=yaml.safe_load((ROOT/f'configs/p6_s3_hst_{kind}_v1.yaml').read_text())
                or doc['results']['unconverged']):
            raise ValueError('invalid archive')
    cfg = a['provenance']['config']['plan']
    A,B = a['results'],b['results']
    if (cfg!=b['provenance']['config']['base'] or cfg['seed']==b['provenance']['seed']
            or A['reference']!=B['reference'] or file_sha256(BASE)!=B['pilot']
            or cfg['families']!=['MULTIPOLE','MULTIPOLE_ELL']):
        raise ValueError('changed classifier, split or parent')
    n = cfg['groups_per_side']
    m = b['provenance']['config']['plan']['groups']
    shape = (2,len(VIEWS),m,3,3)
    if (np.shape(A['logits'])!=(2,n,2,4,3) or np.shape(A['features'])!=(2,n,2,3,3)
            or np.shape(B['logits'])!=shape or np.shape(B['features'])!=shape
            or np.shape(A['scenes'])!=(2,n) or np.shape(B['hashes'])!=shape[:3]
            or a['provenance']['config']['training_config']!=b['provenance']['config']['training_config']
            or A['instrument']!=B['instrument']):
        raise ValueError('changed protocol')
    for side in (0,1):
        for i,row in enumerate(A['scenes'][side]):
            if row['family']!=cfg['families'][side] or row['id']!=[side,0,i]:
                raise ValueError('reference groups')
        for v,view in enumerate(B['hashes'][side]):
            for i,row in enumerate(view):
                ref=B['hashes'][side][0][i]
                if (row['id']!=[side,0,i] or row['macro']!=ref['macro']
                        or (v==2 and row['source']!=ref['source'])):
                    raise ValueError('mispaired views')
    for key in ('source','macro','images'):
        def keys(views):
            owners = {}
            for view in views:
                for i,row in enumerate(view):
                    for val in (row[key] if key=='images' else [row[key]]):
                        if owners.setdefault(val,i)!=i:
                            raise ValueError('overlap between groups')
            return set(owners)
        assert_disjoint(dict(base_cal=keys([A['scenes'][0]]),base_eval=keys([A['scenes'][1]]),
                             other_cal=keys(B['hashes'][0]),other_eval=keys(B['hashes'][1])))
    return cfg,A,B


def scores(z,f,model):
    """Apply saved calibration coefficients independently to each exposure."""
    if z.shape!=f.shape or z.shape[-1]!=3 or not np.isfinite([z,f]).all():
        raise ValueError('invalid evidence arrays')
    if not np.isfinite(model['temperature']) or model['temperature']<=0:
        raise ValueError('invalid temperature')
    s = np.sort(z,axis=-1)
    c = np.stack([s[...,-1]-logsumexp(s[...,:-1],axis=-1),s[...,-1]-s[...,-2]],axis=-1)
    out = dict(raw=softmax(z,axis=-1).max(-1),temperature=softmax(z/model['temperature'],axis=-1).max(-1))
    for k,x in [('confidence',c),('fit',f),('combined',np.concatenate([c,f],axis=-1))]:
        m = model[k]
        if not np.all(np.asarray(m['scale'])>0) or not all(np.isfinite(v).all() for v in m.values()):
            raise ValueError('invalid fit')
        out[k] = expit(((x-m['mean'])/m['scale'])@m['coef']+m['intercept'])
    return out


def select(s,tie,coverage):
    shape = s.shape
    ix = np.lexsort((tie.reshape(*shape[:-2],-1),-s.reshape(*shape[:-2],-1)),axis=-1)
    k = round(ix.shape[-1]*coverage)
    return (np.argsort(ix,axis=-1)<k).reshape(shape)


def compare(z,f,A,cfg,seed):
    n = len(z)
    rng = np.random.default_rng(seed)
    boot = rng.integers(n,size=(cfg['bootstrap'],n))
    tie = rng.random((n,3))
    pred = z.argmax(-1)
    wrong = pred!=np.arange(3)
    rows = {}
    for name,s in scores(z,f,A['fitted']).items():
        keep = select(s,tie,cfg['coverage'])
        re = select(s[boot],tie[boot],cfg['coverage'])
        lock = s>=A['thresholds'][name]
        rows[name] = dict(accepted=int(keep.sum()),errors=int((keep&wrong).sum()),
            classes=keep.sum(0),by_class=(keep&wrong).sum(0),false=int((keep[:,0] & wrong[:,0]).sum()),
            rates=(re&wrong[boot]).sum((1,2))/re.sum((1,2)),
            locked=int(lock.sum()),lock_errors=int((lock&wrong).sum()))
    return pred,rows


def decompose(base,other):
    """Apply baseline within-class risk to the new mix, for interpretation only."""
    if np.any(base['classes']==0) or base['accepted']!=other['accepted']:
        raise ValueError('undefined mix comparison')
    expected = (base['by_class']/base['classes'])@other['classes']
    return expected-base['errors'],other['errors']-expected


def safeguards(rows,cfg,n):
    c,raw = rows['combined'],rows['raw']
    intervals = {k:np.quantile(c['rates']-r['rates'],[.025,.975]) for k,r in rows.items()}
    checks = dict(coverage=bool(np.all(c['classes']/n>=np.maximum(.5,raw['classes']/n-cfg['max_class_loss']))),
                  false_flags=(c['false']-raw['false'])/n<=cfg['max_negative_rise'],
                  gain=(raw['errors']-c['errors'])/raw['accepted']>=cfg['min_gain'],
                  interval=intervals['raw'][1]<0,
                  vs_temperature=intervals['temperature'][1]<0,
                  incremental=intervals['confidence'][1]<0)
    return checks,intervals


def report():
    cfg,A,B = load()
    transfer = read_results(TRANSFER)['provenance']
    groups = [('reference',np.array(A['logits'])[1,:,1,:3],np.array(A['features'])[1,:,1],cfg['seed']+1)]
    for i,name in enumerate(VIEWS):
        groups.append((name,np.array(B['logits'])[1,i],np.array(B['features'])[1,i],transfer['seed']+1))
    print('# Does review catch errors or change the class mix?\n')
    print('Generated by `scripts/s3_hst_transfer.py` from the [reference](../../results/p6/s3_hst_gate_v1.json) '
          'and [transfer](../../results/p6/s3_hst_readout_v1.json) archives. '
          'Rules fitted on the reference circular angular terms were frozen before this replay. '
          'Each evaluation uses elliptical terms. The nominal, knot and blur views share the same '
          'source groups. They are not independent replications. No compact-halo examples enter.\n')
    print(f"Reference and transfer commits `{read_results(BASE)['provenance']['git_commit']}` and "
          f"`{transfer['git_commit']}`. Seeds {cfg['seed']} and {transfer['seed']}. "
          f"Classifier checkpoint SHA256 `{A['reference']['checkpoint']}`.\n")
    print(f"Accept {100*cfg['coverage']:.0f}% in each batch. Error change in percentage points versus raw "
          f"confidence with paired 95% ranges from {cfg['bootstrap']} whole-group resamples, reranking after "
          "resampling. Smooth means no added substructure. False flags are accepted smooth negatives called "
          "positive. The locked column applies the old calibration threshold without reranking.\n")
    print('| View | Review score | Errors / accepted | Change [95%] | Kept smooth, point, vortex | False flags | Locked errors / kept |')
    print('|---|---|---:|---:|---|---:|---:|')
    notes = []
    for view,z,f,seed in groups:
        pred,rows = compare(z,f,A,cfg,seed)
        base = rows['raw']
        for name,r in rows.items():
            if view=='reference':
                prior=A['development']['angular']['methods'][name]
                if (r['errors']!=prior['fixed']['errors'] or r['accepted']!=prior['fixed']['accepted']
                        or r['locked']!=prior['locked']['accepted'] or r['lock_errors']!=prior['locked']['errors']):
                    raise ValueError('reference did not replay')
                np.testing.assert_array_equal(r['classes'],[v['accepted'] for v in prior['fixed']['classes']])
                np.testing.assert_allclose(np.quantile(r['rates']-base['rates'],[.025,.975]),prior['delta_ci'])
            d = 100*(r['errors']-base['errors'])/r['accepted']
            lo,hi=np.quantile(100*(r['rates']-base['rates']),[.025,.975])
            print(f"| {view} | {name} | {r['errors']}/{r['accepted']} | {d:+.1f} [{lo:+.1f}, {hi:+.1f}] | "
                  f"{', '.join(map(str,r['classes']))} | {r['false']}/{len(z)} | {r['lock_errors']}/{r['locked']} |")
        checks,intervals = safeguards(rows,cfg,len(z))
        if view=='reference' and checks!=A['screens']:
            raise ValueError('changed screens')
        failed = ', '.join(k for k,v in checks.items() if not v) or 'none'
        contrasts = ', '.join(f"{k} [{100*intervals[k][0]:+.2f}, {100*intervals[k][1]:+.2f}]"
                              for k in ('temperature','confidence','fit'))
        counts = [', '.join(map(str,r['classes']-r['by_class'])) for r in (base,rows['combined'])]
        mix,within = decompose(base,rows['combined'])
        notes.append(f"- {view} predicted classes in smooth, point, vortex order {np.bincount(pred.ravel(),minlength=3).tolist()}. "
                     f"Correct accepted by class, raw ({counts[0]}) and combined ({counts[1]}). "
                     f"Failed reference checks — {failed}. Combined minus alternative paired ranges in points — {contrasts}. "
                     f"Error count change from mix {mix:+.2f}, within classes {within:+.2f}.")
    print(f"\nThe nominal Gaussian blur width at half maximum is {A['instrument']['derived']['psf_fwhm']} arcsec. "
          "This simplified HST-like setup has unusually sharp optics. Confidence denotes the learned score based "
          "on logit margins. Fit uses only image diagnostics. Combined uses both. Failed checks follow "
          "[the reference protocol](../../scripts/s3_hst_gate.py). The comparison with fit is descriptive.\n")
    print('\n'.join(notes))
    print('\nMix applies raw within-class error rates to the combined rule’s accepted class counts. The remainder measures changes within classes. This descriptive split uses labels only after selection and is not causal. '
          'Review never changes the original predictions. All data are previously inspected development simulations. '
          'The simulated optics are an approximation. Intervals condition on the fitted rules and exclude training variation. These results do not measure individual dark halo discovery or real telescope accuracy.')


if __name__=='__main__':
    report()
