"""D-323. Development-only location diagnostics on the D-322 archive."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import logsumexp
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_neighborhood_report as R


def summarize(grid,pos,ids,c,i):
    """Nearest tie goes to the first location in bank order, including the centre."""
    if (not len(ids) or len(np.unique(ids))!=len(ids) or c.shape!=i.shape
            or c.shape!=(len(ids),) or not np.isfinite([i,c]).all()):
        raise ValueError('invalid pair')
    distance = np.linalg.norm(grid-pos,axis=1)
    dist = distance[ids]
    local = np.argmin(dist)
    winner = np.argmax(i)
    delta = i-c
    lnw = c-logsumexp(c)
    response = logsumexp(lnw+delta)
    np.testing.assert_allclose(response,logsumexp(i)-logsumexp(c),atol=1.e-10)
    return dict(included=bool(dist[local]==distance.min()),closest=int(ids[local]),
                distance=float(dist[local]),center=float(delta[0]),near=float(delta[local]),
                rank=1+int((i>i[local]).sum()),control=float(c[local]),injected=float(i[local]),
                winner=int(ids[winner]),control_winner=int(ids[np.argmax(c)]),
                win_dist=float(dist[winner]),margin=float(i[local]-i[winner]),
                response_rank=1+int((delta>delta[local]).sum()),best=float(delta.max()),
                mean=float(delta.mean()),uniform=float(logsumexp(delta)-np.log(len(delta))),
                mixed=float(response),weight=float(np.exp(lnw[local])))


def main():
    rows,jobs,plan = R.checked_data()
    grid = np.array(plan['meta']['meta']['grid'])
    positions = {task[1]['galaxy']:np.array(task[1]['position']) for task,_ in jobs}
    by = {r['key']:r for r in rows}
    out = []
    for (g,p,j,s),control in by.items():
        if j or control['group']!='near':
            continue
        injected = by[g,p,1,s]
        ids = control['locations']
        np.testing.assert_array_equal(ids,injected['locations'])
        for k in ('joint_base','joint','base'):
            c,i = [np.array(r['terms'][k])[:,1] for r in (control,injected)]
            z = summarize(grid,positions[g],ids,c,i)
            np.testing.assert_allclose(z['mixed'],injected['arms']['base']['scores']['avg_'+k][1]
                                       -control['arms']['base']['scores']['avg_'+k][1],atol=1.e-10)
            out.append((g,p,s,k,z))
    if not out:
        raise ValueError('no nearby positions')
    print('# Did the local search include the position closest to the injection?\n')
    print('D-323 · [Saved inputs](../../results/p6/s3_arc_neighborhood_v1.json) · '
          '[Design](../research/P6_arc_overlap.md). Smaller template on existing nearby disks only. '
          'Distances in arcseconds. Ranks start at one. The nearest point uses simulation truth.\n')
    for arm in ('joint_base','joint','base'):
        group = [z for *_,k,z in out if arm==k]
        n = len(group)
        print(f"- {arm} includes a closest grid point in {sum(z['included'] for z in group)}/{n}. "
              f"It ranks first by injected score in {sum(z['rank']==1 for z in group)}/{n}, "
              f"and by paired change in {sum(z['response_rank']==1 for z in group)}/{n}. "
              f"Control and injection share a winning position in {sum(z['control_winner']==z['winner'] for z in group)}/{n}.")
    print('\n## Absolute scores\n')
    print('Galaxy | Site | Stream | Arm | Included | Nearest | Distance | Control there | '
          'Injected there | Rank | Control winner | Injected winner | Winner distance | Nearest minus best')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    def show(fields):
        for g,p,s,k,z in out:
            print(f"{g} | {p} | {'AB'[s]} | {k} | "+' | '.join(
                f'{z[f]:+.5f}' if isinstance(z[f],float) else str(z[f]) for f in fields))
    show(['included','closest','distance','control','injected','rank','control_winner','winner','win_dist','margin'])
    print('\n## Change from matched control\n')
    print('Uniform is the log mean of exponentiated changes. Mixed uses the normalized control '
          'likelihood ratios as weights. The nearest weight is its share of that control sum.\n')
    print('Galaxy | Site | Stream | Arm | Centre | Nearest | Nearest rank | Best | Mean | Uniform | Mixed | Nearest weight')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    show(['center','near','response_rank','best','mean','uniform','mixed','weight'])
    print('\nA score winner inside a previously chosen disk is not a blind localization. '
          'Paired differences are unavailable to the detector.')


if __name__=='__main__':
    main()
