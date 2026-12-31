"""Policy, signatures, rejection paths and pure statistical/count identities only.

Never invoke the registered panel, model solve, QR, Guarded or scientific inputs in tests.
"""
import ast
import inspect

import pytest
import yaml
from scipy.stats import binom

from lenser import d472 as m, d472_decision as d
from scripts import s3_d472_cpu as cpu
from scripts.s3_d471_design import design
from scripts.s3_d472_budget import budget

CFG = cpu.policy()
SPEC = yaml.safe_load(cpu.PLAN.read_bytes())
ALT = yaml.safe_load(cpu.COST.read_bytes())["alternative"]
D = design(SPEC)


def test_interfaces_blind_and_reference_independent():
    assert list(inspect.signature(m.Predictor.predict).parameters)==["self","image","sites","spec","alt"]
    for name in ("d472","d472_reference"):
        tree = ast.parse((cpu.ROOT/f"src/lenser/{name}.py").read_text())
        modules = [n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        modules += [a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names]
        assert all(s.split(".")[0] in {"math","hashlib","json","numpy","scipy","dataclasses"} for s in modules)
        assert not any(isinstance(t,ast.Name) and t.id in {"open","exec","eval"} for t in ast.walk(tree))


def test_no_authority_for_science():
    assert CFG["runtime"]["gpu"]==0 and CFG["runtime"]["hard_seconds"]==900
    assert CFG["panel"]["namespace"]!=CFG["future"]["namespace"]!=SPEC["sources"]["namespace"]
    assert CFG["checks"]["atol"]==1e-8 and CFG["checks"]["rtol"]==1e-6
    assert CFG["training"] is CFG["science"] is CFG["future"]["registered"] is False
    assert tuple(SPEC["learning"]["methods"])==m.ARMS
    assert SPEC["learning"]["candidate"]=="paired"
    assert SPEC["baseline"]["banks"]==["both_fine","small_fine"]
    assert ALT["channels_per_scale"]*len(ALT["scales_psf_sigma"])==24


def test_independent_count_inversion():
    target = SPEC["decision"]
    tail = float(target["tail"])
    n,c = D["n"],D["c"]
    cap = float(target["armwise_false_alarm_cap"])
    assert binom.cdf(D["strict"]-1,c,cap)<=tail<binom.cdf(D["strict"],c,cap)
    assert binom.sf(D["loose"]-1,c,cap)<=tail<binom.sf(D["loose"]-2,c,cap)
    assert d.bounds(D["alarm"],n,tail)[1]<=cap<d.bounds(D["alarm"]+1,n,tail)[1]
    for gate,p in (("floor",target["absolute_recovery_floor"]),("lift",target["lift_probability_floor"])):
        assert d.bounds(D[gate]-1,n,tail)[0]<=float(p)<d.bounds(D[gate],n,tail)[0]
    assert D["tails"]*tail <= float(target["family_error"])
    # The same net count can have a different lower limit.
    assert d.paired_bound(D["gain"],0,n,target)["passes"]
    losses = (n-D["gain"])//2
    assert d.paired_bound(n-losses,losses,n,target)["lower"] < d.paired_bound(D["gain"],0,n,target)["lower"]
    assert not d.paired_bound(n//2,n//2,n,target,lift=True)["passes"]
    assert not d.paired_bound(D["gain"]-1,0,n,target)["passes"]
    assert d.paired_bound(0,0,n,target,lift=True)["passes"]
    assert d.calibration_maxima([-1.]*c,D)==(0.,0.)


@pytest.mark.parametrize("a,b,n", [(1,2,2),(-1,1,2),(0,0,0),(1.2,0,5)])
def test_invalid_counts(a,b,n):
    with pytest.raises(ValueError):
        d.paired_bound(a,b,n,SPEC["decision"])


def test_immutable_output(tmp_path, monkeypatch):
    path = tmp_path/"occupied"
    path.touch()
    monkeypatch.setattr(cpu,"OUT",path)
    monkeypatch.setattr(cpu,"git",lambda *args:b"tag")
    with pytest.raises(ValueError,match="consumed"):
        cpu.prereqs(CFG)


def test_ledger_sensitivity():
    ledger = dict(cpu_s=32400,gpu_s=10800,cpu_reserve=7200)
    def project(seconds,passed=True):
        row = dict(moments_s=.1,qr_s=.2,checks_s=.1,predict_s=.05,predictions={})
        w = dict(passed=passed,stage="done",cycles=[row]*2,
                 protected=[dict(seconds=seconds,complete=passed)]*4)
        return budget(SPEC,ALT,CFG,ledger,dict(worker=w,passed=passed,peak_bytes=1,scratch_bytes=2),
                      dict(complete=passed,wall_s=800,supervisor_peak=3,disk_bytes=4))
    good = project(1)
    assert not good["failures"] and good["remaining"]==31500 and good["gpu"]==10800
    assert good["learning_s"]==pytest.approx(4*(512*.4+D["fits"]/4*.05))
    assert good["estimated_s"]==good["learning_s"]+7200+4*D["fits"]
    assert "CPU envelope" in project(6)["failures"]
    assert "estimated_s" not in project(1,False)
    assert project(1,False)["failures"] and project(1,False)["attempted_guard_s"]==4
