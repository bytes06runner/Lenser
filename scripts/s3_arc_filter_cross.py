"""D-369. Hold the signed control error fixed while exchanging search filters."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_supply_report as V

S, D, F = V.S, V.D, V.F
M = S.A.M
PATH = ROOT/'results/p6/s3_arc_filter_cross_v1.json'
CELLS = ('AA', 'AB', 'BA', 'BB')
EFFECTS = ('mean', 'pattern', 'weights', 'interaction')
ARMS = ('padded', 'rays', 'centered', 'light')


def inputs():
    plan, jobs, seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, S.__file__, seed) != plan:
        raise ValueError('invalid D-368')
    work = []
    seen = set()
    for (pair, native, ref), row in zip(jobs, doc['results']['rows'], strict=True):
        z, = row['records']
        V.metrics(z, ref, native)
        key = row['galaxy'], z['site']
        if key in seen or key[0] != pair[0][0][0][1]['galaxy']:
            raise ValueError('wrong or duplicate disk')
        seen.add(key)
        work.append((pair, native, z))
    plan.update(supply_sha256=D.file_sha256(S.PATH), filter_cells=list(CELLS),
                filter_effects=list(EFFECTS), analysis_arms=list(ARMS),
                filter_order='pattern then predictive covariance')
    return plan, work, seed


def patterns(state):
    lower = state['lower']
    F.close(lower @ lower.T, state['cov'])
    if not np.all(np.diag(lower) > 0) or np.any(np.triu(lower, 1)):
        raise ValueError('invalid covariance factor')
    def diff(t):
        return t[:,1:] - t[:,:1]
    u = lower @ diff(state['templates'])
    F.close(u, diff(state['raw']))
    return u


def crossed(states, residuals):
    """Shape (cell, arm, noncentral offset). Input residuals are in counts."""
    if len(states) != 2 or residuals.ndim != 2 or not np.isfinite(residuals).all():
        raise ValueError('invalid inputs')
    u = [patterns(s) for s in states]
    if u[0].shape != u[1].shape or not u[0].shape[1]:
        raise ValueError('invalid offsets')
    cells = []
    for template in u:
        for s in states:
            def white(v):
                return solve_triangular(s['lower'], v, lower=True)
            q = white(residuals.T).T @ white(template)
            F.close(q, np.linalg.solve(s['cov'], residuals.T).T @ template)
            cells.append(q)
    return np.stack(cells)


def validate(cells, reference):
    if (cells.ndim != 3 or cells.shape[:2] != (len(CELLS),len(S.ARMS))
            or not cells.shape[2] or not np.isfinite(cells).all()):
        raise ValueError('invalid cells')
    F.close(cells[[0,3]], reference['banks'])
    flat = cells.reshape(4,-1)
    effects = F.effects(flat)
    F.close(flat[0]-flat[3], 2*(effects[1]+effects[2]))
    return effects.reshape(cells.shape)


def measure(job):
    pair, native, z = job
    states = [M.frozen(item, with_filters=True) for item in pair]
    F.matched(*states)
    D.B.D.check([s['state'] for s in states], native['states'])
    a = states[0]
    h = a['held']
    if (M.digest(a['keep'],h) != native['support'] or M.digest(a['grid']) != native['grid']
            or M.digest(a['mean']) != native['mean'] or a['optics'] != native['optics']
            or a['sky'] != native['sky']):
        raise ValueError('changed reference')
    sd = np.sqrt(abs(a['mean'][h]) + a['sky']**2)
    anchors = []
    for ref in z['anchors']:
        cells = crossed(states, np.asarray(ref['pixel'])*sd)
        effects = validate(cells, ref)
        anchors.append(dict(cells=cells.tolist(), effects=effects.tolist()))
    info = [dict(state=s['state'], covariance=M.digest(s['cov']),
                 raw=M.digest(s['raw']), diagonal=np.quantile(s['cov'].diagonal(),[0,.5,1]).tolist())
            for s in states]
    row = dict(site=z['site'], anchors=anchors, filters=info,
               support=native['support'], grid=native['grid'])
    return dict(galaxy=pair[0][0][0][1]['galaxy'], records=[row])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, S.A.E.R.T.R.P.M.setup)
