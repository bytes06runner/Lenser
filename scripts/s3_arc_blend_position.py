"""D-351. Necessary location bounds with image- or trial-dependent mixtures."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_mean_gain_report as R


def bounds(scores, distance):
    """Rows are methods, with unchanged first. Ties never exclude a trial."""
    scores = np.asarray(scores)
    d = np.asarray(distance)
    if (scores.ndim!=2 or not scores.size or d.shape!=(scores.shape[1],)
            or not np.isfinite(scores).all() or not np.isfinite(d).all() or (d<0).any()):
        raise ValueError("invalid score grid")
    start = d[scores[0].argmax()]
    closer = d < start
    rival = scores[:,~closer]
    if not closer.any():
        return start,0,0,None,None
    candidates = scores[:,closer]
    # Best single rival's worst advantage across methods for each closer trial.
    margin = (rival[:,:,None]-candidates[:,None,:]).min(0).max(0)
    # Independent mixing across positions can use different extremes at each trial.
    gap = rival.min(0).max()-candidates.max()
    if gap > margin.min() + 1e-10:
        raise ValueError("inconsistent bounds")
    return start, int(closer.sum()), int((margin>0).sum()), float(margin.min()), float(gap)


def main():
    pairs,tol = R.samples()
    names = ("none","self","low","high",*R.G.ARMS)
    results = []
    for (g,s,site),pair in sorted(pairs.items()):
        z,base,d = pair[1]
        if d[0]>tol:
            continue
        scores = np.stack([R.R.score(z,base,k) for k in names])
        results.append((g,"AB"[s],site,*bounds(scores,d)))
    if not results:
        raise ValueError("no near sites")
    print("# Could adaptive mixtures put the peak closer?\n")
    print("D-351 · [Prior bound](P6_arc_blend_bound.md) · [Method](../research/P6_arc_bank_error.md)\n")
    print("Near injections on reused development sites. Start is distance in arcsec for unchanged "
          "disk scores. Positive gaps exclude a closer winner even before imposing control or "
          "signal requirements. A nonpositive image gap is inconclusive. Values use saved score units. "
          "No weights are learned and the known injection is used only for this bound.\n")
    print("Galaxy | Stream | Site | Start | Closer trials | Dominated | Image gap | Per-position gap")
    print("---|---|---|---:|---:|---:|---:|---:")
    for g,s,site,start,n,dom,img,pos in results:
        print(g,s,site,f"{start:.7f}",n,dom,*("N/A" if x is None else f"{x:.8g}" for x in (img,pos)),sep=" | ")
    print()
    for label,index in (("Image",-2),("Per-position",-1)):
        print(f"- {label} mixture blocked by a strict gap in "
              f"{sum(r[index] is not None and r[index]>0 for r in results)}/{len(results)} comparisons.")


if __name__=="__main__":
    main()
