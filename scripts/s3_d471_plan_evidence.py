"""Read committed summaries and compute paper-only bounds. No Torch or input generation."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_d471_design import design

BASE = "bd9fb7c64f08bbcf4cb5d5cf3cb847b1b596ec3c"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def archived(path):
    raw = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT)
    require(raw == (ROOT/path).read_bytes(), "closed archive changed")
    return raw


def read_job(name):
    raw = archived(f"results/kaggle/p6_s3_d471_{name}/v1/results.json")
    receipt = json.loads(archived(f"results/p6/s3_d471_{name}_v1.json"))
    doc = json.loads(raw)
    ledger = receipt["results"]
    launch = json.loads(ledger["launcher_json"])
    policy = receipt["provenance"]["config"]
    require(sha256(raw).hexdigest() == ledger["device_sha256"]
            and sha256(ledger["launcher_json"].encode()).hexdigest() == ledger["launcher_sha256"]
            and doc["provenance"]["git_commit"] == launch["source"]
            and not doc["provenance"]["git_dirty"] and not policy["science"]
            and doc["results"]["cards"] == len(launch["cards"]), "receipt identity")
    return doc["results"], policy


def excluded(error, terms):
    """Conservative exclusion using |reference| only, never identify a breach."""
    k = 2*terms + 2
    u, v = k*2.**-24, k*2.**-53
    require(0 < u < 1 and v < 0.1, "invalid reduction length")
    require(error["value"]-error["ref"] == error["signed"], "signed residual")
    # For direct FP64, Ahat >= (1-2v)*abs(ref). Omit the 1/(1-v)
    # inflation, which more than covers evaluating the envelope itself.
    require(k >= 32, "insufficient safety margin")
    floor = Fraction(k, 2**24-k)*Fraction(2**53-2*k, 2**53)
    return abs(Fraction(error["signed"])) < floor*abs(Fraction(error["ref"]))


def derivatives(r):
    """Join receipts on direction, primitive and operand set. Omit no flagged edge."""
    graph = r["plan"]
    uses = [p for _, _, parents in graph for p in parents]
    for layer, kind, parents in reversed(graph):
        if kind != "conv":
            continue
        parent, = parents
        row = r["layers"][layer]
        for op, label in (("input0","dX"),("weight","dW"),("bias","db")):
            if op not in row["common"]:
                require(op == "input0" and parent == "asinh", "missing primitive")
                continue
            shared = row["common"][op]
            yield layer, label, "shared", shared["pair"], shared["cuda"], shared["roundoff"]["cuda"]
            if op == "input0":
                require(uses.count(parent) == 1, "ambiguous gradient edge")
                own = r["layers"][parent]["incoming"]["cuda"]
                pair = r["grad"][parent]["pair"]
            else:
                own = row["own"]["cuda"][op]
                pair = row["params"][layer+"."+op]["pair"]
            yield layer, label, "native", pair, own["error"], own["roundoff"]


def inventory(r):
    rows = list(derivatives(r))
    conv = {k for k,kind,_ in r["plan"] if kind == "conv"}
    require(set(r["layers"]) == {k for k,_,_ in r["plan"]}
            and len(r["plan"]) == len(r["layers"])
            and conv == set(r["backends"]["cuda"]), "invalid graph")
    expected = {(k,d,m) for k,kind,parents in r["plan"] if kind == "conv"
                for d in ("dX","dW","db") if d != "dX" or parents != ["asinh"]
                for m in ("native","shared")}
    require(len(rows) == len(expected) and {x[:3] for x in rows} == expected, "derivative coverage")
    require(sum(b["excess"] for *_, b in rows) == r["checks"]["conditional_excess"] > 0,
            "unmapped conditional excess")
    for _, _, _, pair, err, bound in rows:
        require(pair["size"] == err["size"] and bound["terms"] > 0, "different shapes")
    return rows


def traffic(spec, b):
    """Padded direct multiplies per batch. Include two auxiliary passes where required."""
    channels = spec["learning"]["channels"]
    h = spec["physics"]["observation"]["crop"]
    widths = [h//(2**i) for i in range(len(channels))]
    require(widths[-1]*2**(len(channels)-1) == h, "grid")
    blocks = list(zip(widths, [1]+channels[:-1], channels, strict=True))
    blocks += [(widths[i], channels[i]+channels[i+1], channels[i])
               for i in reversed(range(len(channels)-1))]
    fwd = b*(sum(w*w*9*(i+o)*o for w, i, o in blocks) + h*h*channels[0])
    rev = 2*fwd - b*h*h*9*channels[0]  # no derivative of the model input
    return fwd, rev


def estimates(spec, primitive, alt, ledger):
    v = design(spec)
    learn, lim = spec["learning"], spec["limits"]
    gpu, cpu = lim["kaggle_single_gpu_hours"], lim["kaggle_cpu_wall_hours_including_fixtures"]
    for result, policy in ledger:
        cost = policy["timeout_seconds"]/3600
        gpu -= cost*result["cards"]
        cpu -= cost
    b = 2*learn["blocks_per_update"]*spec["sources"]["training_sources_per_block"]
    p = ledger[-1][1]
    require(b == p["controls"]["kaggle"]["pairs"]*2, "wrong batch")
    c = learn["channels"][0]
    h = spec["physics"]["observation"]["crop"]
    x,w,g = (primitive["patterns"][k]["maximum_integer"] for k in ("X","W","G"))
    bounds = (c*primitive["kernel"]**2*w*g, b*h*h*x*g, b*h*h*g)
    require(max(bounds)<2**24, "exactness budget")
    print("## Prospective arithmetic only\n")
    print(f"Proposed caps from the pinned policy · {p['timeout_seconds']} s including setup, "
          f"{p['queue_seconds']} s queue ceiling, {p['workers']} CPU worker, "
          f"{p['active_t4']} active of at most {p['allocated_t4_max']} allocated T4s, "
          f"{lim['disk_gb']} GB scratch. No authorization.\n")
    require(primitive["calls"] == {"cpu":1,"cuda":1} and primitive["retries"] == 0
            and primitive["submissions_if_approved"] == 1, "scope")
    print(f"Target {primitive['target']}, batch {b}, channels in and out {c}, square width {h}. "
          f"Integer absolute-sum ceilings for dX, dW, db are {bounds[0]:,}, {bounds[1]:,}, "
          f"{bounds[2]:,}. All below {2**24:,}. No inputs were generated.\n")
    f, rev = traffic(spec, b)
    methods = len(learn["methods"])
    require(alt["auxiliary_trajectories"] == ["paired", "swapped"]
            and alt["extra_reverse_passes_each"] == 2, "auxiliary workload")
    passes = methods + len(alt["auxiliary_trajectories"])*alt["extra_reverse_passes_each"]
    work = v["steps"]*(methods*f+passes*rev)
    print(f"Direct dense arithmetic including padded taps. Forward {f:,} multiplies per batch, "
          f"reverse {rev:,}. For {v['learned_steps']:,} learned steps including auxiliary "
          f"passes, {work:,} convolution multiplies plus the corresponding additions. "
          "Excludes all other work, storage and overhead.\n")
    reserve = alt["resource_planning"]
    print(f"Planning allowance outside training {reserve['non_training_t4_hours']} T4-hour, "
          f"outside Guarded {reserve['non_guarded_cpu_wall_hours']} CPU wall hours. "
          f"Guarded denominator {v['images']} image fits before any repeats. "
          "Use original caps and full reservation charges.\n")
    print("|Case|T4-hours left|CPU wall hours left|Allocated T4s|Max ms/step after allowance|"
          "Required direct Gmult/s|Standalone CPU s/image|Joint CPU s/image|")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, charge in (("Current",0),("If approved and fully charged",p["timeout_seconds"]/3600)):
        gleft, cleft = gpu-charge*p["allocated_t4_max"], cpu-charge
        for cards in range(1,p["allocated_t4_max"]+1):
            seconds = (gleft-reserve["non_training_t4_hours"])*3600/cards
            wall = (cleft-reserve["non_guarded_cpu_wall_hours"])*3600/v["images"]
            joint = wall - gleft*3600/cards/v["images"]
            require(seconds > 0 and joint > 0, "no time")
            print(f"|{name}|{gleft:.2f}|{cleft:.2f}|{cards}|{seconds*1000/v['learned_steps']:.4f}|"
                  f"{work/seconds/1e9:.2f}|{wall:.4f}|{joint:.4f}|")
    print("\nOne active GPU even when two are allocated. Standalone is a marginal ceiling "
          "ignoring GPU sessions. Joint deducts the entire remaining GPU allocation at that "
          "card count from CPU wall time as well. No overlap credit. Any unbudgeted overhead "
          "or replay cuts the rates available. These are planning constraints, not timings or approval.")


def report():
    ledger = [read_job(k) for k in ("readiness","backward")]
    old, r = [item[0] for item in ledger]
    policy = ledger[-1][1]
    require(old["passed"] is False and r["measured"] and r["stage"] == "complete", "scope")
    plans = [yaml.safe_load((ROOT/f"configs/p6_s3_d471_{k}_plan_v1.yaml").read_text())
             for k in ("primitive","transparent")]
    require(all(x["authorized"] is False and x["parent"] == BASE and x["science"] is False
                and x["holdout"] == "sealed" for x in plans), "design only")
    spec = yaml.safe_load(archived(plans[1]["inherit"]))
    require(policy == yaml.safe_load(archived(plans[0]["inherit"])), "policy drift")
    print("# D-471 · Archived convolution evidence and planning limits\n")
    print(f"Base `{BASE}`. [Readiness](P6_D471_readiness.md) · [Backward trace](P6_D471_backward.md)"
          " · [Method](../research/P6_D471_execution.md) · [Reader](../../scripts/s3_d471_plan_evidence.py)\n")
    for label, (device, cfg) in zip(("Readiness","Backward"), ledger, strict=True):
        print(f"* {label} · {device['device']}, Torch {device['torch']}, "
              f"build CUDA {device['cuda']}, cuDNN code {device['cudnn']}, "
              f"Torch revision `{device.get('torch_git','unrecorded')}`, image `{cfg['image']}`.")
    rows = inventory(r)
    flagged = [row for row in rows if row[-1]["excess"]]
    print(f"\n{len(flagged)} of {len(rows)} derivative rows have CUDA conditional excesses "
          f"({sum(x[-1]['excess'] for x in rows):,} overlapping element checks across "
          f"{len({x[:2] for x in flagged})} layer and derivative combinations). "
          f"{sum(x[3]['outside']>0 for x in flagged)} of those rows also fail CPU/GPU tolerance "
          f"and {sum(x[4]['outside']>0 for x in flagged)} fail local GPU/FP64 tolerance. "
          f"At {sum(excluded(e,b['terms']) for *_,e,b in flagged)} of the flagged rows, "
          "even a conservative lower bound rules out the displayed local error index as "
          "a conditional violation under the direct FP64 reference assumptions. "
          "This test alone cannot classify the remaining indices.\n")
    print("Rows with a conditional excess or cross-device failure. dX native uses the "
          "unique receiving edge. Pair counts compare CPU and GPU. The index and signed "
          "error are local CUDA versus FP64. The maximum ratio can occur elsewhere.\n")
    print("|Layer|Derivative|Operands|Pair outside|CPU vs FP64 outside|GPU vs FP64 outside|CUDA excess|Peak ratio|"
          "Local flat index|Signed error|Index excluded?|")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for k,t,m,p,e,q in rows:
        if not (p["outside"] or q["excess"]):
            continue
        status = "n/a" if not q["excess"] else "yes" if excluded(e,q["terms"]) else "unknown"
        op = {"dX":"input0", "dW":"weight", "db":"bias"}[t]
        layer = r["layers"][k]
        if m == "shared":
            cpu = layer["common"][op]["cpu"]
        elif t == "dX":
            parent, = next(parents for name, _, parents in r["plan"] if name == k)
            cpu = r["layers"][parent]["incoming"]["cpu"]["error"]
        else:
            cpu = layer["own"]["cpu"][op]["error"]
        print(f"|{k}|{t}|{m}|{p['outside']}|{cpu['outside']}|{e['outside']}|{q['excess']}|{q['max_fraction']:.7g}|"
              f"{e['index']}|{e['signed']:+.8g}|{status}|")
    print("\nEach device uses its corresponding local reference. Exclusion concerns only "
          "the conditional test. Rows overlap. Disjoint flags by row cannot exclude effects "
          "propagating to other layers.\n")
    estimates(spec, *plans, ledger)


if __name__ == "__main__":
    report()
