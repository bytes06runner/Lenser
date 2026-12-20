"""D-364. Strict winning intervals for the conditional penalty family."""
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_common_mode_report as R


def winners(start,end):
    """All unique winners anywhere on the closed unit segment, including its ends."""
    lines = [(Fraction(a),Fraction(b)-Fraction(a)) for a,b in zip(start,end,strict=True)]
    for j,(a,b) in enumerate(lines):
        lo,hi = Fraction(0),Fraction(1)
        for k,(c,d) in enumerate(lines):
            if j==k:
                continue
            # Require (b-d)*strength > c-a.
            if b>d:
                lo = max(lo,(c-a)/(b-d))
            elif b<d:
                hi = min(hi,(c-a)/(b-d))
            elif a<=c:
                break
            if lo>=hi:
                break
        else:
            # A finite strict win at an endpoint persists in a neighborhood.
            t = (lo+hi)/2
            if not all(a+b*t>c+d*t for k,(c,d) in enumerate(lines) if k!=j):
                raise ValueError('invalid interval')
            yield j


def safe_control(start,end):
    """A common positive strength exists iff each initial maximizer has nonpositive slope."""
    peak = max(start)
    return all(b<=a for a,b in zip(start,end,strict=True) if a==peak)


def summarize(pair,tol):
    R.P.values(pair,'wide_cubic')
    R.P.values(pair,'profile')
    (control,grid,xy),(injection,_,_) = pair[0],pair[1]
    keys = ('wide_cubic','profile')
    safe = safe_control(*(control['maps'][k]['scores'] for k in keys))
    d = np.linalg.norm(grid-xy,axis=1)
    if d[0]>tol:
        return safe,None
    j = d.argmin()
    a,b = (injection['maps'][k] for k in keys)
    possible = list(winners(a['scores'],b['scores']))
    start = np.argmax(a['scores'])
    if start not in possible or np.argmax(b['scores']) not in possible:
        raise ValueError('missing endpoint')
    best = min(d[i] for i in possible)
    return safe,(j in possible,best<d[start],b['terms'][1][j]>=a['terms'][1][j],best)


def main():
    pairs,tol = R.read()
    rows = {}
    controls = []
    for key,pair in pairs.items():
        ok,row = summarize(pair,tol)
        controls.append(ok)
        if row is not None:
            rows[key] = row
    if not rows:
        raise ValueError('no nearby views')
    print('# Can a weaker common-pattern correction work?\n')
    print('D-364 · [Endpoints](P6_arc_common_mode.md) · [Derivation](../research/P6_arc_response.md)\n')
    print('Each nearby view can use any strength. A unique winner is required. '
          'The best distance is an optimistic diagnostic using known positions. '
          'Signal preservation and control checks each require some positive strength '
          'against wide cubic and are tested separately. No fitted setting.\n')
    print('Nearest possible | Closer possible | Fixed term can be preserved | Controls allowing a positive strength')
    print('---:|---:|---:|---:')
    print(*(R.count(col) for col in list(zip(*rows.values()))[:3]),R.count(controls),sep=' | ')
    print('\nGalaxy | Stream | Site | Nearest possible | Closer possible | Fixed preserved possible | Best distance (arcsec)')
    print('---|---|---:|---|---|---|---:')
    for (g,s,site),v in rows.items():
        print(g,'AB'[s],site,*('yes' if x else 'no' for x in v[:3]),f'{v[3]:.6g}',sep=' | ')
    print('\nCommon positive strength feasible for all control peaks — '
          +('yes' if all(controls) else 'no')+'. This bound applies only to these stored maps.')


if __name__=='__main__':
    main()
