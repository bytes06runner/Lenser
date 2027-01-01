"""Offline registration invariants. No operator calls, RNGs or images."""
from fractions import Fraction
import inspect

import pytest

from scripts import s3_d475_account as a, s3_d475_cpu as cpu, s3_d475_projection as proj
from scripts import s3_d475_worker as worker, s3_d474_worker as original


def test_cold_receipt_and_projection():
    cfg,prev,_,info=a.read()
    r=a.smoke()
    assert r["complete"] and r["controller"]["threads"]==1
    assert r["projection"]=={k:a.d.digest(v) for k,v in proj.contents(prev,info["dependencies"]).items()}
    assert all("truth" not in p and "render" not in p and "lineage" not in p for p in r["projection"])
    assert worker.measure is original.measure
    assert a.independent is a.fixed.independent and a.check_pair is a.fixed.check_pair
    assert a.check_batch is a.old.check_batch and a.resources is a.old.resources
    assert cfg["controls"]==a.fixed.read()[0]["controls"]
    source=inspect.getsource(cpu)
    assert source.index("env.bootstrap(base)")<source.index("from lenser import")
    assert source.index("env.validate(")<source.index("images=render(")
    phase=inspect.getsource(cpu.Watch.phase)
    assert phase.index("environment.json")<phase.index('images[k]')
    assert "truth" not in phase and "env.command(" in inspect.getsource(cpu.Watch.start)


def test_manifest_and_history_addresses():
    _,_,spec,info=a.read()
    plan,keys=a.lineage.plan()
    _,past=a.lineage.old.plan()
    assert keys.isdisjoint(past) and len(past)==info["reserved_prior_keys"]
    assert all(info[k]==v for k,v in plan.items())
    assert len(keys)==64 and info["master"]!=spec["sources"]["master"]
    assert info["entry"]["role"]=="sanity" and len(info["groups"])==8
    assert a.PARALLEL[8:]==[(j,i) for i,j in a.PARALLEL[:8]]
    assert set(j for pair in a.PARALLEL for j in pair)==set(range(a.N))


def test_tightened_cost_exact():
    cfg=a.read()[0]
    ledger=a.allowance(cfg)
    seconds=30300-60-60-900
    exact=Fraction(seconds-3600-7200,(640*2+128+16)*4)
    assert ledger["left"]==seconds and ledger["gpu"]==10800
    assert ledger["limit_s"]==float(exact)
    cap=int(exact*2*a.NS)
    assert cap==ledger["max_joint_ns"] and a.within(ledger,cap)
    assert not a.within(ledger,cap+1)
    cfg["schedule"]["max_joint_ns"]+=1
    with pytest.raises(ValueError):
        a.allowance(cfg)
    for extra in (0,1):
        run=dict(start=0,render_start=1,serial_start=2,serial_end=3,
                 batches=[None]*16+[{"committed":k} for k in range(4,20)])
        t=a.timing(ledger,run,18+cap+extra)
        assert t["fits_budget"] is (extra==0)
        assert t["worst_ns"]==cap+extra and sum(t["batches_ns"])+2==18+cap+extra
    assert a.timing(ledger,run,20)["worst_ns"]==ledger["previous_ns"]


def test_fail_closed_on_missing_environment():
    r=a.smoke()
    run=dict(projection=r["projection"],directories=r["directories"],
             environment={"C":r["controller"],**{s:v["env"] for s,v in r["slots"].items()}})
    del run["environment"]["R"]
    with pytest.raises(ValueError,match="environment drift"):
        a.verify_environment(run)
    with pytest.raises(ValueError,match="pre-registration time"):
        a.validate_preliminary(r,dict(receipt=a.hashing.file_sha256(a.START),elapsed_ns=r["elapsed_ns"]),{})
