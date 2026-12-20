"""D-316. Separate exterior and partner changes on the D-314 archive."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner_side_scores as T

S,B = T.S,T.B


def split(centre,mix):
    def vector(a):
        return np.array([a['loss'],*a['scores']])
    c,h,m,t = (vector(a[k]) for a in [centre,mix] for k in ('context','high'))
    if c.shape!=(3,) or not np.isfinite([c,h,m,t]).all():
        raise ValueError('invalid paired prediction')
    result = np.array([m-c,(t-m)-(h-c),t-h])
    np.testing.assert_allclose(result[0]+result[1],result[2],atol=1.e-10,rtol=1.e-10)
    return result


def report():
    plan,jobs = S.inputs()
    doc = S.read_results(S.PATH)
    m = plan['meta']['meta']
    base,grid = m['base'],np.array(m['grid'])
    cfg = base['config']
    repeat = T.recurring(grid)
    if not doc['results']['complete'] or B.D.archive(doc,S.__file__,cfg['seed'])!=plan:
        raise ValueError('incompatible study')
    losses, scores = {},{}
    for ((_,src,j,s,digest,sites),ref),row in zip(jobs,doc['results']['rows'],strict=True):
        gal = src['galaxy']
        if (gal,j,s,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('wrong image')
        for site,x,z in zip(sites,ref['records'],row['records'],strict=True):
            if site!=z['site']:
                raise ValueError('wrong site')
            mix = S.combine(x,z['views'])
            B.D.check(mix,z['combined'])
            delta = split(x['directions'][0]['arms'],mix)
            losses.setdefault((gal,j,s),[]).append(delta[:,0])
            near = np.linalg.norm(grid[site]-src['position'])<=cfg['localization']
            recurring = (gal,site) in repeat
            if near or recurring:
                key = (gal,site,s,near,recurring)
                scores.setdefault(key,{})[j] = delta[:,1:]
    print('# What changed when we added the two side fits?\n')
    print('D-316 · [Mixture](P6_arc_partner_side.md) · [Paired scores](P6_arc_partner_side_scores.md). '
          'Exterior compares the mixture and centre before partner updates. '
          'Update compares the effect of adding high-overlap partners to the mixture with '
          'the effect of adding them to the centre. Their sum is the total change. '
          'Negative loss changes favour the mixture. Each site has equal weight within a row.\n')
    print('COSMOS | Scene | Stream | Sites | Exterior | Update | Total loss change')
    print('---|---|---|---:|---:|---:|---:')
    for (gal,j,s),values in losses.items():
        print(f"{gal} | {B.U.W.KEYS[j]} | {'AB'[s]} | {len(values)} | "
              +' | '.join(f'{v:+.6f}' for v in np.mean(values,axis=0)))
    print(f'\nFixed sites within {cfg["localization"]:g}″ of an injection or recurrent on controls. '
          'Control columns explain changes in the no-halo score. Response columns explain '
          'changes in the injection minus paired control score, with both images refitted.\n')
    print('COSMOS | Site | Stream | Near | Recurrent | Mass | Control exterior | Control update | Control total | Response exterior | Response update | Response total')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:')
    for (gal,site,s,near,recurrent),v in sorted(scores.items()):
        for i,fraction in enumerate([1.,base['fraction']]):
            print(f"{gal} | {site} | {'AB'[s]} | {near} | {recurrent} | {cfg['scan']['mass']*fraction:g} | "
                  +' | '.join(f'{q:+.6f}' for q in [*v[0][:,i],*(v[1]-v[0])[:,i]]))
    print('\nThis decomposition includes mixture reweighting. The components depend on each other. '
          'Reused sites with changing donor availability. No blind localization or detection estimate.')


if __name__ == '__main__':
    report()
