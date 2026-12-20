"""Recompute the archived scores and all predeclared D-321 screens."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_evidence as M
D = M.D


def screen(rows,prior,arm,loss):
    controls, responses, peaks, losses = {},{}, {},{}
    summary = []
    indexed = {tuple(r['key']):r for r in rows}
    if not indexed or len(indexed)!=len(rows):
        raise ValueError('empty or duplicate data')
    for (g,p,j,s),c in indexed.items():
        if j!=0:
            continue
        i = indexed[g,p,1,s]
        group = c['group']
        if group!=i['group']:
            raise ValueError('mismatched labels')
        def scores(r):
            return np.array([r['arms']['base']['scores']['base'],r['arms'][prior]['scores'][arm]])
        obs,inj = scores(c),scores(i)
        if obs.shape!=(2,2) or not np.isfinite([obs,inj]).all():
            raise ValueError('invalid score')
        pair = inj[:,1]-obs[:,1]
        mx = obs.max(axis=1)
        key = g,p,s
        controls[key] = mx
        if group=='near':
            responses[key] = pair
        if group=='repeat':
            peaks[key] = mx
        delta = None
        if loss:
            delta = c['arms'][prior]['loss'][loss]-c['arms']['base']['loss']['base']
            if not np.isfinite(delta):
                raise ValueError('non-finite loss')
            losses.setdefault(g,[]).append(delta)
        summary.append((g,p,s,group,*mx,obs[0,1],obs[1,1],inj[0,1],inj[1,1],*pair,delta))
    if len(controls)*2!=len(rows) or not responses or not peaks:
        raise ValueError('incomplete screen')
    worst = {key: np.max([v for (g,_,s),v in controls.items() if (g,s)==key],axis=0)
             for key in {(g,s) for g,_,s in controls}}
    means = {g:np.mean(vals) for g,vals in losses.items()}
    passed = (loss is not None and all(b<a for a,b in peaks.values())
              and all(b>=a for a,b in responses.values()) and all(v<=0 for v in means.values())
              and all(b<=a for a,b in worst.values()))
    return controls,peaks,responses,means,worst,summary,passed


def main():
    plan,seed,entries = M.inputs()
    doc = D.read_results(M.PATH)
    if D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('changed provenance')
    rows = doc['results']['rows']
    D.B.D.check(rows,M.evaluate(entries))
    print('# Lens correction with and without information from outside the disk\n')
    print(f'D-321 · [Archive](../../results/p6/{M.PATH.name}) · [Design](../research/P6_arc_overlap.md). '
          f'{len(rows)} existing exposure-patches. Each comparison uses the original target-only gradient baseline. '
          'Only gradient joint is eligible. Exterior alone has no target loss. Joint and conditional arms '
          'share the corresponding conditional no-halo predictive loss.\n')
    print('Light prior | Scoring | Lower recurring | Nearby responses preserved | Galaxy mean loss no higher | '
          'Galaxy-stream worst sampled no higher | Sites with higher control | Worst response change')
    print('---|---|---:|---:|---:|---:|---:|---:')
    def count(items):
        return f'{sum(items)}/{len(items)}'
    for prior in ('base','light'):
        for arm,loss in [('base','base'),('lens','lens'),('conditional','mixture'),('exterior',None),
                         ('joint_base','base'),('joint_lens','lens'),('joint','mixture')]:
            c,p,r,l,w,table,passed = screen(rows,prior,arm,loss)
            if prior=='base' and arm=='joint':
                result = table,passed,l,w
            print(' | '.join(['gradient' if prior=='base' else 'curvature',arm,
                  count([b<a for a,b in p.values()]),count([b>=a for a,b in r.values()]),
                  count([v<=0 for v in l.values()]) if l else 'N/A',
                  count([b<=a for a,b in w.values()]),count([b>a for a,b in c.values()]),
                  f'{min(b-a for a,b in r.values()):+.6f}']))
    table,passed,l,w = result
    print(f'\n## Primary screen — {"pass" if passed else "fail"}\n')
    print('Local score contrasts. Peak uses both template masses at one disk. Response uses the '
          'small injected score minus its matched control. Loss changes are per target pixel.\n')
    print('Galaxy | Site | Stream | Group | Peak old | Peak joint | Control old | Control joint | '
          'Injected old | Injected joint | Response old | Response joint | Δ loss')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for g,p,s,label,*vals in table:
        print(f"{g} | {p} | {'AB'[s]} | {label} | "+' | '.join(f'{x:+.6f}' for x in vals))
    print('\nGalaxy | Mean Δ loss | Worst control change A | Worst control change B')
    print('---|---:|---:|---:')
    for g,v in l.items():
        print(f'{g} | {v:+.6f} | {np.diff(w[g,0])[0]:+.6f} | {np.diff(w[g,1])[0]:+.6f}')
    print('\nNo new calibration or blind search. Sites were selected on the same simulations. '
          'Maxima check possible harm on this list only. Local contrasts use different data masks across sites.')


if __name__=='__main__':
    main()
