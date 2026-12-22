"""D-410. Common angular reference across paired development measures."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_refit_radius_report as R

B, P = R.B, R.P
TURN = 2*np.pi
N = 2**16
NAMES = ('Full', 'Control', 'Distinct', 'Mean distinct', 'Joint', 'Direct', 'Paired')


def coordinates(rows):
    R.locations(rows)
    _, work, _ = P.V.R.X.S.R.J.P.inputs()
    by_site = {r['site']: r for r in rows}
    seen = set()
    for (task, site, records), prior in work:
        key = f"{task[1]['galaxy']}/{site}"
        r = by_site[key]
        name = (key, prior['stream'], prior['scene'])
        if name in seen:
            raise ValueError('duplicate support')
        seen.add(name)
        grid, pos = np.asarray(records[-1]['grid']), np.asarray(task[1]['position'])
        np.testing.assert_array_equal(grid, r.setdefault('grid', grid))
        np.testing.assert_array_equal(pos, r.setdefault('pos', pos))
        np.testing.assert_allclose(np.linalg.norm(grid-pos,axis=1), r['d'], rtol=0., atol=1e-12)
    if seen != {(site,i,j) for site in by_site for i in range(2) for j in range(2)}:
        raise ValueError('incomplete rotation roster')


def partition(xy, a, tol):
    if not (a >= 0 and tol > 0 and np.isfinite([a,tol]).all() and np.isfinite(xy).all()):
        raise ValueError('invalid radius or coordinates')
    cuts = [0., TURN]
    for x,y in xy:
        b = np.hypot(x,y)
        if a*b == 0 or tol < abs(a-b) or tol > a+b:
            continue
        phi = np.arctan2(y,x)
        width = np.arccos(np.clip((a*a+b*b-tol*tol)/(2*a*b), -1., 1.))
        cuts.extend([(phi-width)%TURN, (phi+width)%TURN])
    edges = np.unique(cuts)
    return (edges[1:]+edges[:-1])/2, np.diff(edges)/TURN


def peaks(data):
    return {c:{k:P.V.positive_peaks(x) for k,x in maps.items()} for c,maps in data.items()}


def events(hit, data, leaders):
    def wins(c, k):
        p = leaders[c][k]
        return hit(p[0]) if len(p)==1 else False

    def repeat(k):
        return wins('AA', k) & wins('BB', k)

    def distinct(c):
        u = leaders[c]['control']
        if len(u)>1 or P.V.compare(data[c]['full'].max(), max(0., data[c]['control'].max()))!='+':
            return False
        return wins(c,'full') & np.logical_not(wins(c,'control'))

    strict = distinct('AA') & distinct('BB')
    mean = distinct('matched')
    return np.stack(np.broadcast_arrays(repeat('full'), repeat('control'), strict,
                                         mean, strict & mean, repeat('direct'), repeat('paired')))


def coverage(xy, a, tol, data):
    lead = peaks(data)
    ids = sorted({v[0] for maps in lead.values() for v in maps.values() if len(v)==1})
    theta, mass = partition(xy[ids], a, tol)

    def calc(angles):
        x, y = a*np.cos(angles), a*np.sin(angles)
        # On the axis the reference stays at exactly the same distance.
        hits = {i:(np.full(angles.shape, a <= tol) if not xy[i].any() else
                   np.hypot(x-xy[i,0], y-xy[i,1])<=tol) for i in ids}
        out = events(hits.__getitem__,data,lead)
        if out.ndim == 1:
            out = np.repeat(out[:,None],len(angles),axis=1)
        return out

    exact = calc(theta) @ mass
    approx = calc((np.arange(N)+.5)*TURN/N).mean(axis=1)
    if (np.abs(approx-exact) > (2*len(mass)+2)/N).any():
        raise ValueError('angle coverage discrepancy')
    if exact[4] > min(exact[2], exact[3])+1e-12 or exact[2] > exact[0]+1e-12:
        raise ValueError('inconsistent events')
    return exact, abs(approx-exact).max()


def report(rows):
    coordinates(rows)
    print('# D-410 · Does a regional match single out the halo direction?\n')
    print('[Plan](../research/P6_arc_refit_angles.md) · [Peak offsets](P6_arc_refit_radius.md)\n')
    print('Rotate only the reference point about each disk center. All measurements and '
          'leaders are fixed. The angle is common across repeats and controls. '
          'Coverage is a geometric fraction of a full turn, never a p-value or a false-alarm rate.\n')
    R.table('Observed events and angular coverage',
            'Full and Control require both fresh pairs inside. Distinct requires full peaks '
            'inside and above control maxima, with controls absent or uniquely outside on '
            'both pairs. Mean distinct applies that rule to the signed mean. Joint requires '
            'both distinct events. Direct and Paired use truth and require both pairs inside. '
            'NN and CC denote Native and Cubic. The combined endpoint uses their signed mean.',
            ['Galaxy/disk','End','Readout',*NAMES])
    errors = []
    for r in rows:
        grid = r['grid']
        for end, ends in B.ENDPOINTS.items():
            data = {c:B.fixed(r, ends, B.FIXED[c]) for c in R.LABELS}
            observed = events(r['inside'].__getitem__, data, peaks(data))
            values = [R.trial(data[c], r['d'], r['inside']) for c in R.LABELS]
            u,v,m = values
            def repeat(k):
                return u[k]['win'] and v[k]['win']
            strict = u['distinct'] and v['distinct']
            np.testing.assert_array_equal(observed, [repeat('full'), repeat('control'), strict,
                   m['distinct'], strict and m['distinct'], repeat('direct'),repeat('paired')])
            exact, diff = coverage(grid-grid[0], r['d'][0], r['tol'], data)
            errors.append(diff)
            R.line(r['site'], end, 'Observed', *observed.astype(int))
            R.line(r['site'], end, 'Coverage', *[f'{x:.9g}' for x in exact])
    print(f'\nThe maximum absolute difference from a {N}-direction Cartesian midpoint '
          f'check was {max(errors):.9g}. Observed uses the inclusive original boundary.')


if __name__ == '__main__':
    report(P.records())
