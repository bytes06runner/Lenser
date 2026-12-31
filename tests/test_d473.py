"""Offline scheduling policy and fault tests. No workers, panel or detector."""
from copy import deepcopy
from fractions import Fraction
import inspect
import numpy as np
import pytest

from lenser import d473 as d, hashing
from scripts import s3_d473_account as a
from scripts import s3_d473_cpu as cpu

CFG, PREV, SPEC = a.read()
LEDGER = a.allowance(CFG,PREV)
LIM = PREV["checks"]


def test_registration():
    assert CFG["gpu"]==0 and not CFG["training"] and not CFG["science"]
    assert CFG["runtime"]["retries"]==0 and CFG["external_inputs"]==[]
    assert CFG["schedule"]["concurrent"] == [[0,1],[2,3],[1,0],[3,2]]
    assert list(inspect.signature(d.measure).parameters)==["blob","spec","lim","trace"]
    assert SPEC["baseline"]["banks"]==["both_fine","small_fine"]
    assert (LIM["atol"],LIM["rtol"],LIM["separation"])==(1.e-8,1.e-6,4)
    assert (CFG["runtime"]["wall_seconds"], LEDGER["left"],LEDGER["gpu"])==(300,31200,10800)
    assert a.sources()[2] and len(a.sources()[0])==47 and len(a.sources()[1])==32


def test_timing_integer_boundary_and_setup():
    exact = Fraction(31500-300-7200-3600,(128+2*640+16)*2*2)
    assert float(exact)==LEDGER["limit_s"]
    ns = int(exact *2 *a.NS)
    for plus in (0,1):
        w = ns+plus
        for start, finish, expected in [(0,w+50,True),(0,w+159,plus==0),(100-w,w+50,plus==0)]:
            t = a.timing(LEDGER,[150,151,159,160],start,50,100,finish)
            assert t["fits_budget"] is expected
            assert sum(t["batches_ns"])==finish-start-50
    with pytest.raises(ValueError):
        a.timing(LEDGER,[115,116,116,120],0,50,100,150)


@pytest.mark.parametrize("key", ["rss_sample","peak_sum","disk","cpu"])
def test_resources_exclusive(key):
    t = dict(rss_sample=5,peak_sum=6,disk=4,cpu=.1)
    cap = dict(rss_sample=4*10**9,peak_sum=4*10**9,disk=4*10**9-LEDGER["storage"],cpu=600)
    t[key]=cap[key]-1
    a.resources(t,CFG,LEDGER)
    t[key]+=1
    with pytest.raises(ValueError):
        a.resources(t,CFG,LEDGER)


def test_immutable_transfer_collision():
    temps = {k:np.full((3,3),float(k)).tobytes() for k in range(4)}
    rows = a.manifest(temps,3,set(),set())
    for key in ("images","shaped"):
        with pytest.raises(hashing.LeakageError):
            a.manifest(temps,3,set(),{rows[key][2]})
    temps[3] = temps[1]
    with pytest.raises(ValueError):
        a.manifest(temps,3,set(),set())


def test_exclusive_checkpoint(tmp_path):
    path = tmp_path/"control.out"
    cpu.put(path,b"original")
    with pytest.raises(ValueError):
        cpu.put(path,b"replaced")
    assert path.read_bytes()==b"original"


def test_peaks_and_signed_zero():
    assert d.peaks(np.array([-3.,-2.]),LIM)["choice"] is None
    assert d.peaks(np.array([1.,1.]),LIM)==dict(top=1.,second=1.,leaders=[0,1],positive=True,choice=None)
    assert d.peaks(np.array([0.,1.]),LIM)["choice"]==1
    assert d.canonical(-0.)!=d.canonical(0.)
    assert d.wire(np.array([-0.]),(1,))!=d.wire(np.array([0.]),(1,))
    for arr in ([0.,1e-9],[-1.,-1.-1e-9],[1.,1.+1e-9]):
        with pytest.raises(ValueError):
            d.peaks(np.array(arr),LIM)


@pytest.mark.parametrize("bad", [np.zeros(3,dtype="f"),np.full(3,np.nan),np.full(3,np.inf),np.zeros(4)])
def test_invalid_scores(bad):
    with pytest.raises(ValueError):
        d.wire(bad,(3,))


def trial():
    # Use old solver diagnostic dictionaries only. No image or solver calls.
    return a.results_io.read_results(a.ROOT/"results/p6/s3_d472_cpu_v1.json")[
        "results"]["worker"]["protected"][0]["attempts"]


def test_reject_missing_and_invalid_attempts():
    rows = trial()
    assert set(d.history(rows,4))=={"source","detector"}
    for bad in ([],rows[1:],rows[:-1],rows[::-1],rows+rows):
        with pytest.raises(ValueError):
            d.history(bad,4)
    for j in range(len(rows)):
        for key,value in (("accepted",False),("status",False),("jac_sha256","")):
            bad = deepcopy(rows)
            bad[j][key]=value
            with pytest.raises(ValueError):
                d.history(bad,4)
    rows[3]["cost"]=rows[2]["cost"]
    with pytest.raises(ValueError,match="discarded"):
        d.history(rows,4)


def test_mock_batch_invariants(monkeypatch):
    monkeypatch.setattr(d,"validate",lambda x,*rest:d.canonical(x))
    jobs=[dict(slot=s, pid=k+1,index=k,received=0,start=k+1,end=6,trace=k,digest=d.digest(d.canonical(k)))
          for k,s in enumerate("LR")]
    meta = dict(images=["a","b"])
    def check(record):
        a.check_batch(record,[("L",0),("R",1)],dict(a=b"0",b=b"1"),meta,SPEC,LIM,"grid")
    record = dict(jobs=jobs,pids=dict(L=1,R=2),dispatch=0,received=7)
    check(record)
    for change in (dict(index=1),dict(pid=2),dict(end=2),dict(digest=""),dict(slot="R"),
                   dict(trace=1,digest=d.digest(b"1"))):
        bad=deepcopy(record)
        bad["jobs"][0].update(change)
        with pytest.raises(ValueError):
            check(bad)
    with pytest.raises(ValueError):
        check(dict(record,jobs=jobs[:1]))


def test_terminal_resource_collection(monkeypatch,tmp_path):
    from types import SimpleNamespace
    import io
    row=dict(peak=12,cpu=0.)
    slot=tmp_path/"S"
    slot.mkdir()
    for name in ("stdout","stderr"):
        (slot/name).touch()
    proc=SimpleNamespace(pid=100,returncode=None,stdin=io.BytesIO())
    monkeypatch.setattr(cpu,"PRIVATE",tmp_path)
    monkeypatch.setattr(cpu.os,"killpg",lambda pid,sig:None)
    monkeypatch.setattr(cpu.os,"wait4",lambda pid,flags:
                        (100,9,SimpleNamespace(ru_maxrss=101,ru_utime=3.,ru_stime=2.)))
    cpu.terminate(proc,"S",row)
    assert row==dict(exit=-9,peak=101,cpu=5.,stdout=0,stderr=0) and proc.stdin.closed


def test_resource_peaks_include_overlapping_phases(monkeypatch):
    from types import SimpleNamespace
    w=object.__new__(cpu.Watch)
    w.roster=dict(S=dict(peak=200,cpu=2),L=dict(peak=150,cpu=4),R=dict(peak=80,cpu=1))
    w.pre=SimpleNamespace(ru_maxrss=10,ru_utime=.25,ru_stime=.75)
    monkeypatch.setattr(cpu,"usage",lambda:SimpleNamespace(ru_maxrss=5,ru_utime=1.,ru_stime=1.))
    monkeypatch.setattr(cpu,"disk",lambda:1)
    w.peak=w.space=w.samples=1
    result=w.charge()
    assert result["peak_sum"]==235 and result["cpu"]==10


def test_stops_on_first_expensive_batch(monkeypatch):
    import io
    from types import SimpleNamespace
    w=object.__new__(cpu.Watch)
    w.ledger=LEDGER
    w.live={s:(SimpleNamespace(pid=i,stdin=io.BytesIO()),None) for i,s in enumerate("LR")}
    w.run=dict(batches=[],serial_start=cpu.START+1,serial_end=cpu.START+100,manifest={},grid="",
               startup_ns={})
    monkeypatch.setattr(w,"start",lambda s:None)
    monkeypatch.setattr(w,"until",lambda *args:None)
    monkeypatch.setattr(a,"check_batch",lambda *args:None)
    monkeypatch.setattr(cpu,"put",lambda *args:None)
    monkeypatch.setattr(cpu,"clock",lambda:cpu.START+8*a.NS)
    monkeypatch.setattr(cpu.Path,"read_bytes",lambda path:d.canonical(dict(slot=path.parent.name)))
    with pytest.raises(ValueError,match="concurrent batch cost"):
        w.phase("LR",CFG["schedule"]["concurrent"],dict(enumerate([None]*4)),{},None,None)
    assert len(w.run["batches"])==1
