"""D-471 fixed-input prerequisite. Never generate or load a scene."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import platform
import signal
import sys
import time

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"src")]
from lenser import provenance, results_io
from lenser.d471_numerics import run
from lenser.d471_status import status_panel
from scripts import s3_d471_package as pack

CFG = "configs/p6_s3_d471_numerics_v1.yaml"
HISTORY = "results/p6/s3_d471_mac_arithmetic_v1.json"
OUTPUT = ROOT/"results/p6/s3_d471_numerics_v1.json"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def registration():
    plan = yaml.safe_load((ROOT/CFG).read_text())
    ref = pack.git("rev-parse", "refs/tags/"+plan["registration"]+"^{commit}").decode().strip()
    require(pack.get(ref, CFG) == (ROOT/CFG).read_bytes(), "policy drift")
    pack.git("merge-base", "--is-ancestor", plan["parent"], ref)
    tag = plan["platform_tag"]
    require(pack.git("rev-parse", tag).strip() == b"152170421ca2c557f9f050e024f1dce35404f190",
            "unexpected platform registration")
    require(pack.git("rev-parse", plan["original_tag"]).strip() ==
            b"0f6448e30f98056fe9261e0e42783928884117f0", "unexpected original registration")
    pack.verify(ref)
    checked = {}
    for path in (*pack.FILES, "configs/p6_s3_d471_mac_v1.yaml", HISTORY):
        pin = plan["parent"] if path == HISTORY else tag
        data = pack.get(ref, path)
        require(data == pack.get(pin, path) == (ROOT/path).read_bytes(), "changed "+path)
        checked[path] = sha256(data).hexdigest()
    history = results_io.read_results(ROOT/HISTORY)
    records = history["results"]["records"]
    sources = {}
    for site, message, _ in records:
        name, line = site.split(":")
        source = pack.get(ref, "src/lenser/"+name).decode().splitlines()[int(line)-1].strip()
        require("@" in source and message.endswith(" encountered in matmul"), "unmapped warning")
        sources[site] = source
    return ref, dict(plan=plan, inputs=checked, expressions=sources,
                     archived_messages=dict(Counter(x[1] for x in records)),
                     baseline=yaml.safe_load(pack.get(ref, pack.SPEC)),
                     tests=yaml.safe_load(pack.get(ref, pack.POLICY))["tests"])


def collect():
    require(not OUTPUT.exists(), "existing record")
    ref, cfg = registration()
    require(provenance.git_commit(ROOT) == ref and not provenance.git_is_dirty(ROOT),
            "use only clean registration")
    policy = yaml.safe_load(pack.get(ref, pack.POLICY))
    pins = policy["runtime"]["pins"]
    plan = cfg["plan"]
    require(platform.system() == "Darwin" and platform.machine() == "arm64"
            and platform.python_version().startswith(policy["runtime"]["python"]+".")
            and np.__config__.CONFIG["Build Dependencies"]["blas"]["name"] == plan["backend"],
            "Mac reference stack required")
    require(all(os.environ.get(v) == str(plan["workers"]) for v in
                ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS")), "thread cap")
    # Seed is an identifier for the inherited protocol only. No stochastic functions.
    p = provenance.collect(seed=cfg["baseline"]["sources"]["master"], config=cfg,
                           packages=tuple(pins), dataset_version="D471 fixed arithmetic controls v1",
                           entry_point=__file__, repo_root=ROOT)
    require(p["packages"] == pins and not p["git_dirty"], "unverified dependencies")
    t = time.monotonic()
    result = dict(backend=plan["backend"], system=platform.platform(), passed=False)
    def timeout(*_):
        raise TimeoutError("fixed-input audit exceeded its budget")
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(plan["max_seconds"])
    try:
        result["algebra"] = run(cfg["baseline"], cfg["tests"], cfg["expressions"])
        result["fit"] = status_panel()
        result["passed"] = result["fit"]["passed"]
    except Exception as exc:
        result.update(error=type(exc).__name__, reason=str(exc)[:200])
    finally:
        signal.alarm(0)
    result["seconds"] = time.monotonic()-t
    if result["seconds"] > plan["max_seconds"]:
        result.update(passed=False, error="timeout")
    require(provenance.git_commit(ROOT) == ref and not provenance.git_is_dirty(ROOT),
            "source drift")
    require(not OUTPUT.exists(), "existing record")
    results_io.write_results(OUTPUT, results=result, provenance=p)
    print("Prerequisite", "PASS" if result["passed"] else "BLOCKED", result.get("error", ""),
          result.get("reason", ""), result.get("fit", {}).get("failures", []))
    return result["passed"]


def report():
    ref, cfg = registration()
    doc = results_io.read_results(OUTPUT)
    p, r = doc["provenance"], doc["results"]
    require(not p["git_dirty"] and p["git_commit"] == ref and p["config"] == cfg
            and p["config_sha256"] == provenance.config_sha256(cfg)
            and p["entry_point"]["sha256"] == sha256(pack.get(ref, "scripts/s3_d471_numerics.py")).hexdigest(),
            "unverified archive")
    lines = ["# D-471 · Numerical prerequisite", "",
             f"**{'PASS' if r['passed'] else 'BLOCKED'}** · {r['seconds']:.2f} s · "
             f"{r['backend']} · NumPy {p['packages']['numpy']} · SciPy {p['packages']['scipy']}.",
             "", "[Registration](../../configs/p6_s3_d471_numerics_v1.yaml) · "
             "[Record](../../results/p6/s3_d471_numerics_v1.json) · "
             "[Method](../research/P6_D471_numerics.md)", ""]
    if "error" in r:
        lines.append(f"Execution stopped at {r['error']}.")
    if "algebra" in r:
        a = r["algebra"]
        products = a["products"]
        require(set(cfg["expressions"]) == set(a["sites"]) == {x["site"] for x in products},
                "site coverage")
        lines.extend([f"The old log contained {sum(cfg['archived_messages'].values())} warnings "
                      f"at {len(a['sites'])} locations. "
                      f"The fixed panel compared {len(products)} products with "
                      f"{sum(x['entries'] for x in products):,} scalar results. "
                      f"Projection ranks covered 0 through {a['max_rank']}. "
                      f"Maximum absolute score discrepancy {a['max_score_error']:.5g}. "
                      f"Leaders matched on fixed inputs — {a['leaders_equal']}.", "",
                      "Warnings below use a fresh catch for each product. Their frequency "
                      "cannot be compared directly with the earlier log.", "",
                      "| Original location | Products | Products warning | Maximum absolute difference |",
                      "|---|---:|---:|---:|"])
        for site in a["sites"]:
            rows = [x for x in products if x["site"] == site]
            lines.append(f"| {site} | {len(rows)} | {sum(bool(x['warnings']) for x in rows)} | "
                         f"{max(x['max_abs'] for x in rows):.5g} |")
    if "fit" in r:
        f = r["fit"]
        bad = [k for k, v in f["entered"].items() if v != k.startswith("valid")]
        bad.extend(k for k, v in f["injected"].items() if v["entered"])
        require(sorted(bad) == sorted(f["failures"]), "failure set")
        require(bool(f["passed"]) == (not bad) and bool(r["passed"]) == (not bad and "error" not in r),
                "inconsistent decision")
        lines.extend(["", "## Fit status and fault controls", "",
                      f"SciPy returned success and exhaustion statuses {f['trf']} for least squares "
                      f"and {f['lbfgsb']} for L-BFGS-B. The probe stops before any science score.", "",
                      "| Case | Reached operator construction | Expected | Passed |",
                      "|---|---|---|---|"])
        for key, value in sorted(f["entered"].items()):
            expected = key.startswith("valid")
            lines.append(f"| {key} | {value} | {expected} | {value == expected} |")
        lines.extend(["", "Injected optimizer return values are deliberate negative controls. "
                      "They describe no historical fit.", "",
                      "| Injected fault | Reached operators | Projected norm finite | Passed |",
                      "|---|---|---|---|"])
        for key, v in sorted(f["injected"].items()):
            projected = v["projected_finite"] if v["projected_finite"] is not None else "N/A"
            lines.append(f"| {key} | {v['entered']} | {projected} | {not v['entered']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        sys.exit(0 if collect() else 2)
    require(len(sys.argv) == 1, "unexpected arguments")
    print(report())
