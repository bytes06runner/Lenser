"""Verify the isolated v2 dW receipt offline. No job, tensors or device calls."""
import ast
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import d471_dw as dw, provenance, results_io
from lenser.d471_dw import require
from scripts import s3_d471_dw2_pack as pack

PIN = "d1bcdf84e2fbd5b2ea1cc65159d604bfc8016ed8"
OPS = ROOT/"logs/private/d471dw2"
OUT = ROOT/"results/p6/s3_d471_dw_v2.json"
DEVICE = ROOT/"results/kaggle/p6_s3_d471_dw2/v1/results.json"
CFG = yaml.safe_load(pack.old.get(PIN, pack.CONFIG))
LABEL = "D471 private dW cost v2 version 1"
FILES = {"dw.json", "execution.json", "tree.ptx", "tree.sass"}


def digest(data):
    return sha256(data).hexdigest()


def sha(s):
    return isinstance(s, str) and bool(re.fullmatch("[a-f0-9]{64}", s))


def check_history(history):
    times = [e["elapsed_us"] for e in history]
    events = [e["event"] for e in history]
    require(all(type(t) is int and t >= 0 for t in times) and times == sorted(times), "clock")
    require(events[:2] == ["SUBMIT", "VERSION_1"] and events[-1:] == ["COMPLETE"]
            and set(events[2:-1]) == {"RUNNING"}, "ambiguous history")
    require(times[0] < 10**7 and times[2] < CFG["queue_seconds"]*10**6
            and times[-1] < CFG["timeout_seconds"]*10**6, "late observation")
    return times[2]/1e6, times[-1]/1e6


def check_rows(rows):
    require(set(rows) == set(CFG["blocks"]) | {"dense"}, "panel set")
    for name, row in rows.items():
        dense = name == "dense"
        n = 9 * (math.prod(CFG["shape"][1:3]) if dense else 1)
        calls = 2 + (CFG["calls"] if dense else 0)
        require(row["destinations"] == n and sha(row["cpu"]) and
                row["cpu"] == row["emulator"] == row["cpu_replay"] and
                row["gpu"] == [row["cpu"]] * calls, "replay or reference disagreement")
        require(sha(row["exact"]) and row["exact"] == row["fp64"], "reference digest")
        require(len(row["warmup_ns"]) == 2 and all(type(t) is int and t > 0 for t in row["warmup_ns"]),
                "correctness call count")
        require(("wall_ns" in row) == ("event_ms" in row) == dense, "timing scope")
        require(set(row["comparisons"]) == {"exact", "fp64", "rounded_exact"}, "reference set")
        require(row["comparisons"]["exact"] == row["comparisons"]["fp64"], "summary disagreement")
        for key, c in list(row["comparisons"].items()) + [("pair", row["pair"])]:
            require(c["outside"] == 0 and 0 <= c["unequal"] <= n and
                    0 <= c["max_ratio"] <= 1 and 0 <= c["max_abs"] < math.inf and
                    (c["max_abs"] == 0) == (c["unequal"] == 0) == (c["max_ratio"] == 0),
                    "tolerance breach")
            if dense or key == "pair":
                require(c["unequal"] == 0, "bit or dense mismatch")
    d = rows["dense"]
    require(0 < d["event_ms"] < math.inf, "event clock")
    return dw.screen(CFG, d["wall_ns"])


def check(r, doc, raw):
    require(r["pin"] == PIN and r["version"] == 1 and r["slug"] == pack.SLUG, "wrong version")
    start, finish = check_history(r["history"])
    launch = pack.metadata(json.loads(pack.old.get(PIN, pack.JOB+"/kernel-metadata.json")), CFG)
    require(r["metadata"] == {**{k:v for k,v in launch.items() if k not in
            ("code_file","docker_image_pinning_type")}, "machine_shape":"NvidiaTeslaT4"}, "settings")
    require(r["file_sha256"] == {f:digest(pack.blob(PIN,f)) for f in pack.FILES}, "projection")
    require(r["submitted"] == r["returned"] and all(sha(r[k]) for k in
            ("submitted","bundle","status_sha256","events_sha256","files_sha256")), "receipt")
    require(re.fullmatch("[0-9a-f]{40}", r["projection"]), "source")
    require({e["name"] for e in r["inventory"]} == FILES and len(r["inventory"]) == len(FILES)
            and set(r["downloads"]) == FILES and r["downloads"] == r["confirmation"]
            and r["http"] == dict(job=pack.SLUG+"/1", content_length=r["downloads"])
            and all(sha(e["sha256"]) and e["bytes"] > 0 for e in r["downloads"].values()), "inventory")
    receipt = r["launcher_json"].encode()
    for name, b in (("execution.json", receipt), ("dw.json", raw)):
        require(r["downloads"][name] == dict(bytes=len(b),sha256=digest(b)), "output bytes")
    require(doc == json.loads(raw), "device document")
    json.dumps([doc, r], allow_nan=False)
    e = json.loads(receipt)
    p, d = doc["provenance"], doc["results"]
    require(e["success"] is True and e["stage"] == "probe" and "error" not in e
            and e["registered"] == PIN and e["source"] == r["projection"]
            and e["payload"] == r["bundle"] and e["issued"] == r["issued"], "launcher")
    wait = e["started"]-e["issued"]
    require(0 <= wait < CFG["queue_seconds"] and 0 < e["wall_seconds"]
            and wait+e["wall_seconds"] <= min(CFG["stop_child_s"], finish)
            and 0 < d["setup_seconds"] < CFG["setup_seconds"]
            and 0 < d["process_seconds"] <= e["wall_seconds"]
            and 0 < e["peak_scratch"] < CFG["scratch_bytes"], "time or scratch")
    config = dict(policy=CFG, registration=PIN, projection=r["projection"], payload=r["bundle"])
    runner = pack.first.RUNNER
    require(p["config"] == config and p["config_sha256"] == provenance.config_sha256(config)
            and p["dataset_version"] == CFG["domain"] and p["seed"] == CFG["seed"]
            and p["git_dirty"] is False and p["git_commit"] == r["projection"]
            and p["entry_point"] == dict(path=runner, tracked=True, clean=True,
                                         sha256=r["file_sha256"][runner])
            and p["python_version"] == CFG["python"] and
            p["packages"] == CFG["pins"] | {"torch":CFG["torch"]}, "provenance")
    require(d["measured"] is True and d["stage"] == "complete" and "error" not in d
            and d["context_checked"] is True and d["cpu_threads"] == d["interop"] == CFG["workers"]
            and 1 <= d["cards"] == len(e["cards"]) <= CFG["allocated_t4_max"]
            and e["cards"] == [d["device"]] * d["cards"] and "T4" in d["device"]
            and all(d[k] == CFG[k] for k in ("torch","torch_git","cuda","cudnn")), "device")
    require(all(sha(d[k+"_sha"]) for k in ("builtins", "compiler", "disassembler", "host_asm",
            "host_compiler", "objdump", "reference")), "tool hashes")
    require(sha(d["loaded_sha"]) and d["loaded_sha"] == d["cubin_sha"]
            and all(d[k+"_sha"] == r["downloads"]["tree."+k]["sha256"] for k in ("ptx","sass"))
            and d["instructions"] == r["inspection"] and set(d["instructions"]) == {"leaves","roots"}, "inspected executable")
    decision = check_rows(d["rows"])
    require(d["decision"] == decision, "schedule decision")
    return start, finish, e, d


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
    # Compare the registered commitments statically. No operand generation in this reader.
    pack.budget(CFG)
    pack.closed.check(results_io.read_results(pack.closed.OUT)["results"])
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
            require(git("show","HEAD:"+name,repo=target) == pack.blob(PIN,name), "blob "+name)
    events = (OPS/"events.jsonl").read_bytes()
    history = [dict(event=e["event"],elapsed_us=round((e["time"]-issued)*1e6))
               for e in map(json.loads,events.splitlines())]
    require("Kernel version 1 successfully pushed" in (OPS/"response.txt").read_text()
            and meta["code_file"] == pack.SLUG.split("/")[1]+".py", "version receipt")
    status, files = ((OPS/name).read_bytes() for name in ("status.txt","files.json"))
    require(status.decode().splitlines()[0] ==
            f'{pack.SLUG}/1 has status "KernelWorkerStatus.COMPLETE"', "independent status")
    require(not any(value for key,value in meta.items() if key.endswith("_sources")), "attachments")
    r = dict(pin=ref, version=1, slug=pack.SLUG, projection=commit, file_sha256=m["files"],
             bundle=checksum,submitted=digest(sent),returned=digest(received),
             metadata={k:v for k,v in meta.items() if k not in ("id_no","code_file","keywords")},
             status_sha256=digest(status), files_sha256=digest(files), events_sha256=digest(events),
             issued=issued, inventory=json.loads(files), history=history)
    # The service inventory's size field is inconsistent with downloaded payload sizes.
    # Preserve it, compare separate downloads of the same version, and hash actual bytes.
    folder = OPS/"output/d471"
    for key, root in [("downloads", folder), ("confirmation",OPS/"confirmation/d471")]:
        require({p.name for p in root.iterdir()} == FILES, "download set")
        r[key] = {n:dict(bytes=(root/n).stat().st_size,sha256=digest((root/n).read_bytes()))
                  for n in FILES}
    r["http"] = json.loads((OPS/"response_lengths.json").read_text())
    r["launcher_json"] = (folder/"execution.json").read_bytes().decode()
    r["inspection"] = dw.instructions((folder/"tree.ptx").read_text(), (folder/"tree.sass").read_text())
    raw = (folder/"dw.json").read_bytes()
    check(r, results_io.read_results(folder/"dw.json"), raw)
    return r, raw


def archive():
    require(not OUT.exists() and not DEVICE.exists(), "closed receipt")
    r, raw = capture()
    p = provenance.collect(seed=CFG["seed"], config=CFG, entry_point=__file__,
                           dataset_version=LABEL, repo_root=ROOT)
    require(not p["git_dirty"], "dirty receipt")
    DEVICE.parent.mkdir(parents=True,exist_ok=True)
    with DEVICE.open("xb") as f:
        f.write(raw)
    results_io.write_results(OUT, results=r, provenance=p)


def report():
    doc = results_io.read_results(OUT)
    p, r = doc["provenance"], doc["results"]
    require(p["seed"] == CFG["seed"] and p["dataset_version"] == LABEL and p["config"] == CFG and p["git_dirty"] is False
            and p["config_sha256"] == provenance.config_sha256(CFG)
            and p["entry_point"]["sha256"] == digest(Path(__file__).read_bytes()), "issuer")
    start, end, e, d = check(r, results_io.read_results(DEVICE), DEVICE.read_bytes())
    gpu, cpu = pack.budget(CFG)
    rows = d["rows"]
    block, count = rows["dense"], CFG["calls"]
    ns, passes, wall = block["wall_ns"], CFG["reverse_passes"], CFG["training_wall_s"]
    limit, rem = divmod(wall*10**9*count, passes)
    require(not rem, "nonintegral schedule boundary")
    cost = ns*passes/(count*1e9)
    print("# D-471 · Private filter-gradient timing\n")
    print(f"**{d['decision']}** for the isolated decoder_2_0 filter derivative. "
          "All registered arithmetic checks passed for these fixed inputs.\n")
    print(f"[Registration](../research/P6_D471_dw2.md) at `{PIN}` · "
          "[Device record](../../results/kaggle/p6_s3_d471_dw2/v1/results.json) · "
          "[Receipt](../../results/p6/s3_d471_dw_v2.json) · "
          "[Review](../audits/P6_D471_dw2_review.md) · [Reader](../../scripts/s3_d471_dw2_report.py)\n")
    print("|Measurement|Value|\n|---|---:|")
    print(f"|Synchronized block of {count} calls|{ns:,} ns|")
    print(f"|Reject at or above|{limit:,} ns|")
    print(f"|Mean wall time per call|{ns/count/1e6:.6f} ms|")
    print(f"|CUDA event block (secondary)|{block['event_ms']:.6f} ms|")
    print(f"|If repeated at this rate for {passes:,} calls|{cost:,.3f} s|")
    print(f"|Share of {wall:,} s planning ceiling|{cost/wall:.4%}|")
    print(f"|Conditional time left for every other operation|{wall-cost:,.3f} s|\n")
    print("A single block provides no estimate of run-to-run variation. Its calls share the same "
          "input and GPU. The extrapolation assumes unchanged timing and excludes all other work. "
          "The arithmetic on this operation leaves the full schedule unverified.\n")
    print("## Correctness\n")
    print("|Fixed input|Weights|GPU slots matching CPU|Unequal to exact sum|"
          "Unequal to rounded exact|Outside tolerance across comparisons|Max fraction of tolerance|")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, row in sorted(rows.items()):
        refs = row["comparisons"]
        print(f"|{name}|{row['destinations']:,}|{len(row['gpu'])}|{refs['exact']['unequal']}|"
              f"{refs['rounded_exact']['unequal']}|{sum(v['outside'] for v in refs.values())}|"
              f"{max(v['max_ratio'] for v in refs.values()):.6g}|")
    print(f"\nAll {sum(len(v['gpu']) for v in rows.values())} output hashes match the CPU tree, "
          "its repeat and the rounding emulator on the same panel. The sparse controls expose "
          "rounding relative to the exact sum. The dense input has exact partial sums. "
          "Only the dense block is timed for the decision.\n")
    print("## Execution\n")
    print(f"First RUNNING observation {start:.3f} s · launcher start {e['started']-e['issued']:.3f} s "
          f"· launcher wall {e['wall_seconds']:.3f} s · COMPLETE observed {end:.3f} s. "
          f"Local observations are relative to issuance. Launcher start uses the service clock. "
          f"Setup {d['setup_seconds']:.3f} s, peak sampled scratch {e['peak_scratch']:,} bytes.\n")
    print(f"{d['cards']} × {d['device']} assigned, {CFG['active_t4']} visible, {d['cpu_threads']} "
          f"CPU worker. Charge the full {CFG['allocated_t4_max']*CFG['timeout_seconds']/3600:.2f} T4-hours "
          f"and {CFG['timeout_seconds']/3600:.2f} CPU wall hours. Remaining project allowance "
          f"{gpu/3600:.2f} T4-hours and {cpu/3600:.2f} CPU wall hours. Platform billing is unknown.\n")
    print(f"Submitted and returned script SHA-256 `{r['submitted']}`. "
          f"All {len(r['file_sha256'])} projected files matched.\n")
    print("|Output|Service list size field|Downloaded bytes|SHA-256 of both downloads|")
    print("|---|---:|---:|---|")
    for item in r["inventory"]:
        name = item["name"]
        record = r["downloads"][name]
        print(f"|{name}|{item['size']}|{record['bytes']}|`{record['sha256']}`|")
    print("\nThe listing disagrees with the payload sizes. The table preserves both. "
          "Two downloads and an additional HTTP body check on this version match byte for byte. "
          "The HTTP Content-Length values match the downloaded counts. The archived device record "
          "also binds the private instruction listings by hash.\n")
    print("Readiness remains failed and the earlier divergence remains unresolved. "
          "No model training, localization comparison, real-image inference or holdout access.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        archive()
    elif len(sys.argv) == 1:
        report()
    else:
        raise SystemExit("read only or --archive")
