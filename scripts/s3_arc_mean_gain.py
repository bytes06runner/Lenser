"""D-349. Partial protection using only disjoint image regions."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_bank_split as M

D = M.D
PATH = ROOT / "results/p6/s3_arc_mean_gain_v1.json"
ARMS = ("mean_only","soft_low","soft_high")


def inputs():
    plan,jobs,seed = M.B.inputs()
    doc = D.read_results(M.B.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc,M.B.__file__,seed)!=plan:
        raise ValueError("changed parent")
    plan.update(bank_sha256=D.file_sha256(M.B.PATH), partial=list(ARMS),
                rule="mean constraint plus uniform donor template covariance")
    return plan,list(zip(jobs,doc["results"]["rows"],strict=True)),seed


def evaluate(image,site,ref,old,trace,fine,parent):
    system, high, pool, held, keep, _ = M.mapping(image,site,ref,old,trace,fine,system=True)
    w,cov,bank,target,op = system
    low = pool & ~M.F.M.selections(trace["disk"],np.flatnonzero(held))["high"]
    if low.sum()!=high.sum() or (pool & target).any() or (keep & held).any():
        raise ValueError("donor or exterior mismatch")
    def residual(vector, donor):
        return vector[held][donor] - op[donor]@vector[keep]
    y = image.ravel()
    outputs = {}
    operators = {}
    for name,donor in zip(ARMS,(high,low,high),strict=True):
        gain = M.B.E.mean_gain(cov,target,donor,bank,scatter=name!="mean_only")
        weights = w @ gain
        change = gain @ bank[donor]
        np.testing.assert_allclose(change.mean(1),0.,atol=1e-7)
        outputs[name] = dict(prediction=(weights@residual(y,donor)).tolist(),
                             removed_power=float(np.mean(change**2)),
                             target_power=float(np.mean(bank[target]**2)))
        operators[name] = (weights,donor)
    if outputs["soft_high"]["removed_power"] > outputs["mean_only"]["removed_power"] + 1.e-9:
        raise ValueError("unexpected increase in expected template loss")
    hard,_ = M.B.E.protected_gain(cov,target,high,bank)
    np.testing.assert_allclose(w@hard@residual(y,high),parent["arms"]["high"]["prediction"],atol=1.e-7)

    def diagnose(signal):
        base = w @ residual(signal,target)
        np.testing.assert_allclose(base,parent["arms"]["none"]["frozen"],atol=1.e-7)
        for name,(weights,donor) in operators.items():
            outputs[name]["frozen"] = (base - weights@residual(signal,donor)).tolist()
        return dict(site=site,arms=outputs)
    return diagnose


def measure(job):
    ((prior,fine),parent) = job
    ((((task,ref),old),trace),_),_ = prior
    image,cols,_ = D.scene(task)
    for row in (old,trace,fine,parent):
        if tuple(row[k] for k in ("galaxy","scene","stream","digest")) != (task[1]["galaxy"],*task[2:5]):
            raise ValueError("identity")
    records = []
    for site,*rows in zip(task[-1],*(z["records"] for z in (ref,old,trace,fine,parent)),strict=True):
        try:
            if any(z.get("site",site)!=site for z in rows):
                raise ValueError("site")
            records.append(evaluate(image,site,*rows)(cols[:,2]))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=parent["galaxy"],scene=parent["scene"],stream=parent["stream"],
                digest=parent["digest"],records=records)


if __name__=="__main__":
    D.run(*inputs(),PATH,__file__,measure,M.T.R.P.M.setup)
