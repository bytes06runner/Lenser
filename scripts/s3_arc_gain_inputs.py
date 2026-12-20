"""D-348. Symmetric covariance versus bank changes inside the D-346 gain term."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_bank_factors as F

M, D = F.M, F.D
PATH = ROOT / "results/p6/s3_arc_gain_inputs_v1.json"


def inputs():
    plan, jobs, seed = F.inputs()
    doc = D.read_results(F.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc,F.__file__,seed) != plan:
        raise ValueError("wrong parent")
    plan.update(factor_sha256=D.file_sha256(F.PATH), gain_inputs=["covariance","bank"])
    return plan, list(zip(jobs,doc["results"]["rows"],strict=True)),seed


def decompose(filters, gains, residuals):
    """Each outer order contributes one bilinear form of the gain change."""
    g00,g01 = gains[0]
    g10,g11 = gains[1]
    covariance = ((g10-g00)+(g11-g01))/2
    bank = ((g01-g00)+(g11-g10))/2
    np.testing.assert_allclose(covariance+bank,g11-g00,atol=1e-10)
    def project(delta):
        a,b = filters
        x,y = residuals
        # Gain is first/last in two orders each, middle in the two mixed orders.
        return (a@(delta@(2*x+y)) + b@(delta@(x+2*y)))/6
    return np.stack([project(covariance),project(bank)])


def diagnose(images,site,records,ref):
    states = [M.mapping(image,site,*row,system=True) for image,row in zip(images,records,strict=True)]
    for left,right in zip(states[0][2:],states[1][2:],strict=True):
        np.testing.assert_array_equal(left,right)
    mid = np.mean(images,axis=0,dtype=np.float64).ravel()
    filters, covs, templates, targets, operators = zip(*(st[0] for st in states))
    np.testing.assert_array_equal(*targets)
    rows = []
    for _,donor,_,held,keep,_ in states:
        residuals = [mid[held][donor] - h[donor]@mid[keep] for h in operators]
        gains = [[M.B.E.protected_gain(c,targets[0],donor,t)[0] for t in templates] for c in covs]
        rows.append(decompose(filters,gains,residuals))
    parts = np.mean(rows,axis=0)
    np.testing.assert_allclose(parts.sum(0),ref["terms"][F.NAMES.index("gain")],atol=1e-7,rtol=1e-7)
    return dict(site=site,parts=parts.tolist())


def measure(job):
    (pair,parent),ref = job
    if any(parent[k]!=ref[k] for k in ("galaxy","stream")):
        raise ValueError("changed pair")
    items = [pair[j] for j in (0,1)]
    images = [D.scene(item[0])[0] for item in items]
    records = []
    for i,z in enumerate(ref["records"]):
        site = z["site"]
        try:
            rows = [[obj["records"][i] for obj in item[1:-1]] for item in items]
            if any(item[0][-1][i]!=site for item in items) or any(r.get("site",site)!=site for row in rows for r in row):
                raise ValueError("site")
            records.append(diagnose(images,site,rows,z))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=ref["galaxy"],stream=ref["stream"],records=records)


if __name__=="__main__":
    D.run(*inputs(),PATH,__file__,measure,M.T.R.P.M.setup)
