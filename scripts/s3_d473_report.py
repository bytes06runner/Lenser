"""D-473 offline receipt analysis. No images generated or operators invoked."""
from pathlib import Path
import json
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d473_account as a
from scripts.s3_d473_account import NS, d, require

REG = "d89642bfabf7eab997055810f4d4933a2a0a0cea"
MEASURED = "88ac2efbe84d4f6248a87f49449e56a406e76d59"
OUT = ROOT/"results/p6/s3_d473_review_v1.json"


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def pin(path,commit):
    require(path.read_bytes()==git("show",commit+":"+str(path.relative_to(ROOT))), "archive drift")


def evidence():
    require(git("rev-parse","refs/tags/"+a.TAG+"^{commit}").decode().strip()==REG,"tag")
    require(git("rev-parse",MEASURED+"^").decode().strip()==REG,"ancestry")
    for name in ("configs/p6_s3_d473_cpu_v1.yaml","src/lenser/d473.py","scripts/s3_d473_cpu.py",
                 "scripts/s3_d473_account.py","docs/research/P6_D473_cpu.md"):
        pin(ROOT/name,REG)
    pin(a.OUT,MEASURED)
    cfg,prev,spec = a.read()
    require(git("rev-parse",REG+"^").decode().strip()==cfg["parent"],"parent")
    doc = results_io.read_results(a.OUT)
    prov = doc["provenance"]
    rt = prev["runtime"]
    require(prov["git_commit"]==REG and not prov["git_dirty"] and prov["config"]==cfg
            and prov["config_sha256"]==provenance.config_sha256(cfg)
            and prov["dataset_version"]==cfg["namespace"] and prov["seed"]==cfg["seed"]
            and prov["packages"]==rt["packages"] and prov["python_version"]==rt["python"]
            and prov["entry_point"]==provenance.entry_point_info(ROOT/"scripts/s3_d473_cpu.py",ROOT),
            "run provenance")
    return doc["results"], cfg, prev, spec


def local(run):
    """Bind original private transfers and shell observations once, before publication."""
    root = a.PRIVATE
    require((root/"consumed").read_text()==REG,"lock")
    stdout = (root.parent/"d473_stdout.txt").read_bytes()
    ack, post = map(json.loads,stdout.splitlines())
    shell = dict(ack=ack,post=post,stdout_sha256=d.digest(stdout),
                 exit=int((root.parent/"d473_exit.txt").read_text()),
                 stderr=(root.parent/"d473_stderr.txt").stat().st_size)
    for p,b in enumerate(run["batches"]):
        key = ("S" if p<4 else "LR")+str(p%4)
        checkpoint = {k:v for k,v in b.items() if k not in ("committed","provisional_ns")}
        require((root/(key+".checkpoint")).read_bytes()==d.canonical(checkpoint),"checkpoint")
        for j in b["jobs"]:
            path = root/j["slot"]/str(p%4)
            blob = path.with_suffix(".in").read_bytes()
            require(d.digest(blob)==j["trace"]["image"] and
                    d.digest(b"float64"+repr((56,56)).encode()+blob)==run["manifest"]["shaped"][j["index"]],
                    "input handoff")
            require(path.with_suffix(".out").read_bytes()==
                    d.canonical({k:v for k,v in j.items() if k!="index"}),"worker handoff")
    return shell


def analyze(shell, run, cfg, prev, spec):
    ack,post = shell["ack"],shell["post"]
    rt = cfg["runtime"]
    require(shell["exit"]==shell["stderr"]==0 and ack["sha256"]==d.digest(a.OUT.read_bytes())
            and shell["stdout_sha256"]==d.digest(d.canonical(ack)+b"\n"+d.canonical(post)+b"\n")
            and run["start"]==ack["start"] and run["tag"]==a.TAG,"acknowledgement")
    edges = a.verify(run,cfg,prev,spec)
    ledger = a.allowance(cfg,prev)
    require(ledger==run["ledger"],"budget")
    end = post["finish"]
    elapsed = end-run["start"]
    require(edges[-1]<run["writing"]<end and 0<elapsed<rt["wall_seconds"]*NS
            and 0<post["utc_elapsed_ns"]<rt["wall_seconds"]*NS, "expiry")
    timing = a.timing(ledger, edges, run["start"],run["serial_start"],run["serial_end"],end)
    require(timing==post["timing"] and timing["fits_budget"],"computed timing")
    proc = run["processes"]
    u = ack["usage"]
    for usage in (run["usage_before_write"],u):
        a.resources(usage,cfg,ledger)
        require(usage["serial_peak"]==proc["S"]["peak"] and
                usage["parallel_peak"]==proc["L"]["peak"]+proc["R"]["peak"] and
                usage["peak_sum"]==usage["parent_peak"]+max(usage["pre_peak"],
                       usage["serial_peak"],usage["parallel_peak"])
                and math.isclose(usage["cpu"],math.fsum([usage["parent_cpu"],usage["pre_cpu"]]+
                                  [q["cpu"] for q in proc.values()]),rel_tol=1e-13)
                and usage["samples"]>0 and 0<usage["rss_sample"]<=usage["peak_sum"],
                "usage reconciliation")
    require(all(u[k]>=z for k,z in run["usage_before_write"].items())
            and u["disk"]>=a.OUT.stat().st_size, "last sample")
    attempts = warnings = 0
    grid = run["grid"]
    serial_ns = run["serial_end"]-run["serial_start"]
    setup_ns = run["serial_start"]-run["start"]
    final_ns = end-edges[-1]
    overlap, rows = [], []
    for i,b in enumerate(run["batches"]):
        jobs = b["jobs"]
        for job in jobs:
            require(b["dispatch"]<=job["received"]<=job["start"],"transfer")
            attempts += len(job["trace"]["attempts"])
            warnings += len(job["trace"]["warnings"])
        if i>=4:
            envelope = timing["batches_ns"][i-4]
            require(envelope==b["provisional_ns"]+(final_ns if i==7 else 0),"provisional gate")
            overlap.append(min(j["end"] for j in jobs)-max(j["start"] for j in jobs))
        else:
            envelope = b["committed"]-(run["batches"][i-1]["committed"] if i else run["serial_start"])
            if i==3:
                envelope += run["serial_end"]-b["committed"]
        rows.append(dict(slots=[j["slot"] for j in jobs], ids=[j["index"] for j in jobs],
                         fit_ns=[j["end"]-j["start"] for j in jobs],
                         attempts=[len(j["trace"]["attempts"]) for j in jobs],
                         stage_ns=b["dispatch"]-b["staging"],
                         input_ns=[j["start"]-j["received"] for j in jobs],
                         collect_ns=b["received"]-max(j["end"] for j in jobs),
                         verify_ns=b["committed"]-b["received"], total_ns=envelope))
    require(sum(row["total_ns"] for row in rows)==elapsed,"coverage")
    reserve = spec["limits"]["fixture_cpu_minutes"]*60
    next_room = ledger["room"]-reserve
    # Retain the old full exposure count as conservative planning headroom.
    return dict(registration=REG, worker_commit=MEASURED, shell=shell, grid=grid, ledger=ledger,
                timing=timing, workers=proc, setup_ns=setup_ns,startup_ns=run["startup_ns"],
                final_ns=final_ns, receipt_ns=end-run["writing"],
                rows=rows, overlap_ns=overlap, attempts=attempts, warnings=warnings,
                serial_ns=serial_ns, elapsed_ns=elapsed, matched_ratio=2*serial_ns/(elapsed-serial_ns),
                scratch_forecast=ledger["storage"]+u["disk"],
                schedule="GO", screen="NO-GO", approved=False,
                request=dict(reserve=reserve,remaining=ledger["left"]-reserve,room=next_room,
                             max_joint_ns=next_room*2*NS//ledger["units"],
                             limit_s=next_room/ledger["units"],fixtures=spec["sources"]["fixture_groups"],
                             authorized=False))


def save():
    require(not OUT.exists(),"closed")
    run,cfg,prev,spec = evidence()
    analysis = analyze(local(run),run,cfg,prev,spec)
    stamp = provenance.collect(seed=cfg["seed"],config=cfg,dataset_version="D473 receipts "+MEASURED,
                               entry_point=__file__,packages=("numpy","pyyaml"),repo_root=ROOT)
    results_io.write_results(OUT,results=analysis,provenance=stamp)


def report():
    doc = results_io.read_results(OUT)
    prov, c = doc["provenance"],doc["results"]
    run,cfg,prev,spec = evidence()
    # Pin the exact producer. Only rendering below this point may change.
    reader = "6636426cf32e20ba6d6990bdf7e86c95582b53b0"
    archived = git("show",reader+":scripts/s3_d473_report.py")
    prefix = archived.split(b"def report():")[0]
    require(prov["git_commit"]==reader and Path(__file__).read_bytes().startswith(prefix),
            "producer drift")
    require(not prov["git_dirty"] and prov["entry_point"]["sha256"]==d.digest(archived)
            and prov["config"]==cfg and prov["seed"]==cfg["seed"]
            and prov["config_sha256"]==provenance.config_sha256(cfg),"analysis provenance")
    require(d.canonical(c)==d.canonical(analyze(c["shell"],run,cfg,prev,spec)),"review drift")
    t,l,s = c["timing"],c["ledger"],c["shell"]
    u,r = s["ack"]["usage"],c["request"]
    traces = [j["trace"] for b in run["batches"] for j in b["jobs"]]
    component_count = discarded = ties = 0
    for row in traces:
        for plane in ("source","detector"):
            best = row["attempts"][2]["cost"]
            for attempt in row["attempts"]:
                if attempt["stage"]==plane:
                    component_count += 1
                    discarded += int(attempt["cost"]>=best)
                    best = min(best,attempt["cost"])
        ties += sum(len(q["leaders"])>1 for q in row["scores"]["peaks"].values())
    print("# D-473 · CPU scheduling evidence")
    print(f"""
**Scheduling {c['schedule']} on artificial functions only. Scientific screen {c['screen']}.**
[Registration](../research/P6_D473_cpu.md) `{REG}`.
[Raw receipt](../../results/p6/s3_d473_cpu_v1.json) `{MEASURED}`.
[Clock and ledger](../../results/p6/s3_d473_review_v1.json) · [Audit](../audits/P6_D473_review.md).

## Exposure accounting

Apple M5, FP64, Accelerate. {len(run['manifest']['images'])} distinct inputs.
{sum(len(b['ids']) for b in c['rows'])} guarded calls, {c['attempts']} valid attempts.
{component_count} component candidates, {discarded} discarded, {ties} exact peak ties,
{c['warnings']} warnings. Exit {s['exit']}. All serial, concurrent and swapped-worker
copies agreed on complete histories, order, bank bytes, choices and fingerprints.
Columns are seconds. Fit includes the whole guarded call. Ingress is durable staging.
Collection runs from last fit completion through result transfer, including polling.
Check includes validation and checkpoint. Total also includes unitemized gaps.

|Slots|Inputs|Fit by slot|Attempts|Ingress|Collection|Check|Total|Overlap|
|---|---|---|---|---:|---:|---:|---:|---:|""")
    def sec(n):
        return f"{n/NS:.6f}"
    def cells(items):
        return " / ".join(map(str,items))
    for i,row in enumerate(c["rows"]):
        print("|"+"|".join(["".join(row["slots"]),cells(row["ids"]),cells(map(sec,row["fit_ns"])),
              cells(row["attempts"]),sec(row["stage_ns"]),sec(row["collect_ns"]),sec(row["verify_ns"]),
              sec(row["total_ns"]),sec(c["overlap_ns"][i-4]) if i>=4 else "—"])+"|")
    print(f"""
Shared setup {sec(c['setup_ns'])} s. Serial worker startup {sec(c['startup_ns']['S'])} s,
concurrent worker startup {sec(c['startup_ns']['LR'])} s. First calls include cold numerical setup.
Finalization {sec(c['final_ns'])} s including receipt and flushed hash {sec(c['receipt_ns'])} s.
Serial reference {sec(c['serial_ns'])} s. Both concurrent passes including shared overhead
{sec(c['elapsed_ns']-c['serial_ns'])} s. Total {sec(c['elapsed_ns'])} s of the {l['debit']} s debit.
Matched throughput ratio over both passes {c['matched_ratio']:.4f}×, comparing one serial
reference with two concurrent passes per image. Relative to the same serial time,
the first and reversed pass ratios are {c['serial_ns']/sum(t['batches_ns'][:2]):.4f}× and
{c['serial_ns']/sum(t['batches_ns'][2:]):.4f}×. Costs include shared setup on the first
and shutdown on the last. No independent repeats or population bounds.

## Resource ledger

|Process|CPU s|Peak bytes|
|---|---:|---:|""")
    for k in ("S","L","R"):
        v=c["workers"][k]
        print(f"|{k}|{v['cpu']:.6f}|{v['peak']:,}|")
    print(f"""|Controller|{u['parent_cpu']:.6f}|{u['parent_peak']:,}|
|Preflight children|{u['pre_cpu']:.6f}|{u['pre_peak']:,}|

CPU {u['cpu']:.6f} s. Across {u['samples']:,} polls the sampled aggregate peak
was {u['rss_sample']:,} bytes. Conservative concurrent peak sum {u['peak_sum']:,} bytes.
Observed scratch {u['disk']:,} bytes, planned total {c['scratch_forecast']:,} bytes.
Memory and storage limits {cfg['runtime']['peak_bytes']:,} bytes each. Sampling can miss brief spikes.

Remaining {l['left']:,} CPU wall seconds and {l['gpu']:,} GPU-card seconds. GPU used {cfg['gpu']}.
Retain learning {l['learning']:,} s and common reserve {l['reserve']:,} s.
Allowance {l['room']:,} s across {l['units']:,} stressed and replayed exposures.
Worst complete batch {t['worst_ns']:,} ns, allowed {l['room']*2*NS//l['units']:,} ns.
Effective {t['effective_s']:.10f} s per exposure versus {l['limit_s']:.15f} allowed.
Ratio versus the historical {l['previous_s']:.9f} s slowest call {t['ratio']:.4f}×,
required {l['previous_s']/l['limit_s']:.4f}×. That comparison uses different inputs.
Projected protected time {t['guard_s']:,.3f} s. Total {t['projected_s']:,.3f} s,
conditional headroom {t['headroom_s']:,.3f} s. Neither the headroom nor the ratio
is a measured scientific runtime or a localization result.

## Separate proposal only

{r['fixtures']} fresh excluded physical check pairs. Reserve {r['reserve']} CPU wall seconds,
leaving {r['remaining']:,} s, conditional protected room {r['room']:,} s.
Keeping even the original total exposure allowance for conservative planning,
the new limit would be {r['limit_s']:.15f} effective s per exposure
({r['max_joint_ns']:,} ns per two-image batch). No draws or debit for this proposal yet.""")


if __name__=="__main__":
    if sys.argv[1:]==["--record"]:
        save()
    elif not sys.argv[1:]:
        report()
    else:
        raise SystemExit("receipt reader only")
