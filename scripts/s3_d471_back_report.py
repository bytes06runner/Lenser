"""Audit the one registered backward submission. Never launch, fit or replay."""
import ast
from base64 import b64decode
from hashlib import sha256
import json
import math
import zlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d471_back_pack as pack
from lenser.d471_backward import checks

PIN = "219d8411c06641fb9ff3e884adc2a4eee9b70f01"
JOB = ROOT/"logs/private/d471back"
DEVICE = ROOT/"results/kaggle/p6_s3_d471_backward/v1/results.json"
OUT = ROOT/"results/p6/s3_d471_backward_v1.json"
CFG = yaml.safe_load(pack.old.get(PIN, pack.CONFIG))
SPEC = yaml.safe_load(pack.old.get(PIN, pack.old.SPEC))
CFG_LIMITS = SPEC["limits"]
MAC = ROOT/"results/p6/s3_d471_backward_mac_v1.json"
PRIOR = "results/p6/s3_d471_readiness_v1.json"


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
            and sha256(b64decode(grid, validate=True)).hexdigest() == CFG["controls"]["kaggle"]["sha256"]["sites"],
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
            and p["seed"] == CFG["controls"]["kaggle"]["seed"] and r["inputs"] == CFG["controls"]["kaggle"]["sha256"]
            and p["python_version"] == CFG["python"] and p["packages"] == CFG["pins"] | {"torch": CFG["torch"]}
            and r["torch"] == CFG["torch"], "invalid probe provenance")
    require(launch["issued"] == m["issued"] and 0 < launch["started"]-m["issued"] < CFG["queue_seconds"]
            and 0 < launch["wall_seconds"] < CFG["timeout_seconds"]-(launch["started"]-m["issued"])
            and 0 < launch["peak_scratch"] < CFG_LIMITS["disk_gb"]*10**9
            and 0 < len(launch["cards"]) == r["cards"] <= CFG["allocated_t4_max"]
            and all("T4" in c for c in launch["cards"]) and r["cpu_threads"] == CFG["workers"],
            "execution bounds")
    require(launch["success"] is r["measured"], "inconsistent verdicts")
    require(all(r[k]==CFG[k] for k in ("cuda","torch_git","cudnn")), "runtime")
    require(r["measured"] is True and r["stage"] == "complete" and "failure" not in r
            and r["checks"] == checks(r), "incomplete diagnostic")
    require(r["role"] == "kaggle" and 0 < r["setup_seconds"] < CFG["setup_seconds"]
            and stamps[-1]-m["issued"] < CFG["timeout_seconds"], "timing or role")
    require(sha256(MAC.read_bytes()).hexdigest() == record["mac_sha256"], "Mac digest")
    local = results_io.read_results(MAC)
    pack.mac_clearance(local, PIN, CFG)
    require(local["results"]["plan"] == r["plan"], "graph drift")
    witnesses(r)
    observed_update(r)
    excesses(r)
    dict(comparisons(r))
    return r["measured"]


def receipt():
    manifest, meta = deployment()
    folder = JOB/"output/d471"
    source = folder/"backward.json"
    raw = (folder/"execution.json").read_bytes()
    history = [json.loads(line) for name in ("events", "terminal")
               for line in (JOB/(name+".jsonl")).read_text().splitlines()]
    return dict(package=manifest, returned=meta, history=history, launcher_json=raw.decode(),
                mac_sha256=sha256(MAC.read_bytes()).hexdigest(),
                launcher_sha256=sha256(raw).hexdigest(), device_sha256=sha256(source.read_bytes()).hexdigest(),
                probe=results_io.read_results(source))


def archive():
    require(not OUT.exists() and not DEVICE.exists(), "closed receipt")
    record = receipt()
    measured = check(record)
    prov = provenance.collect(seed=CFG["controls"]["kaggle"]["seed"], config=CFG, entry_point=__file__,
                              dataset_version="Private Kaggle backward v1 receipt", repo_root=ROOT)
    require(not prov["git_dirty"], "unclean verifier")
    source = JOB/"output/d471/backward.json"
    DEVICE.parent.mkdir(parents=True, exist_ok=True)
    with DEVICE.open("xb") as f:
        f.write(source.read_bytes())
    record.pop("probe")
    results_io.write_results(OUT, results=dict(record, measured=measured), provenance=prov)


def reduce_witness(terms):
    """Recover a single reduction. FP32 products are exact in binary64."""
    arrays = []
    for entry in terms:
        buf = zlib.decompress(b64decode(entry["data"], validate=True))
        require(sha256(buf).hexdigest() == entry["sha256"], "operand digest")
        x = np.frombuffer(buf, dtype="<f4").reshape(entry["shape"])
        require(np.isfinite(x).all(), "nonfinite operands")
        arrays.append(x.astype(np.float64).ravel())
    require(len(arrays) in (1,2), "reduction arity")
    v = arrays[0] if len(arrays) == 1 else arrays[0]*arrays[1]
    y = v.astype(np.float32)
    total = math.fsum(v)
    if len(arrays) == 1:
        # Every finite binary32 number is an integer multiple of 2**-149.
        units = sum(map(int, np.ldexp(v, 149)))
        require(math.ldexp(float(units), -149) == total, "integer sum disagreement")
    return dict(n=len(v),exact=total,absolute=math.fsum(abs(v)),
                ascending_index=float(np.cumsum(y,dtype=np.float32)[-1]),
                descending_index=float(np.cumsum(y[::-1],dtype=np.float32)[-1]))


def witnesses(r):
    results = {}
    for key in ("native_witness", "witness"):
        if key not in r:
            continue
        w = r[key]
        row = r["layers"][w["layer"]]
        native = key == "native_witness"
        param = w["layer"]+"."+w["key"]
        pair = (row["params"][param] if native else row["common"][w["key"]])["pair"]
        require(pair["outside"] and pair["index"] == w["index"]
                and abs(pair["signed"]) > pair["tolerance"], "not a breach")
        for d, x in (("cpu",pair["ref"]),("cuda",pair["value"])):
            record = w[d] if native else w
            a = reduce_witness(record["terms"])
            exact = row["own"][d][w["key"]]["at_peak"] if native else w["value"]
            require(abs(exact-a["exact"]) <= (2*a["n"]+2)*2**-53*a["absolute"]+1.e-300,
                    "double sum disagreement")
            a.update(observed=x, error=x-a["exact"], parameter=param,index=w["index"])
            if native:
                a["delta"] = w[d]["step"]
            results[key+"_"+d] = a
    require(len(results) == 4, "missing reduction evidence")
    return results


def comparisons(r):
    """Traverse the registered graph, never the alphabetical order of JSON keys."""
    plan = [name for name, _, _ in r["plan"]]
    layers = r["layers"]
    require(len(plan) == len(layers) and set(plan) == set(layers) == set(r["grad"]), "graph")
    params = {f"{k}.{p}": layers[k]["params"][f"{k}.{p}"]
              for k in reversed(plan) if "params" in layers[k] for p in ("weight", "bias")}
    require(set(params) == set(r["seeded"]) == set(r["adam"]), "parameter coverage")
    shared = {k: layers[k.split(".")[0]]["common"][k.split(".")[1]] for k in params}
    yield "Graph forward", {k: r["values"][k] for k in ["counts", "truediv", "asinh"]+plan}
    yield "Isolated forward", {k: layers[k]["common"]["forward"] for k in plan}
    for kind in ("relu", "pool"):
        yield kind+" switches", {k: r["route"][k] for k, t, _ in r["plan"] if t == kind}
    yield "Objective including choices", r["objective"]
    yield "Logit derivative", {"head": r["objective"]["logit_gradient"]}
    yield "Activation derivatives", {k: r["grad"][k] for k in reversed(plan)}
    yield "Isolated input derivatives", {k+"."+p: v for k in reversed(plan)
                                         for p, v in layers[k]["common"].items() if p.startswith("input")}
    yield "Parameter derivatives", params
    yield "Shared logit derivative", {k: r["seeded"][k] for k in params}
    yield "Shared local operands", shared
    for mode in ("chain", "common"):
        for item in ("first", "second", "update", "weight"):
            yield mode+" "+item, {k: r["adam"][k][mode][item] for k in params}


def excesses(r):
    """Independently inventory every nonzero conditional counter, with its operand set."""
    def descend(node, path):
        if isinstance(node, dict):
            if "excess" in node and node["excess"]:
                yield ".".join(path), node
            for key, sub in node.items():
                yield from descend(sub, path+[key])
    rows = list(descend(r, []))
    require(sum(v["excess"] for _, v in rows) == r["checks"]["conditional_excess"], "bound totals")
    return rows


def observed_update(r):
    key = max(r["adam"], key=lambda k: r["adam"][k]["chain"]["update"]["pair"]["max_abs"])
    item = r["adam"][key]
    peak, pair = item["peak_update"], item["chain"]["update"]["pair"]
    require(peak["index"] == pair["index"] and abs(pair["signed"]) == pair["max_abs"]
            and peak["cuda"]["observed"]-peak["cpu"]["observed"] == pair["signed"], "peak update")
    learn = SPEC["learning"]
    for d in ("cpu", "cuda"):
        g = peak[d]["gradient"]
        step = -learn["lr"]*(g/(abs(g)+1.e-8) + learn["weight_decay"]*peak["initial"])
        require(math.isclose(step, peak[d]["predicted"], rel_tol=2.e-15), "optimizer formula")
    return key, peak


def show_comparisons(groups):
    print("## Cross-device comparisons\n")
    print("Signed differences are GPU minus CPU. Columns count scalar comparisons, including "
          "overlapping checks. Sign changes include zero transitions. FP64 columns count each "
          "device outside tolerance against the independent reference. Shared local operands "
          "use the captured CPU inputs and incoming gradient. Chain uses native gradients. "
          "Common optimizer uses the same CPU gradients on both devices.\n")
    print("|Comparison|Elements|Unequal|Sign changes|Outside|CPU vs FP64|GPU vs FP64|")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for label, rows in groups.items():
        nums = [sum(v["pair"][k] for v in rows.values()) for k in ("size","different","sign","outside")]
        nums.extend(sum(v[d]["outside"] for v in rows.values()) for d in ("cpu","cuda"))
        print("|"+label+"|"+"|".join(map(str, nums))+"|")
    print("\nEarliest tensor in graph order, reversed for backpropagation. Weight precedes "
          "bias only to select a witness. Each entry gives the selected signed difference "
          "at the largest violation in that tensor, or its largest gap if all pass.\n")
    print("|Trace|First unequal|First outside|Flat index outside|Signed gap outside|Tolerance|")
    print("|---|---|---|---:|---:|---:|")
    for label, rows in groups.items():
        if label == "Objective including choices":  # A set of outputs, no registered node ordering.
            continue
        a = next((k for k, v in rows.items() if v["pair"]["different"]), None)
        b = next((k for k, v in rows.items() if v["pair"]["outside"]), None)
        first = f"{a} ({rows[a]['pair']['signed']:+.7g})" if a else "—"
        v = rows[b]["pair"] if b else None
        gap = f"{b}|{v['index']}|{v['signed']:+.9g}|{v['tolerance']:.9g}" if b else "—|—|—|—"
        print(f"|{label}|{first}|{gap}|")


def show_layers(r, groups):
    print("\n## Layer trace\n")
    print("Outside the original CPU/GPU tolerance by layer. Local means identical operands. "
          "A dash means that derivative was absent.\n")
    print("|Layer|Kind|Forward|Local forward|Output derivative|Weight|Bias|Local weight|Local bias|")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, t, _ in r["plan"]:
        nums = [groups[g][k]["pair"]["outside"] for g in
                ("Graph forward","Isolated forward","Activation derivatives")]
        for g in ("Parameter derivatives","Shared local operands"):
            nums.extend(groups[g].get(k+"."+p, {}).get("pair", {}).get("outside","—")
                        for p in ("weight","bias"))
        print(f"|{k}|{t}|"+"|".join(map(str, nums))+"|")
    print("\nSkip additions compared with double-precision sums of both incoming contributions.\n")
    print("|Junction|Device|Outside|Max absolute error|Conditional excess|")
    print("|---|---|---:|---:|---:|")
    for k, row in r["accumulation"].items():
        for d, v in row.items():
            e = v["error"]
            print(f"|{k}|{d}|{e['outside']}|{e['max_abs']:.8g}|{v['roundoff']['excess']}|")


def show_reductions(r):
    w = witnesses(r)
    a, b = w["native_witness_cpu"], w["native_witness_cuda"]
    c, d = w["witness_cpu"], w["witness_cuda"]
    require(a["parameter"] == c["parameter"] and a["index"] == c["index"]
            and a["parameter"].endswith(".bias"), "different witness")
    print(f"\n## First parameter breach · {a['parameter']} at index {a['index']}\n")
    print(f"Each sum contains {a['n']} binary32 terms. The accurate sums agree with an "
          "independent integer accumulation rounded to binary64. The last columns "
          "are illustrative sequential FP32 sums in flat and reverse order.\n")
    print("|Operands|Observed|Accurate sum|Observed − sum|Absolute sum|Flat|Reverse|")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, v in zip(("CPU","GPU","Shared CPU","Shared GPU"), (a,b,c,d), strict=True):
        print("|"+name+"|"+"|".join(f"{v[k]:.13g}" for k in
              ("observed","exact","error","absolute","ascending_index","descending_index"))+"|")
    print(f"\nNative gap {b['observed']-a['observed']:+.11g} = operand effect "
          f"{b['exact']-a['exact']:+.11g} + local reduction effect {b['error']-a['error']:+.11g}. "
          f"Shared-operand gap {d['observed']-c['observed']:+.11g}. "
          f"Native signed steps are {a['delta']:+.12g} on CPU and {b['delta']:+.12g} on GPU. "
          "Agreement with a sequential sum cannot establish a library's internal reduction order.\n")
    k, peak = observed_update(r)
    cpu, gpu = peak["cpu"], peak["cuda"]
    print(f"The largest native update difference occurs at {k}[{peak['index']}]. "
          f"Initial weight {peak['initial']:.10g}, full FP64 gradient {peak['ideal_gradient']:.10g}. "
          f"Native gradients {cpu['gradient']:+.10g} and {gpu['gradient']:+.10g}, "
          f"observed steps {cpu['observed']:+.10g} and {gpu['observed']:+.10g}. "
          f"The first-step formula applied to the native gradients predicts a gap of "
          f"{gpu['predicted']-cpu['predicted']:+.10g} against "
          f"{gpu['observed']-cpu['observed']:+.10g} measured.\n")


def show_resources(record):
    prior = json.loads(pack.old.get(pack.PARENT, PRIOR))
    old = prior["provenance"]["config"]
    require(prior["results"]["accepted"] is False, "previous gate")
    m, h = record["package"], record["history"]
    launch = json.loads(record["launcher_json"])
    r = record["probe"]["results"]
    local = results_io.read_results(MAC)["results"]
    print("## Execution and reservations\n")
    print(f"Registered `{PIN}`, isolated source `{m['projection']}`, {len(m['files'])} files. "
          f"Returned launcher SHA-256 `{m['launcher']}`. Device receipt `{record['device_sha256']}`. "
          f"Mac receipt `{record['mac_sha256']}`.\n")
    print(f"Mac control · Torch {local['torch']}, seed {CFG['controls']['mac']['seed']}, "
          f"{CFG['controls']['mac']['pairs']} pairs, {local['process_seconds']:.3f} s after imports, "
          f"{sum(local['checks'].values())} integrity or envelope flags. "
          "This control uses different inputs and a different build.\n")
    print(f"Private {pack.SLUG} version {h[1]['event'].split('_')[-1]} · "
          f"seed {CFG['controls']['kaggle']['seed']}, {CFG['controls']['kaggle']['pairs']} pairs. "
          f"Torch {r['torch']} at `{r['torch_git']}`, CUDA {r['cuda']}, cuDNN {r['cudnn']}. "
          f"Recorded convolution dispatch {sorted(set(r['backends']['cpu'].values()))} and "
          f"{sorted(set(r['backends']['cuda'].values()))}.\n")
    print(f"From issuance, first running poll {h[2]['time']-m['issued']:.3f} s "
          f"(queue ceiling {CFG['queue_seconds']} s), launcher start {launch['started']-m['issued']:.3f} s, "
          f"first completion poll {h[-1]['time']-m['issued']:.3f} s. "
          f"Launcher {launch['wall_seconds']:.3f} s, including setup through install "
          f"{r['setup_seconds']:.3f} s. Probe after imports {r['process_seconds']:.3f} s, "
          f"CPU process {r['cpu_seconds']:.3f} s. Poll times are observations.\n")
    print(f"Allocated {r['cards']} × {r['device']}, active {CFG['active_t4']}, "
          f"CPU threads {r['cpu_threads']}, peak Torch allocation {r['peak_cuda_bytes']} B, "
          f"peak RSS {r['peak_rss_bytes']} B, largest sampled scratch {launch['peak_scratch']} B.\n")
    hours = [cfg["timeout_seconds"]/3600 for cfg in (old, CFG)]
    gpu = [t*len(x["cards"]) for t,x in zip(hours,
            [json.loads(prior["results"]["launcher_json"]),launch], strict=True)]
    print(f"Charge the full {CFG['timeout_seconds']} s reservation · {gpu[-1]:.2f} T4-hours "
          f"and {hours[-1]:.2f} CPU wall hours. After [readiness](P6_D471_readiness.md) "
          f"and this diagnostic, {CFG_LIMITS['kaggle_single_gpu_hours']-sum(gpu):.2f} T4-hours "
          f"and {CFG_LIMITS['kaggle_cpu_wall_hours_including_fixtures']-sum(hours):.2f} "
          "CPU wall hours remain in the original limits. This grants no permission to use them.")


def report():
    stored = results_io.read_results(OUT)
    p = stored["provenance"]
    require(pack.old.get(p["git_commit"], "scripts/"+Path(__file__).name) == Path(__file__).read_bytes()
            and p["git_dirty"] is False and p["config"] == CFG and p["entry_point"]["clean"]
            and p["entry_point"]["sha256"] == sha256(Path(__file__).read_bytes()).hexdigest()
            and p["config_sha256"] == provenance.config_sha256(CFG)
            and p["seed"] == CFG["controls"]["kaggle"]["seed"], "archive provenance")
    record = stored["results"] | {"probe": results_io.read_results(DEVICE)}
    require(check(record) is record["measured"], "measurement state")
    r = record["probe"]["results"]
    rows = excesses(r)
    require(rows and all("cuda" in path.split(".") for path, _ in rows),
            "report requires a documented CUDA envelope stop")
    print("# D-471 · Backward arithmetic on fixed inputs\n")
    print("**UNRESOLVED.** The registered direct-sum model leaves discrepancies unexplained. "
          "A bias reduction reproduces a local discrepancy. No specific implementation defect "
          "is established. The previous readiness failure stands. No new readiness check, "
          "training or scientific inference is justified.\n")
    print("[Protocol](../research/P6_D471_backward.md) · [Audit](../audits/P6_D471_backward_review.md) · "
          "[Mac](../../results/p6/s3_d471_backward_mac_v1.json) · "
          "[Device](../../results/kaggle/p6_s3_d471_backward/v1/results.json) · "
          "[Receipt](../../results/p6/s3_d471_backward_v1.json)\n")
    print(f"Unchanged tolerance {CFG['atol']:g} + {CFG['rtol']:g} × absolute reference. "
          "Cross-device comparisons use CPU as the reference. Discrete choices require equality.\n")
    print("|Registered check|Flagged comparisons|\n|---|---:|")
    for k, v in sorted(r["checks"].items()):
        print(f"|`{k}`|{v}|")
    print()
    groups = dict(comparisons(r))
    show_comparisons(groups)
    show_reductions(r)
    print("## Conditional error model\n")
    print("All nonzero excess counts appear below. Some entries test the same derivatives on "
          "native and shared operands. Incoming names the tensor receiving the gradient. "
          "The ratios compare with the model for direct products and sums. The actual cuDNN "
          "algorithm and reduction order are unknown. Counts overlap and differ from parity failures.\n")
    print("|Path|Terms|Excess|Max error / model bound|\n|---|---:|---:|---:|")
    for k, v in rows:
        print(f"|`{k}`|{v['terms']}|{v['excess']}|{v['max_fraction']:.8g}|")
    show_layers(r, groups)
    print()
    show_resources(record)


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        archive()
    elif len(sys.argv) == 1:
        report()
    else:
        raise SystemExit("Usage: s3_d471_back_report.py [--archive]")
