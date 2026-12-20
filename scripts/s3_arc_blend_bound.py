"""D-350. Necessary mixture conditions using archived score corrections only."""
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_mean_gain_report as R


def eliminate(rows, names):
    """Exclude a nonnegative weight only if a required contrast cannot offset its loss."""
    alive = list(names)
    log = []
    while alive:
        for label, terms in rows:
            if max(terms[k] for k in alive) > 0:
                continue
            removed = [k for k in alive if terms[k]<0]
            if removed:
                log.append((label, removed, min(-terms[k] for k in removed)))
                alive = [k for k in alive if k not in removed]
                break
        else:
            break
    return alive, log


def constraints(pairs,tol,names):
    rows = {"frozen":[], "paired":[], "control":[]}
    for (g,s,p),pair in sorted(pairs.items()):
        (ctrl,base,d),(inj,other,e) = pair[0], pair[1]
        np.testing.assert_array_equal(d,e)
        np.testing.assert_array_equal(base["grid"],other["grid"])
        def entry(scene,name,key,index):
            return Fraction(scene["arms"][name][key][index])
        j = int(np.argmax(base["arms"]["none"]["scores"]))
        site = f"{g} {'AB'[s]} {p}"
        # Nonnegative correction at the unadjusted maximum is necessary
        # for the corrected maximum to be no higher.
        rows["control"].append((site+" control", {k:entry(ctrl,k,"prediction",j) for k in names}))
        if d[0]<=tol:
            ix = int(np.argmin(d))
            rows["frozen"].append((site+" frozen", {
                k:entry(inj,k,"frozen",ix)-entry(inj,"none","frozen",ix) for k in names}))
            rows["paired"].append((site+" paired", {
                k:entry(ctrl,k,"prediction",ix)-entry(inj,k,"prediction",ix) for k in names}))
    return rows


def main():
    pairs,tol = R.samples()
    arms = ("none","self","low","high",*R.G.ARMS)
    names = [name for name in arms if name!="none"]
    rows = constraints(pairs,tol,names)
    print("# Can a single blend of the archived corrections satisfy the safety requirements?\n")
    print("D-350 · [D-343](P6_arc_bank_error.md) · [D-349](P6_arc_mean_gain.md) · "
          "[Method](../research/P6_arc_bank_error.md)\n")
    print("One set of nonnegative weights for every site, offset, exposure and scene. "
          "The unchanged score can take any remaining weight. Each condition requires a "
          "nonnegative change in the favorable direction. Control checks use just the "
          "original peak. Passing these necessary conditions would not establish localization.\n")
    print("Conditions | Rows | Corrections not ruled out")
    print("---|---:|---")
    for keys in (("frozen",),("paired",),("control",),("frozen","paired"),tuple(rows)):
        selected = [row for k in keys for row in rows[k]]
        alive,log = eliminate(selected,names)
        print(" + ".join(keys),len(selected),", ".join(alive) or "unchanged only",sep=" | ")
    print("\n## Elimination steps with all conditions\n")
    print("Each row has no favorable component remaining. Minimum loss is per unit weight "
          "among the newly excluded corrections. Exact signs use the archived values.\n")
    print("Galaxy, stream, site and check | Excluded | Minimum loss")
    print("---|---|---:")
    for label,removed,margin in log:
        print(label,", ".join(removed),f"{float(margin):.8g}",sep=" | ")
    print("\nThis is a bound on these saved maps only. It excludes neither new estimators "
          "nor rules that depend on the image. No weights were trained or used for decisions.")


if __name__=="__main__":
    main()
