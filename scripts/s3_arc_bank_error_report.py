"""D-343 report. Fixed target scores only, no search across different disks."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_bank_error as B

D = B.D


def samples():
    plan, jobs, seed = B.inputs()
    doc = D.read_results(B.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc, B.__file__, seed) != plan:
        raise ValueError("unverified run")
    tol = plan["meta"]["meta"]["base"]["config"]["localization"]
    pairs = {}
    for (job, fine), row in zip(jobs, doc["results"]["rows"], strict=True):
        ((((task, _), _), _), _), _ = job
        g, s, j = (row[k] for k in ("galaxy", "stream", "scene"))
        if any(fine[k] != row[k] for k in ("galaxy", "stream", "scene", "digest")):
            raise ValueError("wrong exposure")
        for z, base in zip(row["records"], fine["records"], strict=True):
            if z["site"] != base["site"] or set(z["arms"]) != set(plan["arms"]):
                raise ValueError("wrong site or arms")
            dist = np.linalg.norm(np.asarray(base["grid"]) - task[1]["position"], axis=1)
            key = (g, s, z["site"])
            pair = pairs.setdefault(key, {})
            if j in pair:
                raise ValueError("duplicate")
            pair[j] = (z, base, dist)
    return pairs, tol, plan["arms"]


def score(z, base, arm):
    return np.array(base["arms"]["none"]["scores"]) - z["arms"][arm]["prediction"]


def comparison(pair, arm):
    (c, x, d), (i, y, other) = pair[0], pair[1]
    np.testing.assert_array_equal(d, other)
    np.testing.assert_array_equal(x["grid"], y["grid"])
    a, b = score(c, x, arm), score(i, y, arm)
    smooth = np.array(x["diagnostics"]["none"]["terms"][0])
    error = smooth - c["arms"][arm]["prediction"]
    nearest = d.argmin()
    return np.array([np.mean((error[1:]-error[0])**2), a.max(), d[b.argmax()],
                     i["arms"][arm]["frozen"][nearest], b[nearest]-a[nearest]])


def main():
    pairs, tol, arms = samples()
    groups = sorted({k[:2] for k in pairs})
    near = np.array([pair[1][2][0] <= tol for pair in pairs.values()])
    if not near.any():
        raise ValueError("no near comparisons")
    values, mse = {}, {}
    for arm in arms:
        values[arm] = np.array([comparison(pair, arm) for pair in pairs.values()])
        mse[arm] = np.array([np.mean([v[0] for k, v in zip(pairs, values[arm], strict=True)
                                      if k[:2] == group]) for group in groups])
    def count(b):
        return f"{b.sum()}/{b.size}"
    def checks(a):
        v, ref = values[a], values["none"]
        return (v[:, 1] <= ref[:, 1], v[near, 2] < ref[near, 2],
                v[near, 3] >= ref[near, 3], v[near, 4] >= ref[near, 4])
    wins = np.all([mse["high"] < mse[a] for a in arms if a != "high"], axis=0)
    passed = wins.all() and all(b.all() for b in checks("high"))
    print("# Predicting reconstruction error across small-halo positions\n")
    print("D-343 · [Predictions](../../results/p6/s3_arc_bank_error_v1.json) · "
          "[Base maps](../../results/p6/s3_arc_fine_disk_v1.json) · [Method](../research/P6_arc_bank_error.md)\n")
    print(f"High-overlap screen **{'pass' if passed else 'fail'}**. Control error lower than every "
          f"alternative in {count(wins)} galaxy and exposure groups. Development diagnostics only.\n")
    print("All comparisons below use unchanged disk-only scores as baseline. Peak counts all control disks. "
          "Distance, frozen response and refit change use nearby injections. The latter two compare signed "
          "scores at the trial nearest to the injection. Equal counts as preserved, not closer.\n")
    print("Method | Lower smooth MSE | Control peak no higher | Winner closer | Frozen preserved | Refit preserved")
    print("---|---:|---:|---:|---:|---:")
    for a in arms[1:]:
        print(a, count(mse[a] < mse["none"]), *map(count, checks(a)), sep=" | ")
    print("\n## Control mean squared error of signed offset contrasts\n")
    print("Galaxy | Stream | " + " | ".join(arms))
    print("---|---|" + "|".join(["---:"]*len(arms)))
    for idx, (g, s) in enumerate(groups):
        print(g, "AB"[s], *(f"{mse[a][idx]:.7f}" for a in arms), sep=" | ")
    print("\n## Near sites by method\n")
    print("Distances in arcsec. The same simulated galaxies and sites recur. "
          "Peak is the maximum local control score, not a thresholded alarm.\n")
    print("Galaxy | Stream | Site | Method | Peak | Distance | Frozen | Refit change")
    print("---|---|---|---|---:|---:|---:|---:")
    for idx, (g,s,p) in enumerate(pairs):
        if near[idx]:
            for a in arms:
                print(g, "AB"[s], p, a, *(f"{v:.7f}" for v in values[a][idx,1:]), sep=" | ")


if __name__ == "__main__":
    main()
