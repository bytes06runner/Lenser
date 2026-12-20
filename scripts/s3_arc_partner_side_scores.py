"""Read paired changes and the recurring control check from D-314."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner_side as S

B = S.B


def recurring(grid):
    a,b = (S.read_results(path)['results']['rows'] for path in (B.U.P.PATH,B.U.PATH))
    out = set()
    for first,second in zip(a,b,strict=True):
        if first['galaxy']!=second['galaxy']:
            raise ValueError('mismatched galaxies')
        controls = first['exposures'][0],second['control']
        for rule in ['original','restart']:
            sites = [int(np.argmax(x['maps'][x['selected'] if rule=='restart' else 'original'])) % len(grid)
                     for x in controls]
            if sites[0]==sites[1]:
                out.add((first['galaxy'],sites[0]))
    return out


def main():
    plan,jobs = S.inputs()
    doc = S.read_results(S.PATH)
    m = plan['meta']['meta']
    grid = np.asarray(m['grid'])
    config = m['base']['config']
    repeat = recurring(grid)
    if not doc['results']['complete'] or B.D.archive(doc,S.__file__,config['seed'])!=plan:
        raise ValueError('changed study')
    pairs = {}
    for ((_,src,j,stream,digest,sites),ref),row in zip(jobs,doc['results']['rows'],strict=True):
        galaxy = src['galaxy']
        if (galaxy,j,stream,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('different image')
        for site,x,z in zip(sites,ref['records'],row['records'],strict=True):
            if site!=z['site']:
                raise ValueError('wrong position')
            mixed = S.combine(x,z['views'])
            B.D.check(mixed,z['combined'])
            old = x['directions'][0]['arms']['high']
            distance = np.linalg.norm(grid[site]-src['position'])
            pairs.setdefault((galaxy,site,stream,distance),{})[j] = np.array(
                [old['scores'],mixed['high']['scores']])
    print('# What changed at the recurring control site?\n')
    print('D-314 · [Patch results](P6_arc_partner_side.md). Recurrent means the control won at '
          'the same site in both D-306 streams under the original or restart rule. '
          'Distance is to the known injection. Δ subtracts the paired control score from the '
          'injected score at the indicated mass, including all fit and donor changes. '
          'No comparison ranks different patches.\n')
    print('COSMOS | Site | Stream | Distance (″) | Recurrent | Mass (solar) | Control centre | Control mixed | Δ centre | Δ mixed')
    print('---|---:|---|---:|---|---:|---:|---:|---:|---:')
    found = set()
    increases = []
    masses = config['scan']['mass']*np.array([1.,m['base']['fraction']])
    for (gal,site,stream,distance),v in sorted(pairs.items()):
        c,inj = v[0],v[1]
        recurrent = (gal,site) in repeat
        if recurrent:
            found.add((gal,site))
            increases.append(c[1].max()-c[0].max())
        for k,mass in enumerate(masses):
            print(f"{gal} | {site} | {'AB'[stream]} | {distance:.4f} | {recurrent} | {mass:g} | "
                  +' | '.join(f'{x:+.6f}' for x in [*c[:,k],*(inj-c)[:,k]]))
    if found!=repeat or not increases:
        raise ValueError('incomplete recurrent check')
    print(f'\nAt the recurring sites, the larger control score over masses rose in '
          f'{sum(x>0 for x in increases)}/{len(increases)} paired comparisons. '
          'The pairs are dependent. These sites were selected on the same data.')


if __name__=='__main__':
    main()
