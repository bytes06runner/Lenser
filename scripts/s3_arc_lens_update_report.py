"""D-319 paired differences with fixed-operator and order-averaged decompositions."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_update as L

D = L.D
TERMS = ('smooth','signal','noise','cost')
PIECES = ('mean','template','covariance')


def main():
    plan,jobs,seed,old = L.inputs()
    rows = list(L.R.records(plan,jobs,D.read_results(L.PATH),L.__file__,seed))
    expected = {(r['galaxy'],z['site'],r['scene'],r['stream']):z
                for r in old for z in r['records']}
    pairs = {}
    sets = {}
    donors = {}
    for key,group,z,archive in rows:
        g,site,j,s = key
        r = expected.pop(key)
        ids = archive['directions'][0]['selection']['high']['ids']
        if len(ids)!=r['partners'] or len(set(ids))!=len(ids):
            raise ValueError('bad partner record')
        donors.setdefault((g,site,s,group),{})[j] = set(ids)
        for arm,alt in [('base','lens'),('light','both')]:
            t = z['arms'][arm]
            if not 0 < t['variance'] <= 1:
                raise ValueError('invalid conditional variance')
            for a,name in [('before',arm),('after',alt)]:
                actual = r['arms'][name]
                for x,y in [(t[a]['score'],actual['scores']),(-2*np.array(t[a]['cost']),actual['energy']),
                            (np.sum([t[a][k] for k in TERMS],axis=0),t[a]['score'])]:
                    np.testing.assert_allclose(x,y,rtol=1.e-7,atol=1.e-7)
                if not j:
                    np.testing.assert_allclose(t[a]['signal'],0.)
            np.testing.assert_allclose(np.sum([t['changes'][k] for k in PIECES],axis=0),
                                       np.subtract(t['after']['score'],t['before']['score']),atol=1.e-7)
            pairs.setdefault((g,site,s,group,arm),{})[j] = t
        sets.setdefault((g,site,s,group),{})[j] = r
    if expected:
        raise ValueError('missing replay')
    def prefix(key):
        g,site,s,group,arm = key
        return f"{g} | {site} | {'AB'[s]} | {group} | {arm}"
    def fmt(v):
        return ' | '.join(f'{i:+.6f}' for i in v)
    print('# Why did the paired halo response change?\n')
    print(f'D-319 · [Archive](../../results/p6/{L.PATH.name}) · [Method](../research/P6_arc_fixed.md). '
          f'Checked {len(rows)} patch fits against the direct solve at both masses. '
          'Below, add the lens direction to base or light. Report the smaller template at selected sites. '
          'Response is the injected score minus the paired control score.\n')
    for name,field in [('maximum across masses',lambda a:max(a['scores'])),
                       ('target loss',lambda a:a['loss']), ('mean variance',lambda a:a['variance'])]:
        count = sum(field(u[0]['arms']['both']) > field(u[0]['arms']['base']) for u in sets.values())
        print(f'Combined versus original on all controls, {name} rose in {count}/{len(sets)} site-stream pairs.\n')
    print('## Lens update by operation\n')
    print('Contributions are order averages. SD is uncertainty in the extra lens amplitude after the exterior '
          'fit, relative to its unit prior. Score arithmetic assumes fixed operators per exposure.\n')
    print('Galaxy | Site | Stream | Group | Starting arm | Shared / union donors | SD control | SD injected | Response before | Response after | Change | Mean | Template | Covariance')
    print('---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    detail = []
    for key, pair in pairs.items():
        if key[3]=='other':
            continue
        c,i = pair[0],pair[1]
        def response(a, k):
            return i[a][k][1]-c[a][k][1]
        b,a = [response(stage,'score') for stage in ('before','after')]
        changes = [response('changes',k) for k in PIECES]
        components = [response('after',k)-response('before',k) for k in TERMS]
        np.testing.assert_allclose([sum(changes),sum(components)],a-b,atol=1.e-7)
        dc,di = donors[key[:4]][0],donors[key[:4]][1]
        print(prefix(key)+f' | {len(dc&di)} / {len(dc|di)} | '+fmt([np.sqrt(c['variance']),np.sqrt(i['variance']),b,a,a-b,*changes]))
        detail.append((key, [response('before','signal'),response('after','signal'),*components]))
    print('\n## Lens update by simulated component\n')
    print('Signal before and after hold the injected operator fixed within each arm. '
          'The last four columns sum to the same total change above. Smooth and noise differences '
          'include the effect of different fits between exposures.\n')
    print('Galaxy | Site | Stream | Group | Starting arm | Signal before | Signal after | Smooth change | Signal change | Noise change | Cost change')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:')
    for key, vals in detail:
        print(prefix(key)+' | '+fmt(vals))
    print('\nThese are alternative decompositions of the same change. The rows share pixels and galaxies. '
          'No independent search or new threshold.')


if __name__=='__main__':
    main()
