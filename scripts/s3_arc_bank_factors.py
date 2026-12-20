"""D-346. Order-averaged decomposition of the D-345 fit contribution."""
import itertools
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_bank_split as M

D = M.D
PATH = ROOT / "results/p6/s3_arc_bank_factors_v1.json"
NAMES = ("filter", "gain", "exterior")


def inputs():
    plan, pairs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc, M.__file__, seed) != plan:
        raise ValueError("wrong split")
    plan.update(split_sha256=D.file_sha256(M.PATH), factors=list(NAMES))
    return plan, list(zip(pairs,doc["results"]["rows"],strict=True)), seed


def attribute(factors):
    """Average all six ordered telescoping paths, keeping the input and mask fixed."""
    values = {(i,j,k): factors[i][0] @ (factors[j][1] @ factors[k][2])
              for i,j,k in itertools.product((0,1),repeat=3)}
    paths = []
    for order in itertools.permutations(range(3)):
        x = [0,0,0]
        parts = [None]*3
        for index in order:
            before = values[tuple(x)]
            x[index] = 1
            parts[index] = values[tuple(x)]-before
        paths.append(parts)
    mean = np.mean(paths,axis=0)
    np.testing.assert_allclose(mean.sum(0),values[1,1,1]-values[0,0,0],atol=1e-7)
    return mean


def diagnose(images,site,records,ref):
    states = [M.mapping(image, site, *row) for image,row in zip(images,records,strict=True)]
    for a,b in zip(states[0][2:],states[1][2:],strict=True):
        np.testing.assert_array_equal(a,b)
    mid = np.mean(images,axis=0,dtype=np.float64).ravel()
    by_mask = []
    for _,donor,_,held,keep,_ in states:
        factors = []
        for build,*_ in states:
            w,g,h = build(donor,factors=True)
            factors.append((w,g,mid[held][donor]-h@mid[keep]))
        by_mask.append(attribute(factors))
    terms = np.mean(by_mask,axis=0)
    np.testing.assert_allclose(terms.sum(0),ref["terms"]["fit"],atol=1e-7,rtol=1e-7)
    return dict(site=site,terms=terms.tolist())


def measure(job):
    pair,parent = job
    items = [pair[j] for j in (0,1)]
    images = [D.scene(item[0])[0] for item in items]
    records = []
    for i,ref in enumerate(parent["records"]):
        site = ref["site"]
        try:
            rows = [[obj["records"][i] for obj in item[1:-1]] for item in items]
            if any(item[0][-1][i]!=site for item in items) or any(r.get("site",site)!=site for row in rows for r in row):
                raise ValueError("site")
            records.append(diagnose(images,site,rows,ref))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=parent["galaxy"],stream=parent["stream"],records=records)


if __name__=="__main__":
    D.run(*inputs(),PATH,__file__,measure,M.T.R.P.M.setup)
