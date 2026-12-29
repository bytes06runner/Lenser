"""Post-run D-471 log audit and exact matrix control. No sampling or solver calls."""
from collections import Counter
from pathlib import Path
import argparse
import math
import platform
import re
import sys
import warnings

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from lenser import hashing, provenance, results_io
from scripts.s3_d471_receipt import assess, require
from scripts.s3_d471_design import design

RECEIPT = ROOT / "results/p6/s3_d471_mac_fixture_v1.json"
OUT = ROOT / "results/p6/s3_d471_mac_arithmetic_v1.json"
LOG = ROOT / "logs/private/d471run/mac-run.log"
EXP = re.compile(r"/src/lenser/(\w+\.py:\d+): RuntimeWarning: (.*)$")


def read_log(log, doc):
    p, r = doc["provenance"], doc["results"]
    registration = p["config"]["registration_commit"]
    expected = [f"Mac excluded fixtures {registration} {p['git_commit']}", "Spatial algebra complete"]
    expected += [f"Optics check {row['block']}" for row in r["render"]]
    expected += [f"Crop parity check {i+1}" for i in range(len(r["guard"]))]
    expected += ["Fixture decision True stage complete"]
    markers, records = [], []
    for line in log.splitlines():
        if "Warning:" in line:
            w = EXP.search(line)
            require(w and w[2].endswith(" encountered in matmul"), "unexpected warning")
            records.append([w[1], w[2], len(markers)])
        elif line.startswith(("Mac excluded", "Spatial algebra", "Optics check",
                              "Crop parity check", "Fixture decision")):
            markers.append(line)
        elif line.strip() and not line.startswith("  "):
            raise ValueError("unexpected log line")
    require(markers == expected, "incomplete or reordered log")
    return records


def control(rows, cols):
    # All sums are small exactly representable integers. Independent Python integer oracle.
    a = np.ones((rows, cols), dtype=np.float64)
    b = np.arange(cols, dtype=np.float64)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with np.errstate(all="warn"):
            product = a @ b
    return dict(shape=[rows, cols], exact=bool(np.all(product == sum(range(cols)))),
                warnings=[str(w.message) for w in caught])


def record(doc):
    p = doc["provenance"]
    require(not OUT.exists(), "existing audit")
    require(platform.platform() == doc["results"]["platform"]
            and platform.python_version() == p["python_version"]
            and np.__version__ == p["packages"]["numpy"], "wrong control environment")
    cfg = dict(receipt_sha256=hashing.file_sha256(RECEIPT), log_sha256=hashing.file_sha256(LOG),
               scope="post-run engineering control, no sampling", dtype="float64")
    stamp = provenance.collect(seed=p["seed"], config=cfg, entry_point=__file__, repo_root=ROOT,
                               packages=("numpy",), dataset_version="D471 Mac warning control v1")
    require(not stamp["git_dirty"], "dirty audit")
    spec = p["config"]["proposal"]
    side = spec["physics"]["observation"]["crop"]
    samples = spec["baseline"]["fit_sampling"]
    rows = (side * samples)**2
    # Initial terms then six harmonic basis columns, as in AngularFit.
    values = dict(records=read_log(LOG.read_text(), doc),
                  blas=np.__config__.CONFIG["Build Dependencies"]["blas"]["name"],
                  controls=[control(rows, width) for width in (5, 11)])
    results_io.write_results(OUT, results=values, provenance=stamp)


def report(doc, audit):
    c = doc["provenance"]["config"]
    spec = c["proposal"]
    assess(doc, c["policy"], spec)
    r, a = doc["results"], audit["results"]
    require(not audit["provenance"]["git_dirty"] and
            audit["provenance"]["config"]["receipt_sha256"] == hashing.file_sha256(RECEIPT),
            "unlinked diagnostics")
    budget = design(spec)
    seen = r["render"]
    n = len(r["guard"])//2
    durations = [row["seconds"] for row in r["guard"]]
    require(all(math.isfinite(t) and t > 0 for t in durations), "invalid latency")
    peak = max(durations)
    lines = ["# D-471 · Mac engineering audit", "",
             "[Receipt](P6_D471_fixture.md) · [Warning evidence](../../results/p6/s3_d471_mac_arithmetic_v1.json)",
             "", f"All {sum(len(x['checks']) for x in seen)} recorded optical checks passed. "
             f"Maximum clean discrepancy {max(max(x['clean_relative']) for x in seen):.5%}, "
             f"paired change {max(x['change_relative'] for x in seen):.5%}, "
             f"bending {max(max(x['deflection_relative']) for x in seen):.6g}.",
             "", f"On {n} distinct inputs all {3*n} field, output and map hash comparisons matched. "
             f"Maximum absolute reduction discrepancy {max(x['checks']['max_abs_error'] for x in r['guard']):.6g}.",
             "", "## Warnings and exact arithmetic", "",
             f"The log reported {len(a['records'])} warnings from matrix multiplication. "
             "These are emitted messages, not a count of invalid values.", ""]
    lines.extend(f"- {k} — {v}" for k, v in sorted(Counter(w[1] for w in a["records"]).items()))
    lines += ["", f"Separate post-run control on {a['blas']}. "
              "Multiply a matrix of ones by consecutive integers beginning at zero. "
              "Compare every row with an integer sum.", ""]
    for x in a["controls"]:
        lines.append(f"- {x['shape'][0]} × {x['shape'][1]} · exact {x['exact']} · "
                     f"{len(x['warnings'])} warnings")
    lines += ["", "This control cannot certify intermediate detector operations. "
              "Both passes used the same backend.", "", "## Resource check", "",
              f"The slowest observed crop took {peak:.3f} s. Charging that time for "
              f"each of {budget['images']} planned images gives {peak*budget['images']/3600:.2f} "
              "single-worker hours for a single pass on this Mac. This illustrative calculation "
              "excludes generation, startup, training and repeats. It is neither a worst-case "
              "bound nor a Kaggle throughput measurement. Training time remains unknown."]
    return "\n".join(lines)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--record-control", action="store_true")
    args = cli.parse_args()
    receipt = results_io.read_results(RECEIPT)
    if args.record_control:
        record(receipt)
    else:
        print(report(receipt, results_io.read_results(OUT)))
