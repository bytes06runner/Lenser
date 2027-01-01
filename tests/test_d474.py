"""D-474 preflight only. No jobs, scientific draws, renderer or fits."""
import inspect
import json
from fractions import Fraction
from copy import deepcopy

import numpy as np
import pytest

from scripts import s3_d474_account as a, s3_d474_worker as worker, s3_d474_cpu as cpu
from lenser import d473 as d, d471_guard

CFG, PREV, SPEC, INFO = a.read()
LEDGER = a.allowance(CFG)


def test_preflight():
    assert LEDGER["left"] == 30300 and LEDGER["gpu"] == 10800
    assert CFG["controls"]["sampling"] == [4,8]
    d471_guard._validate(SPEC)
    assert SPEC["sources"]["master"] != INFO["master"]
    role = INFO["roles"]
    assert [k for k in role if role[k]["authorized"]]==["fixture"]
    scope,all_keys=a.lineage.plan()
    assert scope["fixture_keys"]==INFO["fixture_keys"]
    assert sum(r["keys"] for r in role.values())==len(all_keys)
    assert set(k for block in scope["fixture_keys"] for k in block.values())<=all_keys
    assert all(json.loads(d.canonical(scope[k]))==INFO[k] for k in scope)
    assert set(s for pair in a.PARALLEL for s in pair)==set(range(16))
    assert a.PARALLEL[8:]==[(y,x) for x,y in a.PARALLEL[:8]]


def test_reference_and_dispatch():
    assert inspect.signature(worker.measure)==inspect.signature(d.measure)
    source=inspect.getsource(worker.measure).replace("    observe(g,trace)\n","").replace(
        "            del g.measure,g.maps\n","")
    assert source==inspect.getsource(d.measure)
    assert all(name not in inspect.getsource(worker) for name in
               ("d471_render","injection","fixture_keys","s3_d474_account"))
    assert a.check_batch is a.old.check_batch and a.resources is a.old.resources


def test_budget():
    exact=Fraction(31200-900-7200-3600,(640*2+128+16)*4)
    ceiling=int(exact*2*10**9)
    assert ceiling==LEDGER["max_joint_ns"] and float(exact)==LEDGER["limit_s"]
    for chunk in ("first","last"):
        for extra in (0,1):
            start=0
            finish=ceiling+extra
            edges=[{"committed":k} for k in range(4,20)]
            if chunk=="first":
                start=2-finish
                finish=20
            else:
                finish+=18
            run=dict(start=start,render_start=1,serial_start=2,serial_end=3,batches=[None]*16+edges)
            t=a.timing(LEDGER,run,finish)
            assert t["worst_ns"]==ceiling+extra
            assert t["fits_budget"] is (extra==0)
            assert sum(t["batches_ns"])+2==finish-start
    with pytest.raises(ValueError):
        a.timing(LEDGER,run,19)


def test_reject_duplicates_and_broken_role():
    blobs=[np.array([[i]],dtype="<f8").tobytes() for i in range(16)]
    with pytest.raises(ValueError):
        a.anonymous(blobs[:-1]+blobs[:1],1)
    images,roster=a.anonymous(blobs,1)
    assert (images,roster)==a.anonymous(blobs[::-1],1)
    row=dict(role="fixture",block=0,streams=INFO["fixture_keys"][0],passed=True,
             checks=dict.fromkeys(("centred_4x","centred_8x","pixel_area_4x","pixel_area_8x",
             "zero_mass_4x","zero_mass_8x","unit_flux","deflection","noise_moments","finite_images",
             "resolved","clean_4x","change_4x"),True),violations=[],clean_relative=[0,0],change_relative=0,
             unit_flux=1,deflection_relative=[0,0,0],image_sha256=roster["shaped"][:2],
             lens_sha256="lens",source_sha256="source",clean_sha256=["a","b"])
    used=set()
    def check(r,s):
        a.check_pair([images[0],images[1]],r,0,INFO,1,s,CFG["controls"])
    check(row,used)
    for r,seen in [(row,used),(dict(row,lens_sha256="source"),set()),
                   (dict(row,role="screen"),set()),(dict(row,deflection_relative=[0,0,.000101]),set()),
                   (dict(row,clean_relative=[0,.010001]),set()),(dict(row,change_relative=.10001),set())]:
        with pytest.raises(ValueError):
            check(r,seen)


def test_privacy():
    trace=dict(scores=dict(fp={"raw":"digest"},fp64le="private",peaks={"winner":7}))
    safe=cpu.redacted(dict(batches=[dict(jobs=[dict(trace=deepcopy(trace))])],
                           rejects={"S":dict(trace=deepcopy(trace))}))
    assert all(label not in d.canonical(safe) for label in (b"private",b"winner",b"fp64le"))


def test_private_moments_are_verified():
    a0=SPEC["baseline"]
    k=a0["subdivision"]
    n=a0["angles"]*k*((len(a0["radii_arcsec"])-1)*k+1)
    raw=np.arange(2*n,dtype="<f8").reshape(2,n)
    t={"digest":"u","continued":"v","terms":{"center":raw.flatten().tolist(),"robust":[1.]*(2*n)}}
    tr=dict(scores=d.unpack(raw,SPEC,PREV["checks"]),materialized=t,terms=d.digest(d.canonical(t)),
            attempts=[dict(vector_sha256=v) for v in ("u","v")])
    a.independent(tr,SPEC,PREV["checks"])
    t["terms"]["center"][-1]=-1
    with pytest.raises(ValueError,match="commitment"):
        a.independent(tr,SPEC,PREV["checks"])
    tr["terms"]=d.digest(d.canonical(t))
    with pytest.raises(ValueError,match="score"):
        a.independent(tr,SPEC,PREV["checks"])
    assert b"materialized" not in d.canonical(cpu.redacted(dict(batches=[dict(jobs=[dict(trace=tr)])])))


def test_live_ceiling(monkeypatch):
    w=cpu.Watch.__new__(cpu.Watch)
    w.ledger=LEDGER
    w.run={}
    w.batch_origin=1000
    monkeypatch.setattr(cpu,"clock",lambda:1001+LEDGER["max_joint_ns"])
    with pytest.raises(TimeoutError):
        w.sample()
    assert w.run["timeout_ns"]==LEDGER["max_joint_ns"]+1
