"""D-471 numerical safety gate. Default mode checks the closed archive only."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import platform
import signal
import sys
from tempfile import TemporaryDirectory
import time
import warnings

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"src")]
from lenser import provenance, results_io
from lenser import d471_safety_controls as controls
from scripts import s3_d471_package as pack

CONFIG = "configs/p6_s3_d471_safety_v1.yaml"
PRIOR = "results/p6/s3_d471_numerics_v1.json"
OUTPUT = ROOT/"results/p6/s3_d471_safety_v1.json"
ENTRY = "scripts/s3_d471_safety.py"
ADDED = (ENTRY, CONFIG, "src/lenser/d471_safety.py", "src/lenser/d471_safety_controls.py",
         "tests/test_d471_safety.py", "docs/research/P6_D471_safety.md")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def registration():
    cfg = yaml.safe_load((ROOT/CONFIG).read_text())
    ref = pack.git("rev-parse", "refs/tags/"+cfg["registration"]+"^{commit}").decode().strip()
    parent = cfg["parent"]
    pack.git("merge-base", "--is-ancestor", parent, ref)
    pack.verify(ref)
    old = results_io.read_results(ROOT/PRIOR)
    history = old["results"]["fit"]["failures"]
    require(old["provenance"]["git_commit"] == cfg["previous"] and history
            and not old["provenance"]["git_dirty"] and not old["results"]["passed"]
            and pack.git("rev-parse", "refs/tags/d471-fixed-algebra-v1").decode().strip()
            == cfg["previous"], "unverified blocked evidence")
    inputs = {}
    for path in (*pack.FILES, PRIOR, "scripts/s3_d471_package.py", *ADDED):
        data = pack.get(ref, path)
        require(data == (ROOT/path).read_bytes(), "changed " + path)
        if path not in ADDED:
            require(data == pack.get(parent, path), "frozen source drift " + path)
        inputs[path] = sha256(data).hexdigest()
    return ref, dict(plan=cfg, inputs=inputs, prior_failures=history,
                     baseline=yaml.safe_load(pack.get(ref, pack.SPEC)),
                     runtime=yaml.safe_load(pack.get(ref, pack.POLICY))["runtime"])


def verify(data, cfg):
    if "error" in data:
        require(data["passed"] is False, "aborted record cannot pass")
        return
    failures = controls.assess(data, cfg["prior_failures"], cfg["plan"])
    if data["seconds"] > cfg["plan"]["max_seconds"]:
        failures.append("timeout")
    if data["unexpected_warnings"]:
        failures.append("warnings")
    require(data["failures"] == failures and data["passed"] is (not failures), "verdict drift")


def run(data, cfg):
    data["convex"] = []
    data["active"] = dict(name="convex")
    controls.optimizer_parity(data["convex"], data["active"])
    data["valid"] = {}
    for name, args in cfg["plan"]["valid"].items():
        data["active"] = dict(name=name, phase="valid")
        data["valid"][name] = controls.compare_valid(*args, active=data["active"])
    data["negative"] = {}
    for name, args, _, _ in controls.fault_plan():
        require(name not in data["negative"], "duplicate fault")
        data["active"] = dict(name=name, phase="fault")
        data["negative"][name] = controls.fault_case(*args, active=data["active"])
    del data["active"]


def publish(output, data, prov):
    # Link an already complete result with exclusive create semantics.
    with TemporaryDirectory(dir=output.parent) as tmp:
        record = Path(tmp)/output.name
        results_io.write_results(record, results=data, provenance=prov)
        os.link(record, output)


def collect():
    require(not os.path.lexists(OUTPUT), "refuse existing record")
    ref, cfg = registration()
    plan, runtime = cfg["plan"], cfg["runtime"]
    require(provenance.git_commit(ROOT) == ref and not provenance.git_is_dirty(ROOT),
            "run only from the clean registration")
    require(platform.system() == "Darwin" and platform.machine() == "arm64"
            and platform.python_version().startswith(runtime["python"]+".")
            and np.__config__.CONFIG["Build Dependencies"]["blas"]["name"] == plan["backend"],
            "Mac reference stack required")
    require(all(os.getenv(k) == str(plan["workers"]) for k in
                ("OMP_NUM_THREADS", "NUMBA_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")), "worker limit")
    prov = provenance.collect(seed=cfg["baseline"]["sources"]["master"], config=cfg,
                              packages=tuple(runtime["pins"]), dataset_version="D471 safety controls v1",
                              entry_point=__file__, repo_root=ROOT)
    require(not prov["git_dirty"] and prov["packages"] == runtime["pins"], "package drift")

    def timeout(*_):
        raise TimeoutError("fixed control budget exceeded")

    data = dict(passed=False, backend=plan["backend"], platform=platform.platform())
    start = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(plan["max_seconds"])
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            run(data, cfg)
            data["failures"] = controls.assess(data, cfg["prior_failures"], plan)
        except Exception as exc:
            data.update(error=type(exc).__name__, reason=str(exc)[:200])
        finally:
            signal.alarm(0)
    data["seconds"] = time.monotonic() - start
    messages, unexpected = Counter(), Counter()
    for event in caught:
        msg = str(event.message)
        if issubclass(event.category, RuntimeWarning) and msg.endswith(" encountered in matmul"):
            messages[msg] += 1
        else:
            unexpected[f"{event.category.__name__} {msg}"] += 1
    data.update(matmul_warnings=dict(messages), unexpected_warnings=dict(unexpected))
    if "error" not in data:
        if data["seconds"] > plan["max_seconds"]:
            data["failures"].append("timeout")
        if unexpected:
            data["failures"].append("warnings")
        data["passed"] = not data["failures"]
    verify(data, cfg)
    require(provenance.git_commit(ROOT) == ref and not provenance.git_is_dirty(ROOT), "source drift")
    publish(OUTPUT, data, prov)
    print("PASS" if data["passed"] else "BLOCKED", data.get("failures", []),
          data.get("error", ""), data.get("reason", ""), data["seconds"])
    return data["passed"]


def report():
    ref, cfg = registration()
    doc = results_io.read_results(OUTPUT)
    p, r = doc["provenance"], doc["results"]
    require(not p["git_dirty"] and p["git_commit"] == ref and p["config"] == cfg
            and p["config_sha256"] == provenance.config_sha256(cfg)
            and p["packages"] == cfg["runtime"]["pins"]
            and p["entry_point"]["sha256"] == cfg["inputs"][ENTRY], "unverified record")
    verify(r, cfg)
    lines = ["# D-471 · Numerical safety guard", "",
             f"**{'PASS' if r['passed'] else 'BLOCKED'}** for the fixed controls only. "
             f"{r['seconds']:.2f} s on {r['backend']} at `{ref[:7]}`.", "",
             "[Registration](../../configs/p6_s3_d471_safety_v1.yaml) · "
             "[Method](../research/P6_D471_safety.md) · "
             "[Record](../../results/p6/s3_d471_safety_v1.json) · "
             "[Earlier failure](P6_D471_numerics.md)", ""]
    if "error" in r:
        return "\n".join(lines+[f"Stopped with {r['error']} during the fixed checks."])
    old = cfg["prior_failures"]
    rows = r["negative"]
    correct = {name: controls.passed_fault(rows[name], args[0], stage, reason)
               for name, args, stage, reason in controls.fault_plan()}
    lines += [f"Rejected as required before operator construction · {sum(correct.values())}/{len(rows)}. "
              f"Previously missed controls · {sum(correct[k] for k in old)}/{len(old)}.", "",
              "| Earlier control | Intercepted at | Operator calls | Passed |",
              "|---|---|---:|---|"]
    for key in old:
        case = rows[key]
        lines.append(f"| {key} | {case['reason']} | {case['operators']} | {correct[key]} |")
    lines += ["", "| Valid branch | Attempts | Operator calls | All fingerprints identical |",
              "|---|---:|---:|---|"]
    for key, case in r["valid"].items():
        lines.append(f"| {key} | {len(case['attempts'])} | {case['operators']} | "
                     f"{case['observed'] == case['reference']} |")
    lines += ["", "| Convex control | Status | Identical diagnostics |", "|---|---:|---|"]
    for row in r["convex"]:
        lines.append(f"| {row['solver']} | {row['status']} | {row['reference'] == row['observed']} |")
    lines += ["", f"Matrix warning events · {sum(r['matmul_warnings'].values())}. "
              f"Other warnings · {sum(r['unexpected_warnings'].values())}. "
              "The count spans repeated fixed control paths with per-call capture.", "",
              "Failures · " + (", ".join(r["failures"]) or "none") + ".", "",
              "The branch checks use controlled optimizer returns. The convex checks use real "
              "optimizer calls. No galaxy fits, localization rates or device timings were measured."]
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        raise SystemExit(0 if collect() else 2)
    if sys.argv[1:]:
        raise SystemExit("report mode takes no arguments")
    print(report())
