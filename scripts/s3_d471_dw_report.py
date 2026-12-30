"""Read-only cancellation evidence for the one registered dW version. No device entry."""
import ast
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import provenance, results_io
from lenser.d471_dw import require
from scripts import s3_d471_dw_pack as pack

PIN = "652df3b7e0a4a5c470908599c1055a2637194b79"
OPS = ROOT/"logs/private/d471dw"
OUT = ROOT/"results/p6/s3_d471_dw_v1.json"
CFG = yaml.safe_load(pack.old.get(PIN, pack.CONFIG))
ACK = "CANCEL_ACKNOWLEDGED"
REQUEST = "CANCEL_REQUESTED"
ALERT = "CANCEL_IN_ACTIVE_EVENTS"
LABEL = "D471 private dW submission v1 operations only"


def digest(data):
    return sha256(data).hexdigest()


def check_history(history):
    times = [e["elapsed_us"] for e in history]
    events = [e["event"] for e in history]
    require(all(type(t) is int and t >= 0 for t in times) and times == sorted(times), "clock")
    require(events[:3] == ["SUBMIT","VERSION_1","QUEUED"] and events[-1] == ACK
            and events.count(ALERT) == events.count(REQUEST) == 1, "submission or terminal status")
    alert, request, ack = (events.index(e) for e in (ALERT, REQUEST, ACK))
    require(2 < alert < request < ack and set(events[2:alert]) == {"QUEUED"}
            and set(events[alert+1:request]) <= {"QUEUED"} and ack == request + 1
            and set(events[ack:]) == {ACK}, "ambiguous session history")
    require(times[0] < 10_000_000 and times[request] <= 200_000_000
            and times[ack] < CFG["queue_seconds"]*10**6
            and times[-1] < CFG["timeout_seconds"]*10**6, "late cancellation")
    return {label:times[events.index(label)]/1e6 for label in ("QUEUED",ALERT,REQUEST,ACK)}


def check(r):
    require(r["pin"] == PIN and r["version"] == 1 and r["slug"] == pack.SLUG, "version")
    require(r["terminal"] == ACK and r["output_files"] == [] and r["measured"] is False
            and r["decision"] == "INCONCLUSIVE" and r["wall_ns"] is None, "no measurement")
    meta = r["metadata"]
    launch = json.loads(pack.old.get(PIN,pack.JOB+"/kernel-metadata.json"))
    pack.metadata(launch,CFG)
    require(meta == {**{k:v for k,v in launch.items() if k not in
                        ("code_file","docker_image_pinning_type")},
                     "machine_shape":"NvidiaTeslaT4"}, "returned private configuration")
    require(r["file_sha256"] == {f:digest(pack.old.get(PIN,f)) for f in pack.FILES},
            "unexpected package")
    require(r["submitted"] == r["returned"] and
            all(re.fullmatch("[a-f0-9]{64}", r[k]) for k in
                ("submitted","bundle","status_sha256","events_sha256","files_sha256")),
            "receipt hash")
    require(re.fullmatch("[0-9a-f]{40}",r["projection"]), "projection")
    return check_history(r["history"])


def capture():
    """Match local submission, service return and every embedded Git blob offline."""
    git = pack.old.git
    require(git("rev-parse","refs/tags/"+pack.TAG).decode().strip() == PIN, "wrong registration")
    m = json.loads((OPS/"pack.json").read_text())
    meta = json.loads((OPS/"returned/kernel-metadata.json").read_text())
    sent = (OPS/"upload/launch.py").read_bytes()
    received = (OPS/"returned"/(pack.SLUG.split("/")[1]+".py")).read_bytes()
    require(received == sent and digest(sent) == m["launcher"], "returned script changed")
    require((OPS/"upload/kernel-metadata.json").read_bytes() == git("show",PIN+":"+pack.JOB+
            "/kernel-metadata.json") and pack.metadata(m["metadata"], CFG), "metadata")
    line, body = received.split(b"\n",1)
    require(line.startswith(b"CAPSULE = ") and body == pack.old.get(PIN,pack.JOB+"/launch.py"),
            "launcher changed")
    ref, commit, checksum, encoded, issued = ast.literal_eval(line.partition(b" = ")[2].decode())
    bundle = b64decode(encoded,validate=True)
    require(ref == m["registration"] == PIN and commit == m["projection"] and
            m["issued"] == issued and checksum == digest(bundle) == m["bundle"], "capsule")
    with TemporaryDirectory() as folder:
        expected, _ = pack.project(PIN,Path(folder))
        require(commit == expected, "parentless tree")
        path = Path(folder)/"received.bundle"
        path.write_bytes(bundle)
        target = Path(folder)/"received"
        git("clone","-q",str(path),str(target))
        require(git("rev-parse","HEAD",repo=target).decode().strip() == expected
                and git("rev-list","--count","HEAD",repo=target).strip()==b"1"
                and set(git("ls-tree","-r","--name-only","HEAD",repo=target).decode().splitlines())
                == set(pack.FILES), "returned tree")
        for name in pack.FILES:
            require(git("show","HEAD:"+name,repo=target) == pack.old.get(PIN,name), "blob "+name)
    events = (OPS/"events.jsonl").read_bytes()
    history = [dict(event=e["event"],elapsed_us=round((e["time"]-issued)*1e6))
               for e in map(json.loads,events.splitlines())]
    require("Kernel version 1 successfully pushed" in (OPS/"response.txt").read_text()
            and meta["code_file"] == pack.SLUG.split("/")[1]+".py", "version receipt")
    status, files = ((OPS/name).read_bytes() for name in ("status.txt","files.json"))
    require(status.decode().splitlines()[0] ==
            f'{pack.SLUG}/1 has status "KernelWorkerStatus.{ACK}"', "independent status")
    require(not any(value for key,value in meta.items() if key.endswith("_sources")), "attachments")
    r = dict(pin=ref, version=1, slug=pack.SLUG, projection=commit, file_sha256=m["files"],
             bundle=checksum,submitted=digest(sent),returned=digest(received),
             metadata={k:v for k,v in meta.items() if k not in ("id_no","code_file","keywords")},
             status_sha256=digest(status), files_sha256=digest(files), events_sha256=digest(events),
             terminal=ACK, output_files=json.loads(files), history=history, measured=False,
             wall_ns=None,decision="INCONCLUSIVE")
    check(r)
    return r


def archive():
    require(not OUT.exists(), "closed receipt")
    r = capture()
    p = provenance.collect(seed=CFG["seed"],config=CFG,entry_point=__file__,dataset_version=LABEL,
                           repo_root=ROOT)
    require(not p["git_dirty"],"dirty receipt")
    results_io.write_results(OUT,results=r,provenance=p)


def report():
    doc = results_io.read_results(OUT)
    p,r = doc["provenance"],doc["results"]
    require(p["dataset_version"] == LABEL and p["config"] == CFG and p["git_dirty"] is False
            and p["config_sha256"] == provenance.config_sha256(CFG)
            and p["entry_point"]["sha256"] == digest(Path(__file__).read_bytes()),"issuer")
    t=check(r)
    gpu,cpu = pack.budget(CFG)
    print("# D-471 · Single filter-gradient screen closed\n")
    print("**INCONCLUSIVE.** Kaggle acknowledged cancellation while queued. "
          "No RUNNING observation or output files. No numerical result or timing.\n")
    print(f"[Registration](../research/P6_D471_dw.md) at {PIN} · "
          "[Operational receipt](../../results/p6/s3_d471_dw_v1.json) · "
          "[Audit](../audits/P6_D471_dw_review.md) · [Reader](../../scripts/s3_d471_dw_report.py)\n")
    print("|Observed event|Seconds since issuance|\n|---|---:|")
    for name,seconds in t.items():
        print(f"|{name}|{seconds:.3f}|")
    print("\nTimes are first local observations of each event. The alert is local. "
          "These timestamps do not measure device execution or billing.\n")
    print(f"Version {r['version']} · {len(r['file_sha256'])} tracked projection files. "
          f"Submitted and returned script SHA-256 `{r['submitted']}`. "
          f"Requested machine `{r['metadata']['machine_shape']}`. No allocation inferred.\n")
    print(f"Conservative reservation {CFG['timeout_seconds']*CFG['allocated_t4_max']/3600:.2f} "
          f"T4-hours and {CFG['timeout_seconds']/3600:.2f} CPU wall hours. Remaining project "
          f"allowance {gpu/3600:.2f} T4-hours and {cpu/3600:.2f} CPU wall hours. "
          "No authorization for a further submission, readiness or training.")


if __name__=="__main__":
    if sys.argv[1:] == ["--archive"]:
        archive()
    elif len(sys.argv)==1:
        report()
    else:
        raise SystemExit("read only or --archive")
