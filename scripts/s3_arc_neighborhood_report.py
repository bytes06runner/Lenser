"""Evaluate the D-322 positional mixtures against the D-307 reference."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fixed_report as R
from scripts import s3_arc_neighborhood as M, s3_arc_evidence_report as S
D = M.D


def checked_data():
    plan,jobs,seed,parent = M.inputs()
    doc = D.read_results(M.PATH)
    entries = R.records(plan,jobs,doc,M.__file__,seed)
    grid = np.array(plan['meta']['meta']['grid'])
    rows = []
    for (key,group,z,_),old in zip(entries,parent,strict=True):
        if old['key']!=list(key) or group!=old['group']:
            raise ValueError('unexpected disk')
        ids = M.N.centers(grid,key[1],plan['radius'])
        np.testing.assert_array_equal(z['locations'],ids)
        arm = z['arms']['base']
        baseline = old['arms']['base']
        D.B.D.check(arm['loss'],baseline['loss'])
        if set(arm['scores'])!={'joint_base','joint','base'}:
            raise ValueError('missing arm')
        scores = {'base':baseline['scores']['base']}
        for name,value in arm['scores'].items():
            terms = arm['per_center'][name]
            if len(terms)!=len(ids):
                raise ValueError('incomplete bank')
            D.B.D.check(terms[0],baseline['scores'][name])
            D.B.D.check(M.N.combine(terms),value)
            scores['avg_'+name] = value
        # Exactly the same null model, so use its archived loss after replay verification.
        rows.append(dict(key=key,group=group,size=len(ids),locations=ids,terms=arm["per_center"],
                         arms=dict(base=dict(scores=scores,loss=baseline['loss']))))
    return rows,jobs,plan


def data():
    return checked_data()[0]


def review(rows,arm):
    loss = 'mixture' if arm=='joint' else 'base'
    c,p,r,m,w,table,ok = S.screen(rows,'base','avg_'+arm,loss)
    absolute = [(v[8],v[9]) for v in table if v[3]=='near']
    ok = ok and all(b>=a for a,b in absolute)
    def count(checks):
        return f'{sum(checks)}/{len(checks)}'
    checks = ([b<a for a,b in p.values()], [b>=a for a,b in r.values()],
              [b>=a for a,b in absolute], [v<=0 for v in m.values()],
              [b<=a for a,b in w.values()], [b>a for a,b in c.values()])
    return ok,table,[count(q) for q in checks]


def main():
    rows = data()
    print('# Nearby positions on the same target pixels\n')
    print(f'D-322 · [Archive](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_overlap.md). '
          f'{len(rows)} previously examined exposure-patches. Compare a uniform discrete average of '
          'local likelihood ratios to the original single-centre, target-only score. The joint arms '
          'include the exterior. Only joint_base is eligible. Its null prediction is unchanged.\n')
    print('Arm | Recurring lower | Nearby responses preserved | Nearby injected score preserved | '
          'Galaxy loss no higher | Worst sampled control no higher | Sampled controls higher')
    print('---|---:|---:|---:|---:|---:|---:')
    for arm in ('base','joint','joint_base'):
        ok,table,checks = review(rows,arm)
        print(' | '.join([arm,*checks]))
    print(f'\n## Primary screen — {"pass" if ok else "fail"}\n')
    print('Peak is the larger of the two control mass scores. Other scores use only the small template. '
          'Response is the change between paired images. The locations overlap and share data.\n')
    sizes = {tuple(r['key']):r['size'] for r in rows}
    print('Galaxy | Site | Stream | Group | Bank size | Peak old | Peak new | Control old | Control new | '
          'Injected old | Injected new | Response old | Response new')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for g,p,s,label,*vals in table:
        print(f"{g} | {p} | {'AB'[s]} | {label} | {sizes[g,p,0,s]} | "
              +' | '.join(f'{v:+.6f}' for v in vals[:-1]))
    print('\nEach site has its own exterior and target. No common search statistic or calibrated alarm rate.')


if __name__=='__main__':
    main()
