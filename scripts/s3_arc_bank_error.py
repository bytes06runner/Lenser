"""D-343. Fixed-filter prediction across the D-338 small-halo disk."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_fine_disk as F
from lenser import arc_block, arc_bank_error as E

D, T = F.D, F.T
PATH = ROOT / "results/p6/s3_arc_bank_error_v1.json"


def inputs():
    plan, jobs, seed = F.inputs()
    doc = D.read_results(F.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc, F.__file__, seed) != plan:
        raise ValueError("wrong fine maps")
    plan.update(fine_sha256=D.file_sha256(F.PATH), constraint="joint covariance, all offsets",
                arms=["none", "self", "low", "high"], filter="D338 none")
    return plan, list(zip(jobs, doc["results"]["rows"], strict=True)), seed


def evaluate(image, site, ref, old, record, fine):
    state, keep, windows, (a, b), x, jac = T.reconstruct(image, site, ref, old)
    if state[0]["fit"]["final"]["vector_sha256"] != record["digest"]:
        raise ValueError("changed exterior")
    m = D.B.S.model
    pool = b | np.any(windows, axis=0)
    mapping = T.select(state, a, b, pool)
    D.B.D.check(mapping, record["disk"])
    held = a | pool
    if (held & keep).any() or (a & pool).any():
        raise ValueError("overlap")
    target = a[held]
    donors = F.M.selections(mapping, np.flatnonzero(held))
    if (donors["high"] & donors["low"]).any():
        raise ValueError("matched groups overlap")
    p, q, light = state[1]
    y = image.ravel()
    prior = D.P.precision(m.n, m.cfg["smooth_width"])
    mean, cov, op, _ = arc_block.predict((p + q).tocsr(), jac, prior, keep, held,
                                        np.where(keep, y, 0.), m.f.sky**2 + abs(light))

    def residual(values):
        return values[held] - op @ values[keep]

    meta = D.B.settings["meta"]["base"]
    grid = np.array(fine["grid"])
    np.testing.assert_allclose(grid, D.B.grid[site] + F.offsets(fine["step"], meta["config"]["localization"]))
    trials = residual(F.bank(m, x, state[0]["peak"], grid, meta))
    filters = np.linalg.solve(cov[np.ix_(target, target)], trials[target])
    observed = y[held] - mean
    outputs, gains = {}, {}
    for arm, exclude in (("high", "low"), ("low", "high")):
        donor = pool[held] & ~donors[exclude]
        adjust, gain, rank = E.predict(cov, target, donor, trials, observed)
        gains[arm] = (gain, donor)
        outputs[arm] = dict(prediction=(adjust @ filters).tolist(), pixels=int(donor.sum()), rank=rank)
    outputs["none"] = dict(prediction=np.zeros(len(grid)).tolist())
    outputs["self"] = dict(prediction=(residual(light)[target] @ filters).tolist())
    # Candidate counts are scored only after the predictions have been formed.
    scores = (observed[target, None] - .5 * trials[target])
    base = (scores * filters).sum(0)
    np.testing.assert_allclose(base, fine["arms"]["none"]["scores"], rtol=1e-7, atol=1e-7)

    def diagnose(cols):
        smooth, signal, noise = residual(cols[:, 1:]).T
        terms = np.vstack([v[target] @ filters for v in (smooth, signal, noise)])
        np.testing.assert_allclose(terms, fine["diagnostics"]["none"]["terms"], rtol=1e-7, atol=1e-7)
        for arm, info in outputs.items():
            retained = signal[target]
            if arm in gains:
                gain, donor = gains[arm]
                retained = retained - gain @ signal[donor]
            info["frozen"] = (retained @ filters).tolist()
        return dict(site=site, arms=outputs)
    return diagnose


def measure(job):
    (((((task, ref), old), trace), protected), prev), fine = job
    image, cols, _ = D.scene(task)
    identity = (task[1]["galaxy"], *task[2:5])
    for row in (old, trace, protected, prev, fine):
        if tuple(row[k] for k in ("galaxy", "scene", "stream", "digest")) != identity:
            raise ValueError("changed image")
    records = []
    for site, z, base, r, v in zip(task[-1], old["records"], ref["records"], trace["records"],
                                   fine["records"], strict=True):
        try:
            if site != r["site"] or site != v["site"]:
                raise ValueError("wrong disk")
            records.append(evaluate(image, site, base, z, r, v)(cols))
        except Exception as exc:
            records.append(dict(site=site, failure=type(exc).__name__, reason=str(exc)))
    return {**old, "records": records}


if __name__ == "__main__":
    D.run(*inputs(), PATH, __file__, measure, T.R.P.M.setup)
