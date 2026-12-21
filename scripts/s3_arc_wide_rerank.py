"""D-375. Re-rank D-361 wide cubic maps under fixed-fit simulator interventions."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_signed_bound as S

I = S.I
ARMS = ('both', 'noise only', 'smooth only', 'neither')


def scores(m, control=False):
    """Keep the simulated direct term and negative half-energy in every arm."""
    v = np.asarray(m['scores'], dtype=float)
    e = np.asarray(m['energy'], dtype=float)
    t = np.asarray(m['terms'], dtype=float)
    if (v.ndim != 1 or v.size < 2 or e.shape != v.shape or t.shape != (3, v.size)
            or np.any(e < 0) or not np.isfinite([*t, e, v]).all()):
        raise ValueError('invalid score components')
    b, s, n = t
    if control and np.any(s != 0):
        raise ValueError('control has signal')
    if np.any(t[:, e == 0] != 0):
        raise ValueError('zero template has nonzero projection')
    pure = s - .5*e
    reconstructed = pure+b+n
    I.B.F.close(reconstructed, v)
    if peaks(v, range(len(v))) != peaks(reconstructed, range(len(v))):
        raise ValueError('score closure changed peak')
    return (v, pure+n, pure+b, pure)


def interaction(m):
    a, b, c, d = m
    return None if None in m else (a-b)-(c-d)


def peaks(v, indices):
    best = max(v[k] for k in indices)
    return [int(k) for k in indices if I.compare(v[k], best) == 'tie']


def measure(v, d, j, tol):
    r = I.rank(v, j, d)
    keep = d <= tol
    r['rivals'] = peaks(v, [k for k in range(len(d)) if k != j])
    r['regional'] = (float(v[keep].max()-v[~keep].max())
                     if keep.any() and not keep.all() else None)
    r['inside'] = len(r['winners']) == 1 and r['distance'] is not None and r['distance'] <= tol
    return r


def fixed_rivals(arms, j, rivals):
    out = {}
    for k in rivals:
        margins = [float(v[j]-v[k]) for v in arms]
        I.B.F.close(interaction(margins), 0.)
        out[k] = margins
    return out


def key(r):
    return r['galaxy'], r['site'], r['stream']


def join(pairs, records):
    pending = {key(r): r for r in records}
    if len(pending) != len(records):
        raise ValueError('duplicate row')
    for k, c, i, y, j in pairs:
        if k not in pending:
            raise ValueError('unmatched pair')
        r = pending.pop(k)
        if j != (r['nearest'] if r['near'] else None):
            raise ValueError('changed eligibility')
        yield r, c, i, y
    if pending:
        raise ValueError('missing pair')


def analyze(r, c, inj, y, tol):
    d = np.asarray(r['distances'])
    j = r['nearest']
    if (d.shape != (len(y),) or not np.isfinite(d).all() or np.any(d < 0)
            or not np.isfinite(tol) or tol <= 0 or j != int(d.argmin())
            or sum(I.compare(x, d[j]) == 'tie' for x in d) != 1
            or r['near'] != (d[0] <= tol)):
        raise ValueError('invalid trial distances')
    controls, injections = scores(c, True), scores(inj)
    old = r['arms']['original']
    for name, v in [('control', controls[0]), ('injected', injections[0])]:
        I.D.B.D.check(I.rank(v, j, d), old[name])
    rebuilt = sum(np.asarray(inj['terms'])) - .5*np.asarray(inj['energy'])
    reference = measure(injections[0], d, j, tol)
    replay = measure(rebuilt, d, j, tol)
    if any(reference[k] != replay[k] for k in ('rank', 'rivals', 'winners', 'distance')):
        raise ValueError('changed ranking on component replay')
    obs = [measure(v, d, j, tol) for v in injections]
    for row, v in zip(obs, controls, strict=True):
        row['control'] = peaks(v, range(len(d)))
        row['maximum'] = float(v.max())
        row['increase'] = I.compare(v.max(), controls[0].max()) == '+'
        row['shared'] = len(row['winners']) == 1 and row['control'] == row['winners']

    # Bound indices come from exact D-374 comparisons on the archived scores.
    roles = {'observed': obs[0]['rivals']}
    if r['near']:
        constraints = S.constraints(inj['scores'], y, key(r), j)
        lo, hi, flat = S.bounds(constraints)
        if flat or not lo or not hi or lo[0] <= hi[0] or S.feasible(constraints):
            raise ValueError('failed D-374 contradiction replay')
        roles.update(lower=[lo[2][1]], upper=[hi[2][1]])
    rivals = sorted({k for v in roles.values() for k in v})
    return dict(label='/'.join(map(str, key(r))), j=j, near=r['near'], rows=obs,
                roles=roles, fixed=fixed_rivals(injections, j, rivals))


def read():
    stamp = I.D.file_sha256(I.PATH)
    pairs = S.read()  # Includes rerunning D-373, grid hashes and both scene digests.
    doc = I.D.read_results(I.PATH)
    if I.D.file_sha256(I.PATH) != stamp:
        raise ValueError('parent changed during replay')
    tol = doc['provenance']['config']['tolerance']
    results = [analyze(r, c, i, y, tol) for r, c, i, y in join(pairs, doc['results']['rows'])]
    if not results or not any(q['near'] for q in results):
        raise ValueError('empty nearby sample')
    return results, tol


def line(*values):
    print(*values, sep=' | ')


def ids(indices):
    return ','.join(map(str, indices))


def fmt(v):
    return 'N/A' if v is None else f'{v:.7g}'


def count(v):
    return f'{sum(v)}/{len(v)}'


def title(s):
    print('\n## '+s+'\n')


def report(data, tol):
    print('# D-375 · What moves the peak in the wide search?\n')
    print('[Protocol](../research/P6_D375_plan.md) · [Terms](../../results/p6/s3_arc_eligible_v1.json) · '
          '[Distances](../../results/p6/s3_arc_interference_v1.json) · '
          '[Rival definitions](P6_arc_signed_bound.md)\n')
    near = [r for r in data if r['near']]
    print(f"{len(data)} paired maps from {len({r['label'].split('/')[0] for r in data})} reused "
          f"development galaxies. {len(near)} nearby comparisons on "
          f"{len({r['label'].split('/')[0] for r in near})} galaxies. "
          f"Radius {tol:g} arcsec. Labels name the errors retained. Every map keeps its own "
          "noise-dependent fit, direct signal and template cost. No alarm cutoff. "
          "Tied peaks have no unique location and get no win.\n")
    print('Subset | Errors kept | Nearest | Inside radius | Shared unique peak | Tied injected | Tied control | Control peak increased')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for label, group in [('nearby', near), ('other', [r for r in data if not r['near']])]:
        if not group:
            continue
        for a, arm in enumerate(ARMS):
            q = [r['rows'][a] for r in group]
            line(label, arm, count([v['winners'] == [r['j']] for v, r in zip(q, group, strict=True)]),
                 count([v['inside'] for v in q]), count([v['shared'] for v in q]),
                 count([len(v['winners']) > 1 for v in q]), count([len(v['control']) > 1 for v in q]),
                 count([v['increase'] for v in q]))
    print('\nOther disks are centered outside the radius. Their nearest trial can be far from the '
          'injection. A control has no true halo location. Shared peaks compare trial indices only. '
          'Control increases are relative to both errors present, with no detection interpretation.')
    title('Nearby views by galaxy and stream')
    print('Galaxy | Stream | Errors kept | Nearest | Inside radius | Shared unique peak')
    print('---|---|---|---:|---:|---:')
    for g, stream in sorted({(r['label'].split('/')[0], r['label'].split('/')[-1]) for r in near}):
        group = [r for r in near if r['label'].split('/')[::2] == [g, stream]]
        for a, arm in enumerate(ARMS):
            line(g, stream, arm, count([r['rows'][a]['winners'] == [r['j']] for r in group]),
                 count([r['rows'][a]['inside'] for r in group]), count([r['rows'][a]['shared'] for r in group]))
    title('Paired rankings')
    print('All indices start at zero. Gap compares the nearest to the highest rival. Radius gap '
          'compares best inside to best outside, or N/A if either set is empty.\n')
    print('Galaxy/site/stream | Nearby | Errors kept | Control peak | Control index | Increased | Injected peak | Winner | Distance (arcsec) | Nearest | Rank | Rival | Gap | Radius gap | Nearest wins | Inside | Shared')
    print('---|---|---|---:|---|---|---:|---|---:|---:|---:|---|---:|---:|---|---|---')
    for r in data:
        for arm, v in zip(ARMS, r['rows'], strict=True):
            line(r['label'], r['near'], arm, fmt(v['maximum']), ids(v['control']), v['increase'],
                 fmt(v['peak']), ids(v['winners']), fmt(v['distance']), r['j'], v['rank'],
                 ids(v['rivals']), fmt(v['margin']), fmt(v['regional']),
                 v['winners'] == [r['j']], v['inside'], v['shared'])
    title('Interactions after re-ranking')
    print('Both minus noise only minus smooth only plus neither. A change of rival can give a '
          'nonzero interaction even though fixed-trial scores add linearly.\n')
    print('Galaxy/site/stream | Gap interaction | Radius gap interaction')
    print('---|---:|---:')
    for r in data:
        line(r['label'], *(fmt(interaction([v[name] for v in r['rows']])) for name in ('margin','regional')))
    title('Fixed rival check')
    print('Nearest minus the same rival throughout. Lower and upper identify D-374 bounds '
          'on nearby pairs. Interactions must vanish up to numerical precision.\n')
    print('Galaxy/site/stream | Role | Rival | Both | Noise only | Smooth only | Neither | Interaction')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for r in data:
        for k, gaps in r['fixed'].items():
            line(r['label'], ', '.join(name for name, indices in r['roles'].items() if k in indices),
                 k, *map(fmt, gaps), fmt(interaction(gaps)))


if __name__ == '__main__':
    report(*read())
