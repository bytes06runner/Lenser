"""D-345. Fixed donors and symmetric attribution of D-343 correction changes."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_bank_error as B

D, F, T = B.D, B.F, B.T
PATH = ROOT / "results/p6/s3_arc_bank_split_v1.json"


def inputs():
    plan, jobs, seed = B.inputs()
    doc = D.read_results(B.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc, B.__file__, seed) != plan:
        raise ValueError("wrong parent")
    plan.update(error_sha256=D.file_sha256(B.PATH), split="symmetric image then fit/mask", candidate="pool")
    pairs = {}
    for ((job, fine), result) in zip(jobs, doc["results"]["rows"], strict=True):
        ((((task, ref), old), trace), _), _ = job
        g, j, s = task[1]["galaxy"], task[2], task[3]
        if any((g,j,s,task[4]) != tuple(r[k] for k in ("galaxy","scene","stream","digest"))
               for r in (result, fine, trace, old)):
            raise ValueError("image")
        pair = pairs.setdefault((g,s), {})
        if j in pair:
            raise ValueError("duplicate")
        pair[j] = (task, ref, old, trace, fine, result)
    if any(set(p) != {0,1} for p in pairs.values()):
        raise ValueError("missing pair")
    return plan, list(pairs.values()), seed


def mapping(image, site, ref, old, trace, fine, *, system=False):
    state, keep, windows, (a,b), x, jac = T.reconstruct(image, site, ref, old)
    if state[0]["fit"]["final"]["vector_sha256"] != trace["digest"]:
        raise ValueError("fit")
    pool = b | np.any(windows, axis=0)
    held = a | pool
    if (a & pool).any() or (keep & held).any():
        raise ValueError("overlap")
    match = T.select(state,a,b,pool)
    D.B.D.check(match, trace["disk"])
    chosen = pool[held] & ~F.M.selections(match, np.flatnonzero(held))["low"]
    m = D.B.S.model
    p,q,light = state[1]
    prior = D.P.precision(m.n, m.cfg["smooth_width"])
    _,cov,op,_ = B.arc_block.predict((p+q).tocsr(),jac,prior,keep,held,
                                      np.where(keep,image.ravel(),0.),m.f.sky**2+abs(light))
    grid = np.asarray(fine["grid"])
    meta = D.B.settings["meta"]["base"]
    t = F.bank(m,x,state[0]["peak"],grid,meta)
    t = t[held]-op@t[keep]
    target = a[held]
    filters = np.linalg.solve(cov[np.ix_(target,target)],t[target])

    if system:
        return (filters.T, cov, t, target, op), chosen, pool[held], held, keep, grid

    def build(donor, *, factors=False):
        if np.any(donor & target):
            raise ValueError("target reused")
        gain, rank = B.E.protected_gain(cov,target,donor,t)
        if factors:
            return filters.T, gain, op[donor]
        weights = filters.T @ gain
        def apply(values):
            return weights @ (values[held][donor]-op[donor]@values[keep])
        return apply, rank
    return build, chosen, pool[held], held, keep, grid


def split(cross, direct, shot):
    """cross[fitted state, donor choice, image, trial] predicts the subtracted term."""
    if cross.shape[:3] != (2,2,2) or not np.isfinite(cross).all():
        raise ValueError("invalid endpoints")
    mid = cross.mean(2)
    fit = (mid[1]-mid[0]).mean(0)
    mask = (mid[:,1]-mid[:,0]).mean(0)
    change = cross[1,1,1] - cross[0,0,0]
    np.testing.assert_allclose(change,direct+shot+fit+mask,atol=1e-7,rtol=1e-7)
    return dict(direct=direct.tolist(), shot=shot.tolist(), fit=fit.tolist(),
                mask=mask.tolist(), change=change.tolist())


def evaluate(images, cols, site, records):
    states = [mapping(image,site,*row[:-1]) for image,row in zip(images,records,strict=True)]
    for left,right in zip(states[0][2:],states[1][2:],strict=True):
        np.testing.assert_array_equal(left,right)
    # Operational predictions depend only on the corresponding exposure.
    pool_ops = [st[0](st[2]) for st in states]
    pool_scores = [fn(img.ravel()) for (fn,_),img in zip(pool_ops,images,strict=True)]
    # All cross-scene quantities below are diagnostics.
    np.testing.assert_array_equal(cols[0][:,1],cols[1][:,1])
    images_and_changes = np.column_stack([cols[0][:,0],cols[1][:,0],cols[1][:,2],
                                          cols[1][:,3]-cols[0][:,3]])
    mixed = np.array([[st[0](other[1])[0](images_and_changes).T for other in states] for st in states])
    for j,row in enumerate(records):
        np.testing.assert_allclose(mixed[j,j,j],row[-1]["arms"]["high"]["prediction"],atol=1e-7,rtol=1e-7)
    direct, shot = (mixed[0,0,2:]+mixed[1,1,2:])/2
    terms = split(mixed[:,:,:2],direct,shot)
    pool = []
    for j,(fn,rank) in enumerate(pool_ops):
        base = records[j][-1]["arms"]["none"]["frozen"]
        frozen = np.asarray(base) - fn(cols[j][:,2])
        pool.append(dict(prediction=pool_scores[j].tolist(), frozen=frozen.tolist(), rank=rank))
    return dict(site=site, pool=pool, terms=terms)


def measure(pair):
    items = [pair[j] for j in (0,1)]
    tasks = [item[0] for item in items]
    scenes = [D.scene(task) for task in tasks]
    images,cols,_ = zip(*scenes)
    records = []
    for i,site in enumerate(tasks[0][-1]):
        try:
            rows = [[obj["records"][i] for obj in item[1:]] for item in items]
            if site != tasks[1][-1][i] or any(r.get("site",site)!=site for row in rows for r in row):
                raise ValueError("site")
            records.append(evaluate(images,cols,site,rows))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=tasks[0][1]["galaxy"],stream=tasks[0][3],records=records)


if __name__ == "__main__":
    D.run(*inputs(), PATH, __file__, measure, T.R.P.M.setup)
