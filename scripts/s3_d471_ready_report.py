"""Audit the one registered readiness submission. Never launch, fit or replay."""
import ast
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d471_ready_pack as pack
from scripts.s3_d471_ready_check import accepted

PIN = "679cb144321cd35e1184140d80e90ac20bc6af35"
JOB = ROOT/"logs/private/d471ready"
DEVICE = ROOT/"results/kaggle/p6_s3_d471_readiness/v1/results.json"
OUT = ROOT/"results/p6/s3_d471_readiness_v1.json"
CFG = yaml.safe_load(pack.old.get(PIN, pack.CONFIG))
CFG_LIMITS = yaml.safe_load(pack.old.get(PIN, pack.old.SPEC))["limits"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def deployment():
    """Match downloaded private source to a standalone Git tree without importing it."""
    manifest = json.loads((JOB/"pack.json").read_text())
    returned = JOB/"returned"
    meta = json.loads((returned/"kernel-metadata.json").read_text())
    require(meta["id"] == pack.SLUG and meta["machine_shape"] == "NvidiaTeslaT4", "wrong job")
    raw = (returned/(pack.SLUG.split("/")[1]+".py")).read_bytes()
    line, body = raw.split(b"\n", 1)
    require(line.startswith(b"CAPSULE = ") and body == pack.old.get(PIN, pack.JOB+"/launch.py"),
            "unregistered launcher")
    ref, commit, digest, blob, grid, issued = ast.literal_eval(line.split(b" = ", 1)[1].decode())
    require(ref == PIN and manifest["registration"] == ref and issued == manifest["issued"]
            and commit == manifest["projection"] and digest == manifest["bundle"]
            and sha256(raw).hexdigest() == manifest["launcher"]
            and sha256(b64decode(grid, validate=True)).hexdigest() == CFG["input_sha256"]["grid"],
            "deployment drift")
    data = b64decode(blob, validate=True)
    require(sha256(data).hexdigest() == digest, "bundle mismatch")
    with TemporaryDirectory() as tmp:
        bundle = Path(tmp)/"project.bundle"
        bundle.write_bytes(data)
        repo = Path(tmp)/"repo"
        git = pack.old.git
        git("clone", "-q", str(bundle), str(repo))
        require(git("rev-parse", "HEAD", repo=repo).decode().strip() == commit and
                git("rev-list", "--count", "HEAD", repo=repo).strip() == b"1", "wrong projection")
        files = git("ls-tree", "-r", "--name-only", "HEAD", repo=repo).decode().splitlines()
        require(set(files) == set(pack.FILES), "unexpected file")
        for name in files:
            payload = git("show", "HEAD:"+name, repo=repo)
            require(payload == pack.old.get(PIN, name) and
                    sha256(payload).hexdigest() == manifest["files"][name], "changed "+name)
    return manifest, meta


def check(record):
    m, meta = record["package"], record["returned"]
    expected = json.loads(pack.old.get(PIN, pack.JOB+"/kernel-metadata.json"))
    require(m["metadata"] == expected and m["registration"] == PIN and
            meta["machine_shape"] == "NvidiaTeslaT4", "deployment mismatch")
    for k in expected.keys()-{"code_file", "docker_image_pinning_type"}:
        require(meta[k] == expected[k], "returned "+k)
    require(m["files"] == {f: sha256(pack.old.get(PIN, f)).hexdigest() for f in pack.FILES},
            "code fingerprint")
    history = record["history"]
    labels = [r["event"] for r in history]
    stamps = [r["time"] for r in history]
    require(stamps == sorted(stamps) and labels[:3] == ["SUBMIT","VERSION_1","RUNNING"]
            and labels[-1] == "COMPLETE" and set(labels[3:-1]) <= {"RUNNING","POLL_ERROR"}
            and 0 <= stamps[0]-m["issued"] <= stamps[2]-m["issued"] < CFG["queue_seconds"], "queue")
    launch, doc = json.loads(record["launcher_json"]), record["probe"]
    require(sha256(record["launcher_json"].encode()).hexdigest() == record["launcher_sha256"]
            and sha256((json.dumps(doc, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()).hexdigest()
            == record["device_sha256"], "receipt hashes")
    r, p = doc["results"], doc["provenance"]
    require(p["git_dirty"] is False and p["git_commit"] == launch["source"] == m["projection"]
            and p["entry_point"]["sha256"] == m["files"][pack.RUNNER] and p["entry_point"]["clean"]
            and p["config_sha256"] == provenance.config_sha256(p["config"])
            and p["config"] == dict(policy=CFG, projection=m["projection"], registration=PIN, payload=m["bundle"])
            and launch["payload"] == m["bundle"] and launch["registered"] == PIN
            and p["seed"] == CFG["disposable_seed"] and r["inputs"] == CFG["input_sha256"]
            and p["python_version"] == CFG["python"] and p["packages"] == CFG["pins"] | {"torch": CFG["torch"]}
            and r["torch"] == CFG["torch"], "invalid probe provenance")
    require(launch["issued"] == m["issued"] and 0 < launch["started"]-m["issued"] < CFG["queue_seconds"]
            and 0 < launch["wall_seconds"] < CFG["timeout_seconds"]-(launch["started"]-m["issued"])
            and 0 < launch["peak_scratch"] < CFG_LIMITS["disk_gb"]*10**9
            and 0 < len(launch["cards"]) == r["cards"] <= CFG["allocated_t4_max"]
            and all("T4" in c for c in launch["cards"]) and r["cpu_threads"] == CFG["workers"],
            "execution bounds")
    require(launch["success"] is r["passed"], "inconsistent verdicts")
    return accepted(CFG, m, launch, doc)



def receipt():
    manifest, meta = deployment()
    folder = JOB/"output/d471"
    source = folder/"readiness.json"
    raw = (folder/"execution.json").read_bytes()
    history = [json.loads(line) for name in ("events", "terminal")
               for line in (JOB/(name+".jsonl")).read_text().splitlines()]
    return dict(package=manifest, returned=meta, history=history, launcher_json=raw.decode(),
                launcher_sha256=sha256(raw).hexdigest(), device_sha256=sha256(source.read_bytes()).hexdigest(),
                probe=results_io.read_results(source))


def archive():
    require(not OUT.exists() and not DEVICE.exists(), "closed receipt")
    record = receipt()
    passed = check(record)
    prov = provenance.collect(seed=CFG["disposable_seed"], config=CFG, entry_point=__file__,
                              dataset_version="Private Kaggle readiness v1 receipt", repo_root=ROOT)
    require(not prov["git_dirty"], "unclean verifier")
    source = JOB/"output/d471/readiness.json"
    DEVICE.parent.mkdir(parents=True, exist_ok=True)
    with DEVICE.open("xb") as f:
        f.write(source.read_bytes())
    record.pop("probe")
    results_io.write_results(OUT, results=dict(record, accepted=passed), provenance=prov)


def report():
    stored = results_io.read_results(OUT)
    p = stored["provenance"]
    require(not p["git_dirty"] and p["config"] == CFG and
            p["entry_point"]["sha256"] == sha256(Path(__file__).read_bytes()).hexdigest(),
            "verifier drift")
    record = stored["results"] | {"probe": results_io.read_results(DEVICE)}
    passed = check(record)
    require(passed is record["accepted"] and not passed, "verdict drift")
    m = record["package"]
    launch = json.loads(record["launcher_json"])
    r = record["probe"]["results"]
    require(r["stage"] == CFG["order"][0] and list(r["trials"]) == [r["stage"]]
            and "timings" not in r and "attempts" not in r and "protected_seconds" not in r
            and r["failure"] == "ValueError CPU/GPU parity", "different stop")
    row = r["trials"][r["stage"]]
    table = row["parity"]
    from lenser.d471_readiness import decision
    failures = sorted(k for k,v in table.items() if v["mismatches"])
    require(failures and failures == sorted(row["failed"]) and not decision(table)
            and all(decision(row["reference"][d]) for d in ("cpu", "cuda"))
            and all(v["cpu"] == v["gpu"] for v in table.values() if v["exact"]),
            "unexpected control outcome")
    print("# D-471 · Fixed-input readiness result\n")
    print("**BLOCKED** at", r["stage"], "·", r["failure"], "\n")
    print("[Registration](../research/P6_D471_readiness.md) · "
          "[Raw probe](../../results/kaggle/p6_s3_d471_readiness/v1/results.json) · "
          "[Deployment and timing](../../results/p6/s3_d471_readiness_v1.json)\n")
    print(f"Registration `{PIN}`  ")
    print(f"Private code root `{m['projection']}`  ")
    print(f"Launcher SHA-256 `{m['launcher']}`  ")
    print(f"Probe SHA-256 `{record['device_sha256']}`\n")
    print("## Numerical evidence\n")
    print(f"Verified {len(m['files'])} projected files and {len(CFG['pins'])} pinned dependency versions. "
          f"All {sum(v['exact'] for v in table.values())} exact cross-device checks passed. "
          f"{len(failures)} floating-point comparisons failed.\n")
    print("Independent logit-level reference checks passed on each device. "
          "Exact inputs, initialization, masks and choices matched. "
          "Counts below are per tensor. Entries can overlap across rows.\n")
    print("| Quantity | Outside limit | Compared | Maximum absolute difference |")
    print("|---|---:|---:|---:|")
    for key, a in sorted(table.items()):
        print(f"| `{key}` | {a['mismatches']} | {a['elements']} | {a['max_abs']:.8g} |")
    print("\n| Device | Reference tensors passed | Auxiliary gradient difference norm | Transfer s | Cold step s |")
    print("|---|---:|---:|---:|---:|")
    for dev in ("cpu", "cuda"):
        print(f"| {dev} | {len(row['reference'][dev])} | {row['diagnostic'][dev]:.9g} | "
              f"{row['seconds'][dev+'_transfer']:.6f} | {row['seconds'][dev]:.6f} |")
    print("\n## Time and resources\n")
    timestamps = record["history"]
    print(f"Submission to first RUNNING poll {timestamps[2]['time']-timestamps[0]['time']:.3f} s. "
          f"Submission to first COMPLETE poll {timestamps[-1]['time']-timestamps[0]['time']:.3f} s. "
          f"First RUNNING poll {timestamps[2]['time']-m['issued']:.2f} s after issuance. "
          f"Launcher start {launch['started']-m['issued']:.2f} s. "
          f"First COMPLETE poll {timestamps[-1]['time']-m['issued']:.2f} s. "
          "Polls give observation times only.\n")
    print(f"Allocated {r['cards']} × {r['device']}, active {CFG['active_t4']}. "
          f"CPU threads {r['cpu_threads']}. Launcher {launch['wall_seconds']:.3f} s, setup through install {r['setup_seconds']:.3f} s, "
          f"probe after imports {r['process_seconds']:.3f} s, CPU process {r['cpu_seconds']:.3f} s. "
          f"Peak Torch allocation {r['peak_cuda_bytes']} B, peak RSS {r['peak_rss_kib']} KiB, "
          f"largest sampled scratch {launch['peak_scratch']} B.\n")
    print(f"Projection microbenchmark, seconds · plain {r['projection_seconds']['plain']}, "
          f"protected {r['projection_seconds']['protected']}. "
          f"Ratio of sums {r['projection_ratio']:.4f}. Opposite orders, repeated artificial block. "
          "No full protected fit or warm throughput estimate.\n")
    s = CFG["timeout_seconds"]/3600
    g = s*len(launch["cards"])
    print(f"Conservative reservation {g:.2f} T4-hours and {s:.2f} CPU wall hours. "
          f"Original envelope after reservation {CFG_LIMITS['kaggle_single_gpu_hours']-g:.2f} T4-hours "
          f"and {CFG_LIMITS['kaggle_cpu_wall_hours_including_fixtures']-s:.2f} CPU wall hours. "
          "This is budget accounting only. It grants no allocation or authorization.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        archive()
    elif sys.argv[1:]:
        raise SystemExit("only --archive or read-only report")
    else:
        report()
