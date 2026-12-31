"""D-473 shared policy, independent archive checks and integer cost arithmetic."""
from pathlib import Path
import yaml

from lenser import d473 as d, results_io, hashing
from lenser.d473 import require

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT/"logs/private/d473_schedule_v1"
OUT = ROOT/"results/p6/s3_d473_cpu_v1.json"
POLICY = ROOT/"configs/p6_s3_d473_cpu_v1.yaml"
SPEC = ROOT/"configs/p6_s3_d471_proposal_v1.yaml"
PREV = ROOT/"configs/p6_s3_d472_cpu_v1.yaml"
TAG = "d473-cpu-schedule-v1"
NS = 10**9


def read():
    cfg = yaml.safe_load(POLICY.read_bytes())
    rt = cfg["runtime"]
    require(cfg["registration"] == TAG and cfg["scope"] == "single_cpu_scheduling_check"
            and cfg["training"] is cfg["science"] is False and cfg["gpu"] == 0
            and cfg["holdout"] == "sealed" and cfg["external_inputs"] == []
            and rt["workers"] == 2 and rt["threads"] == 1 and rt["retries"] == 0
            and rt["wall_seconds"] == 300 and rt["cpu_seconds"] == 600
            and rt["peak_bytes"] == rt["disk_bytes"] == 4_000_000_000, "scope")
    prev = yaml.safe_load(PREV.read_bytes())
    for path, sha in {**cfg["pins"], **prev["inherit"]}.items():
        require(hashing.file_sha256(ROOT/path)==sha, "input drift")
    spec = yaml.safe_load(SPEC.read_bytes())
    require(rt["inherit_environment"] == prev["registration"] and
            cfg["namespace"] not in (prev["panel"]["namespace"], prev["future"]["namespace"],
                                      spec["sources"]["namespace"]), "namespace")
    require(cfg["schedule"]["serial"] == [[0],[1],[2],[3]] and
            cfg["schedule"]["concurrent"] == [[0,1],[2,3],[1,0],[3,2]], "schedule")
    return cfg, prev, spec


def sources():
    old = results_io.read_results(ROOT/"results/p6/s3_d472_cpu_v1.json")["results"]["worker"]
    ready = yaml.safe_load((ROOT/"configs/p6_s3_d471_readiness_v1.yaml").read_bytes())
    former = results_io.read_results(ROOT/"results/p6/s3_d471_mac_fixture_v1.json")["results"]
    raw = set(old["inputs"].values()) | {ready["input_sha256"]["matrix"]}
    typed = {x for a in former["render"] for k in ("clean_sha256","image_sha256") for x in a[k]}
    require(len(raw)==47 and len(typed)==32 and old["sites"]==ready["input_sha256"]["grid"],
            "incomplete exclusions")
    return raw, typed, old["sites"]


def manifest(images, n, raw, typed):
    import numpy as np
    require(set(images)==set(range(4)), "identity set")
    ids = [d.digest(images[k]) for k in range(4)]
    shaped = [hashing.array_sha256(np.frombuffer(images[k],"<f8").reshape(n,n)) for k in range(4)]
    require(len(set(ids))==len(set(shaped))==4, "duplicate")
    hashing.assert_disjoint({"past":raw|typed, "new":ids+shaped})
    return dict(images=ids, shaped=shaped)


def allowance(cfg, prev):
    review = results_io.read_results(ROOT/"results/p6/s3_d472_review_v1.json")["results"]
    plan, proposal = review["plan"], review["proposal"]
    debit = cfg["runtime"]["wall_seconds"]
    left = plan["remaining"]-debit
    room = left-plan["reserve"]-plan["learning_ceiling"]
    mult = prev["cost"]["scale_factor"]*prev["cost"]["scoring_passes"]
    units = plan["design"]["fits"]*mult
    require(debit==proposal["reservation_s"] and room==proposal["guard_room_s"]
            and room/units==proposal["seconds_per_image"] and
            plan["gpu"]==10800 and plan["failures"]==["CPU envelope"], "ledger")
    return dict(debit=debit, left=left, gpu=plan["gpu"], reserve=plan["reserve"],
                learning=plan["learning_ceiling"], room=room, units=units,
                previous_s=plan["guard_s"]/units, limit_s=room/units,
                storage=plan["images_bytes"]+plan["scores_bytes"]+plan["transfer_scratch_allowance"])


def within(ledger, batch_ns):
    return 0 < batch_ns*ledger["units"] <= ledger["room"]*2*NS


def timing(ledger, edges, start, serial_start, serial_end, finish):
    """No gaps. Charge everything except the independent serial reference."""
    require(len(edges)==4 and start<serial_start<serial_end<edges[0]<edges[1]<edges[2]<edges[3]<finish,
            "clock ordering")
    spans = [edges[0]-serial_end+serial_start-start, edges[1]-edges[0],
             edges[2]-edges[1], finish-edges[2]]
    require(sum(spans)+serial_end-serial_start==finish-start, "missing time")
    worst = max(spans)
    bill = worst*ledger["units"]
    return dict(batches_ns=spans, worst_ns=worst, effective_s=worst/(2*NS),
                ratio=ledger["previous_s"]*(2*NS)/worst, guard_s=bill/(2*NS),
                projected_s=bill/(2*NS)+ledger["reserve"]+ledger["learning"],
                headroom_s=ledger["room"]-bill/(2*NS),
                fits_budget=within(ledger,worst))


def check_batch(record, pairs, refs, meta, spec, lim, grid):
    """Parse and compare bytes by input ID, never completion order."""
    jobs = record["jobs"]
    require(len(jobs)==len(pairs), "missing job")
    for job,(slot,index) in zip(jobs,pairs,strict=True):
        require(job["slot"]==slot and job["index"]==index and job["pid"]==record["pids"][slot]
                and record["dispatch"] <= job["received"] <= job["start"] < job["end"] <= record["received"],
                "assignment or time")
        payload = job["trace"]
        ident = meta["images"][index]
        canonical = d.validate(payload,ident,grid,spec,lim)
        require(job["digest"]==d.digest(canonical), "payload digest")
        if slot=="S":
            require(ident not in refs, "duplicate reference")
            refs[ident] = canonical
        else:
            require(refs.get(ident)==canonical, "serial disagreement")
    require(max(j["start"] for j in jobs)<min(j["end"] for j in jobs), "no overlap")


def resources(total, cfg, ledger):
    rt = cfg["runtime"]
    peak = max(total["rss_sample"],total["peak_sum"])
    require(0 < peak < rt["peak_bytes"] and 0 < total["disk"] < rt["disk_bytes"]
            and 0 < total["cpu"] < rt["cpu_seconds"] and
            ledger["storage"]+total["disk"] < rt["disk_bytes"], "resource ceiling")


def verify(run, cfg, prev, spec):
    require(run["complete"] and not run.get("failure"), "incomplete")
    raw, typed, grid = sources()
    meta = run["manifest"]
    require(len(meta["images"])==len(meta["shaped"])==len(set(meta["images"]))==
            len(set(meta["shaped"]))==4 and not set(meta["images"]+meta["shaped"]) & (raw|typed)
            and grid==run["grid"], "manifest")
    roster = run["processes"]
    require(set(roster)==set("SLR") and len(set(p["pid"] for p in roster.values()))==3, "workers")
    for p in roster.values():
        require(p["exit"]==0 and p["stderr"]==p["stdout"]==0 and p["peak"]>0
                and p["cpu"]>0 and p["single"] is True and p["tasks"]==4, "process")
    refs = {}
    batches = run["batches"]
    require(len(batches)==8, "batch count")
    for i,b in enumerate(batches):
        phase, slots = ("serial","S") if i<4 else ("concurrent","LR")
        require(b["pids"]=={s:roster[s]["pid"] for s in slots} and
                b["received"]<=b["committed"] and b["dispatch"]>=b["staging"]>=
                (batches[i-1]["committed"] if i else run["serial_start"]), "batch order")
        check_batch(b,list(zip(slots,cfg["schedule"][phase][i%4],strict=True)),refs,meta,
                    spec,prev["checks"],grid)
    require(len(refs)==4 and batches[3]["committed"]<run["serial_end"]<=batches[4]["dispatch"],
            "serial interval")
    return [b["committed"] for b in batches[4:]]
