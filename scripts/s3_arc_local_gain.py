"""D-353. Local position constraints on donor score predictors."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_mean_gain as G
from lenser.arc_bank_error import local_weights

D, M = G.D, G.M
PATH = ROOT / "results/p6/s3_arc_local_gain_v1.json"
ARMS = ("trial","local_low","local_high")


def inputs():
    plan,jobs,seed = G.inputs()
    doc = D.read_results(G.PATH)
    if not doc["results"]["complete"] or D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError("changed partial protection archive")
    plan.update(partial_sha256=D.file_sha256(G.PATH), local=list(ARMS),
                local_rule="fixed center and unit-step axial slopes")
    return plan, list(zip(jobs,doc["results"]["rows"],strict=True)),seed


def evaluate(image,site,ref,old,trace,fine,parent):
    system,high,pool,held,keep,grid = M.mapping(image,site,ref,old,trace,fine,system=True)
    w,cov,bank,target,op = system
    low = pool & ~M.F.M.selections(trace["disk"],np.flatnonzero(held))["high"]
    if low.sum()!=high.sum() or (target & pool).any() or (keep & held).any():
        raise ValueError("changed masks")
    def residual(vec,mask):
        return vec[held][mask] - op[mask] @ vec[keep]
    outputs,operators = {},{}
    for name,donor in zip(ARMS,(high,low,high),strict=True):
        weights,ranks = local_weights(cov,target,donor,bank,w,grid,fine["step"],slopes=name!="trial")
        np.testing.assert_allclose(np.diag(weights @ bank[donor]),0.,atol=1.e-7)
        outputs[name] = dict(prediction=(weights @ residual(image.ravel(),donor)).tolist(),ranks=ranks)
        operators[name] = (weights,donor)
    def diagnose(signal):
        frozen = w @ residual(signal,target)
        np.testing.assert_allclose(frozen,parent["arms"]["none"]["frozen"],atol=1.e-7)
        for name,(weights,donor) in operators.items():
            outputs[name]["frozen"] = (frozen-weights @ residual(signal,donor)).tolist()
        return dict(site=site,arms=outputs)
    return diagnose


def measure(job):
    (((prior,fine),parent),soft) = job
    ((((task,ref),old),trace),_),_ = prior
    image,cols,_ = D.scene(task)
    for row in (old,trace,fine,parent,soft):
        if tuple(row[k] for k in ("galaxy","scene","stream","digest")) != (task[1]["galaxy"],*task[2:5]):
            raise ValueError("identity")
    records = []
    for site,*rows in zip(task[-1],*(z["records"] for z in (ref,old,trace,fine,parent)),strict=True):
        try:
            if any(z.get("site",site)!=site for z in rows):
                raise ValueError("site mismatch")
            records.append(evaluate(image,site,*rows)(cols[:,2]))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=parent["galaxy"],scene=parent["scene"],stream=parent["stream"],
                digest=parent["digest"],records=records)


if __name__=="__main__":
    D.run(*inputs(), PATH, __file__, measure, M.T.R.P.M.setup)
