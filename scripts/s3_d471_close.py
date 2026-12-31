"""Read-only scalar analysis of the closed receipts. No tensor or device path."""
from fractions import Fraction as Q
from hashlib import sha256
import json
from math import isqrt, prod
from pathlib import Path
import struct
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d471_plan_evidence as archive
from scripts import s3_d471_dw2_report as timing
from scripts.s3_d471_design import design

require = archive.require
PIN = "182a9586da8270ba3d5122b8a747d117fab97b11"
POLICY = ROOT/"configs/p6_s3_d471_close_v1.yaml"
OUT = ROOT/"results/p6/s3_d471_close_v1.json"
LABEL = "D471 closed controls and paper schedule at "+PIN
PARAM = yaml.safe_load(POLICY.read_bytes())


def read(name):
    path = ROOT/name
    raw = subprocess.check_output(["git", "show", PIN+":"+str(path.relative_to(ROOT))], cwd=ROOT)
    require(raw == path.read_bytes(), "snapshot drift "+str(name))
    return raw


def quantum(x, bits=24):
    """ULP within a normal binade. Only the normal range is needed."""
    x = abs(Q(x))
    require(x > 0, "zero has no normal binade")
    exponent = x.numerator.bit_length()-x.denominator.bit_length()
    exponent -= int(x < Q(2)**exponent)
    require(-126 <= exponent <= 127 and bits in (24, 53), "outside analysis domain")
    return Q(2)**(exponent+1-bits)


def rn(x, bits=24):
    if not x:
        return Q(0)
    step = quantum(x, bits)
    return step*round(Q(x)/step)  # Fraction.__round__ uses exact half-to-even


def root32(x):
    """Nearest-even sqrt by comparing the radicand to the squared midpoint."""
    require(x > 0, "positive radicand")
    power = x.numerator.bit_length()-x.denominator.bit_length()
    power -= int(x < Q(2)**power)
    unit = quantum(Q(2)**(power//2))
    scaled = x/(unit*unit)
    n = isqrt(scaled.numerator//scaled.denominator)
    mid = Q(2*n+1, 2)**2
    return (n+int(scaled > mid or (scaled == mid and n%2)))*unit


def hex32(x):
    require(x == rn(x), "not binary32")
    return struct.pack(">f", float(x)).hex()


def first_step(p, g, rate, decay, eps):
    return -rate*(decay*p + g/(abs(g)+eps))


def stored(p, g, rate, decay, eps, b1, b2):
    """One explicit scalar rounding order. No assertion of the internal instruction trace."""
    decay_factor = rn(1-rate*decay)
    decayed = rn(p*decay_factor)
    m = rn(g*rn(1-b1))
    v = rn(rn(g*rn(1-b2))*g)
    denom = rn(rn(root32(v)/root32(1-b2)) + rn(eps))
    adaptive = rn(rn(-rn(rate/(1-b1))*m)/denom)
    return decayed, rn(decayed+adaptive)


def reconstruct(rows, device, learn, policy, gates):
    """Recover a unique candidate under the archived first-step formula and lattice."""
    w = rows["weight"][device]
    u = rows["update"][device]
    require(w["index"] == u["index"] and w["size"] == u["size"], "unpaired extrema")
    r, s = Q(w["ref"]), Q(u["ref"])
    actual, change = Q(w["value"]), Q(u["value"])
    rate, decay = (Q(str(learn[k])) for k in ("lr","weight_decay"))
    eps = Q(policy["epsilon"])
    b1, b2 = map(Q, policy["betas"])
    unit = Q(2)**-policy["initial_fraction_bits"]
    p = round((r-s)/unit)*unit
    # Both reference fields come from the same rounded FP64 step.
    require(abs(p+s-r) < unit/2 and rn(p+s,53) == r and p == rn(p)
            and rn(p-unit+s,53) < r < rn(p+unit+s,53)
            and abs(p) <= 1 and actual == rn(actual) and rn(actual-p) == change, "initial lattice")
    error = policy["fp64_error_units"] * Q(1,2**53)*rate*(1+abs(p*decay))

    def inverse(step):
        z = -step/rate-decay*p
        require(abs(z) < 1, "inverse domain")
        return eps*z/(1-abs(z))

    low, high = inverse(s+error), inverse(s-error)
    g = rn(low)
    require(low <= g <= high and g == rn(high) and g != 0, "gradient not uniquely identified")
    ideal = first_step(p,g,rate,decay,eps)
    require(abs(ideal-s) <= error, "inconsistent ideal")
    # Independently check the trace formula with every reference operation rounded to FP64.
    dbl = lambda a: rn(a,53)
    step64 = -dbl(dbl(rate)*dbl(dbl(dbl(decay)*p)+dbl(g/dbl(abs(g)+dbl(eps)))))
    require(step64 == s, "FP64 reference drift")
    tol = float(gates["atol"])+float(gates["rtol"])*abs(u["ref"])
    require(tol == u["tolerance"] and u["signed"] == float(change-s)
            and (abs(change-s) > Q(tol)) == bool(u["outside"]), "reference gate drift")
    nearest = rn(p+ideal)
    best = abs(rn(nearest-p)-ideal)
    decayed, stage = stored(p,g,rate,decay,eps,b1,b2)
    # A single nearest mode suffices for an extrema comparison. For a failed witness
    # also verify that both adjacent weights are worse after the stored subtraction.
    if u["outside"]:
        gap = quantum(nearest)
        require(all(rn(nearest+i*gap) == nearest+i*gap and
                    abs(rn(nearest+i*gap-p)-ideal) >= best for i in (-1,1))
                and actual-p == change and nearest-p == rn(nearest-p)
                and abs(best-Q(tol)) > error, "neighbour test")
    return dict(index=u["index"], initial=hex32(p), gradient=hex32(g), final=hex32(actual),
                ideal=float(ideal), actual=float(change), signed_error=float(change-ideal),
                threshold=tol, nearest=hex32(nearest), nearest_error=float(best),
                nearest_pass=best <= Q(tol), step_alone_pass=abs(rn(ideal)-ideal) <= Q(tol),
                decay_error=float(decayed-p*(1-rate*decay)), staged=hex32(stage),
                reproduced=stage == actual and rn(stage-p) == change,
                stage_gap_ulp=float(abs(stage-actual)/quantum(actual)),
                stage_gap=float(abs(rn(stage-p)-change)),
                distance_ulp=float(abs(actual-nearest)/quantum(nearest)),
                outside=u["outside"], size=u["size"])


def optimizer(record, learn, gates, devices):
    out, counts = {}, {}
    for device in devices:
        examples = {}
        for key, item in record["adam"].items():
            rows = item["common"]
            examples[key] = reconstruct(rows,device,learn,PARAM["optimizer"],gates)
        out[device] = examples
    for key in ("first","second","update","weight"):
        counts[key] = {}
        for device in (*devices, *(["pair"] if len(devices)>1 else [])):
            rows = [v["common"][key][device] for v in record["adam"].values()]
            counts[key][device] = {s:sum(x[s] for x in rows) for s in ("size","outside","different")}
    # Equal counts imply equal failure membership when the two arrays differ at
    # at most one index in each affected tensor. All other indices have the same reference.
    if len(devices)>1:
        for item in record["adam"].values():
            v = item["common"]["update"]
            require(v["cpu"]["outside"] == v["cuda"]["outside"] and
                    (not v["cpu"]["outside"] or v["pair"]["different"] <= 1),
                    "cannot infer common membership")
    return dict(counts=counts, extrema=out, affected_pair_differences={k:v["common"]["update"]["pair"]["different"]
                for k,v in record["adam"].items() if len(devices)>1 and v["common"]["update"]["cpu"]["outside"]})


def layers(spec, record, batch):
    """Counts use the full padded image footprint, even at borders."""
    ch = spec["learning"]["channels"]
    h = spec["physics"]["observation"]["crop"]
    dims = []
    for i, c in enumerate(ch):
        dims += [(f"encoder_{i}_0",h>>i,ch[i-1] if i else 1,c,3),
                 (f"encoder_{i}_2",h>>i,c,c,3)]
    for j,i in enumerate(reversed(range(len(ch)-1))):
        dims += [(f"decoder_{j}_0",h>>i,ch[i]+ch[i+1],ch[i],3),
                 (f"decoder_{j}_2",h>>i,ch[i],ch[i],3)]
    dims.append(("head",h,ch[0],1,1))
    require([a[0] for a in dims] == [k for k,op,_ in record["plan"] if op=="conv"], "graph")
    pad = lambda n: 1 << (n-1).bit_length()
    table = []
    for j,(name,side,i,o,k) in enumerate(dims):
        n = batch*side**2
        weights = i*o*k*k
        for suffix,size in ((".weight",weights),(".bias",o)):
            require(record["adam"][name+suffix]["common"]["update"]["cpu"]["size"] == size,
                    "parameter count")
        require(record["values"][name]["cpu"]["size"] == n*o, "activation shape")
        table.append(dict(name=name, side=side, inputs=i, outputs=o, weights=weights,
                          direct=n*weights, dx=n*weights if j else 0,
                          f=n*o*pad(i*k*k), x=n*i*pad(o*k*k) if j else 0,
                          w=weights*pad(n), b=o*pad(n)))
    return table


def cost(spec, plan, record, probe, limits, v):
    learn = spec["learning"]
    options = PARAM["planning"]
    batch = 2*learn["blocks_per_update"]*spec["sources"]["training_sources_per_block"]
    table = layers(spec,record,batch)
    total = lambda col: sum(row[col] for row in table)
    steps, images = v["learned_steps"], v["images"]
    passes = steps+v["steps"]*len(plan["auxiliary_trajectories"])*plan["extra_reverse_passes_each"]
    require((total("direct"),total("dx")+total("direct")) == archive.traffic(spec,batch)
            and passes == timing.CFG["reverse_passes"], "graph totals")
    direct = dict(forward=total("direct")*steps, dx=total("dx")*passes,
                  dw=total("direct")*passes, db=0)
    padded = dict(forward=total("f")*steps, dx=total("x")*passes,
                  dw=total("w")*passes, db=total("b")*passes)
    anchor = next(r for r in table if r["name"]=="decoder_2_0")
    block = probe["rows"]["dense"]
    require(timing.CFG["shape"] == [batch,anchor["inputs"],anchor["outputs"],anchor["side"],anchor["side"]]
            and block["destinations"] == anchor["weights"] and
            probe["decision"] == "BELOW_CEILING", "unpriced anchor")
    t = Q(block["wall_ns"],timing.CFG["calls"]*10**9)
    rate = anchor["direct"]/t
    leaf = anchor["w"]/t
    anchor_cost = t*passes
    remaining = (sum(direct.values())/rate)-anchor_cost
    isolated = Q(sum(block["warmup_ns"])*passes,len(block["warmup_ns"])*10**9)
    budget_gpu, budget_cpu = limits
    reserve_gpu = plan["resource_planning"]["non_training_t4_hours"]*3600
    reserve_cpu = plan["resource_planning"]["non_guarded_cpu_wall_hours"]*3600
    readiness = options["remaining_readiness_reservation"]*timing.CFG["timeout_seconds"]
    arms = len(learn["methods"])
    require(images%batch == 0, "partial evaluation batch")
    eval_images = arms*images
    eval_direct = total("direct")*eval_images//batch
    eval_padded = total("f")*eval_images//batch
    params = total("weights")+total("outputs")
    opt = Q(options["optimizer_ms_per_update"]*steps,1000)
    misc = Q(options["other_ms_per_update"]*steps,1000)
    fast = options["faster_unmeasured_factor"]
    cases, scenarios = [], []
    for cards in options["assumed_allocations"]:
        wall = Q(budget_gpu-reserve_gpu,cards)
        slack = wall-anchor_cost
        overhead = Q(reserve_gpu,cards)
        require(0 < cards <= timing.CFG["allocated_t4_max"] and slack > opt+misc and
                overhead > readiness and reserve_cpu < budget_cpu, "planning caps")
        guarded = Q(budget_cpu-reserve_cpu,images)-Q(budget_gpu,cards*images)
        cases.append(dict(cards=cards, wall_s=float(wall), slack_s=float(slack),
                          per_step_ms=float(wall*1000/steps),
                          bare_speedup=float(remaining/slack),
                          warm_anchor_speedup=float(remaining/(wall-isolated)) if wall > isolated else None,
                          other_dw_speedup=float((direct["dw"]/rate-anchor_cost)/slack),
                          all_speedup=float((sum(padded.values())/leaf-anchor_cost)/slack),
                          with_overhead_speedup=float(remaining/(slack-opt-misc)),
                          padded_overhead=float((sum(padded.values())/leaf-anchor_cost)/(slack-opt-misc)),
                          nontraining_after_check_s=float(overhead-readiness),
                          guarded_limit_s=float(guarded),
                          guarded_replay_limit_s=float(guarded/options["full_replay_factor"])))
        for mode, factor, copies in (("same leaf rate",1,1),("fast remainder",fast,1),
                                     ("fast with replay",fast,options["full_replay_factor"])):
            # Keep the observed operation fixed. Padded leaves price reduction work, including db.
            train = anchor_cost+(sum(padded.values())/leaf-anchor_cost)/factor+opt+misc
            inference = eval_padded/(factor*leaf)
            # Reserve the full overhead. Add any excess if verification and inference alone exceed it.
            other = max(overhead,readiness+inference*copies)
            gpu_seconds = cards*(other+copies*train)
            for sec in options["protected_wall_s_per_image"]:
                cpu_seconds = reserve_cpu+gpu_seconds/cards+images*sec*copies
                scenarios.append(dict(cards=cards, mode=mode, copies=copies, protected_s=sec,
                    train_s=float(train*copies), inference_s=float(inference*copies),
                    t4_h=float(gpu_seconds/3600), cpu_h=float(cpu_seconds/3600),
                    fits=gpu_seconds <= budget_gpu and cpu_seconds <= budget_cpu))
    return dict(table=table, direct=direct, padded=padded, params=params, batch=batch,
                passes=passes, steps=steps, calls=timing.CFG["calls"], wall_ns=block["wall_ns"],
                isolated_s=float(isolated), anchor_s=float(anchor_cost), rate=float(rate), leaf_rate=float(leaf),
                direct_s=float(sum(direct.values())/rate), leaf_s=float(sum(padded.values())/leaf),
                dw_s=float(direct["dw"]/rate), bare_fast_s=float(anchor_cost+remaining/fast),
                per_stage_s={k:float(n/leaf) for k,n in padded.items()},
                over_grid=[r["name"] for r in table if r["weights"]>65535],
                opt_s=float(opt),misc_s=float(misc),optimizer_cells=params*steps,
                opt_bytes=4*params*steps*sum(options["adamw_scalar_touches"]),
                evaluation_images=eval_images, eval_direct=eval_direct, eval_padded=eval_padded,
                cold_ns=block["warmup_ns"], event_ms=block["event_ms"],
                protected_images=images, trials=v["trials"], readiness_s=readiness,
                gpu_reserve=reserve_gpu, cpu_reserve=reserve_cpu, gpu_s=budget_gpu,cpu_s=budget_cpu,
                cases=cases, scenarios=scenarios)


def calculate():
    require(PARAM["parent"]==PIN and PARAM["holdout"]=="sealed" and
            not PARAM["authorized"] and not PARAM["alternative"]["new_science"], "scope")
    plan = yaml.safe_load(read("configs/p6_s3_d471_transparent_plan_v1.yaml"))
    raw = read(plan["inherit"])
    spec = yaml.safe_load(raw)
    require(not plan["authorized"] and not plan["science"] and plan["holdout"]=="sealed",
            "transparent scope")
    v = design(spec)
    ready, _ = archive.read_job("readiness")
    record,policy = archive.read_job("backward")
    require(not ready["passed"] and record["measured"] and
            sha256(raw).hexdigest()==policy["proposal_sha256"], "closed archive")
    mac = read("results/p6/s3_d471_backward_mac_v1.json")
    require(sha256(mac).hexdigest()==json.loads(read("results/p6/s3_d471_backward_v1.json"))
            ["results"]["mac_sha256"],"Mac receipt")
    receipt = json.loads(read(timing.OUT))["results"]
    dev = read(timing.DEVICE)
    _,_,_,probe = timing.check(receipt, json.loads(dev), dev)
    prior = json.loads(read(timing.pack.closed.OUT))["results"]
    timing.pack.closed.check(prior)
    limits = timing.pack.budget(timing.CFG)
    comp = cost(spec,plan,record,probe,limits,v)
    alt = PARAM["alternative"]
    features = len(alt["scales_psf_sigma"])*alt["channels_per_scale"]
    n = 2*v["train"]*spec["physics"]["observation"]["crop"]**2
    spare = comp["cpu_s"]-comp["cpu_reserve"]-alt["cpu_learning_envelope_s"]
    return dict(kaggle=optimizer(record,spec["learning"],policy,["cpu","cuda"]),
                rate=spec["learning"]["lr"], decay=spec["learning"]["weight_decay"],
                tolerances={k:policy[k] for k in ("atol","rtol")},
                readiness_errors={k:z["mismatches"] for k,z in ready["trials"]["paired"]["parity"].items() if z["mismatches"]},
                mac=optimizer(json.loads(mac)["results"],spec["learning"],policy,["cpu"]),
                cost=comp, target=spec["decision"], design=v, features=features,
                pixels=n, feature_bytes=8*n*features, max_contrasts=v["train"]*v["nodes"],
                guarded_s=spare/v["images"], ledger_inputs=dict(registration=timing.PIN,
                    measured=sha256(dev).hexdigest(), backward=archive.BASE,checkpoint=PIN))


def save():
    require(not OUT.exists(), "already archived")
    results = calculate()
    stamp = provenance.collect(seed=0, config=PARAM, entry_point=__file__, repo_root=ROOT,
                               dataset_version=LABEL)
    require(not stamp["git_dirty"], "commit the reader before archiving")
    results_io.write_results(OUT, results=results, provenance=stamp)


def report():
    doc = results_io.read_results(OUT)
    p, r = doc["provenance"], doc["results"]
    # Bind the original producer and every byte before the presentation function.
    producer = "8f8c6c9b187ae52f668aea8616a72614e7dca184"
    source = subprocess.check_output(["git", "show", producer+":scripts/s3_d471_close.py"], cwd=ROOT)
    marker = b"\ndef report():"
    require(p["git_commit"] == producer and marker in source and
            source.partition(marker)[0] == Path(__file__).read_bytes().partition(marker)[0],
            "producer drift")
    require(p["config"] == PARAM and p["config_sha256"] == provenance.config_sha256(PARAM)
            and p["dataset_version"] == LABEL and not p["git_dirty"]
            and p["entry_point"]["sha256"] == sha256(source).hexdigest()
            and r == calculate(), "receipt mismatch")
    c, options, alt = r["cost"], PARAM["planning"], PARAM["alternative"]
    print("# D-471 · Offline closure\n")
    print(f"Evidence at `{PIN}`. [Inputs](../../configs/p6_s3_d471_close_v1.yaml) · "
          "[Record](../../results/p6/s3_d471_close_v1.json) · [Reader](../../scripts/s3_d471_close.py) · "
          "[Interpretation](../research/P6_D471_close.md) · [Review](../audits/P6_D471_close_review.md)\n")
    print("## Identical supplied gradients\n")
    print("|Kaggle comparison|Elements|CPU outside|GPU outside|Device pair outside|Unequal between devices|")
    print("|---|---:|---:|---:|---:|---:|")
    for name, v in r["kaggle"]["counts"].items():
        print(f"|{name}|{v['cpu']['size']:,}|{v['cpu']['outside']}|{v['cuda']['outside']}|"
              f"{v['pair']['outside']}|{v['pair']['different']:,}|")
    print("\nThe older readiness batch stays closed. Its separate parity misses were "
          +", ".join(f"{n} {k}" for k,n in r["readiness_errors"].items())+".\n")
    print("The following are the saved worst coordinates of affected tensors. "
          "The count is for the entire tensor. Errors are in units of 10⁻⁹. "
          "Nearest means round the ideal updated weight once and difference it against the old weight. "
          "Hex strings are inferred FP32 bit patterns.\n")
    print("|Control|Tensor and index|Count|Initial|Gradient|Signed error|Decay contribution|"
          "Best absolute error|Allowed|Nearest passes|Staged reproduces|")
    print("|---|---|---:|---|---|---:|---:|---:|---:|---|---|")
    for label in ("kaggle","mac"):
        for key,x in r[label]["extrema"]["cpu"].items():
            if x["outside"]:
                if label == "kaggle":
                    require(x == r[label]["extrema"]["cuda"][key], "distinct failure maxima")
                print(f"|{label}|`{key}[{x['index']}]`|{x['outside']}|`{x['initial']}`|`{x['gradient']}`|"
                      f"{x['signed_error']*1e9:+.4f}|{x['decay_error']*1e9:+.4f}|"
                      f"{x['nearest_error']*1e9:.4f}|{x['threshold']*1e9:.4f}|"
                      f"{x['nearest_pass']}|{x['reproduced']}|")
    print()
    for label in ("kaggle","mac"):
        for device, extrema in r[label]["extrema"].items():
            unmatched = [f"`{k}[{x['index']}]`" for k,x in extrema.items() if not x["reproduced"]]
            n = sum(x["outside"] > 0 for x in extrema.values())
            failures = sum(x["outside"] for x in extrema.values())
            print(f"- {label} {device} · {failures} violations, {n} retained failing extrema, "
                  f"{failures-n} without individual records. Staged arithmetic reproduced "
                  f"{len(extrema)-len(unmatched)}/{len(extrema)} extrema. "
                  f"Maximum staged gap {max(x['stage_gap_ulp'] for x in extrema.values()):g} FP32 weight spacings."
                  + (" Unmatched " + ", ".join(unmatched)+"." if unmatched else ""))
    print(f"\nMaximum number of CPU/GPU update differences in any affected Kaggle array "
          f"{max(r['kaggle']['affected_pair_differences'].values())}. With equal failure counts per "
          "array and the same reference, the failing sets coincide. The Mac control is separate.\n")
    cfg = PARAM["optimizer"]
    factor = rn(1-Q(str(r["rate"]))*Q(str(r["decay"])))
    print(f"Learning rate {r['rate']}, decay {r['decay']}, rounded decay multiplier "
          f"{float(factor):.17g}. Initial lattice spacing 2⁻{cfg['initial_fraction_bits']}. "
          f"Inverse enclosure uses {cfg['fp64_error_units']} binary64 unit roundoffs times "
          "rate × (1 + |weight × decay|). "
          f"Unchanged tolerance {r['tolerances']['atol']:g} + {r['tolerances']['rtol']:g} × |reference|.\n")
    print("## Workload and timing\n")
    print(f"Batch {c['batch']}, {c['steps']:,} updates and {c['passes']:,} reverse passes. "
          f"{c['params']:,} parameters, {c['optimizer_cells']:,} scalar updates. "
          f"Logical staged optimizer traffic {c['opt_bytes']/1e12:.3f} TB before verification.\n")
    print("|Layer|Side|In → out|Forward or filter products|Input-gradient products|Padded filter leaves|")
    print("|---|---:|---:|---:|---:|---:|")
    for l in c["table"]:
        print(f"|`{l['name']}`|{l['side']}|{l['inputs']} → {l['outputs']}|{l['direct']:,}|"
              f"{l['dx']:,}|{l['w']:,}|")
    print("\nFilter counts above the registered launcher's destination limit occur in "
          +", ".join("`"+k+"`" for k in c["over_grid"])+".\n")
    print("|All fits|Direct products|Padded leaves|Seconds if leaf throughput transfers|")
    print("|---|---:|---:|---:|")
    for k,n in c["direct"].items():
        print(f"|{k}|{n:,}|{c['padded'][k]:,}|{c['per_stage_s'][k]:,.2f}|")
    print(f"|Total|{sum(c['direct'].values()):,}|{sum(c['padded'].values()):,}|{c['leaf_s']:,.2f}|\n")
    print(f"[Measured](P6_D471_dw2.md) block {c['wall_ns']:,} ns / {c['calls']} = "
          f"{c['wall_ns']/c['calls']/1e6:.9f} ms/call. "
          f"Conditional anchor cost {c['anchor_s']:,.3f} s. The separately synchronized correctness "
          f"calls averaged {sum(c['cold_ns'])/len(c['cold_ns'])/1e6:.3f} ms, equivalent to "
          f"{c['isolated_s']:,.3f} s at that pace. The registered timing is unchanged.\n")
    print(f"Uniform direct rate {c['rate']/1e9:.4f} Gproducts/s gives {c['dw_s']:,.2f} s for all "
          f"filter gradients alone and {c['direct_s']:,.2f} s for all convolutions. "
          f"At {options['faster_unmeasured_factor']}× that rate for only the remaining direct "
          f"products, total {c['bare_fast_s']:,.2f} s before biases, checks and optimizer. "
          "These are scaling scenarios. Only the anchor has been measured.\n")
    print("## Joint scheduling\n")
    print(f"After all prior debits {c['gpu_s']/3600:.2f} T4-hours and {c['cpu_s']/3600:.2f} CPU "
          f"wall hours remain. Reserve {c['gpu_reserve']/3600:g} T4-hour outside learning including "
          f"a possible {c['readiness_s']} s verification session, and {c['cpu_reserve']/3600:g} CPU "
          f"hours for creation and checks. Learned evaluation {c['evaluation_images']:,} image-model "
          f"calls ({c['eval_direct']:,} direct products). Protected {c['protected_images']:,} images "
          f"and {c['trials']:,} template scores per pass. No overlap credit.\n")
    print("|Cards|Training s|Remaining s after anchor|Other direct rate needed ×|Other leaf rate needed ×|"
          "Other direct × with overhead|Other leaf × with overhead|Direct × at slower anchor only|"
          "Reserve wall s after verification|Protected s/image at full spend|With replay|")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for a in c["cases"]:
        print(f"|{a['cards']}|{a['wall_s']:.0f}|{a['slack_s']:.3f}|{a['bare_speedup']:.3f}|"
              f"{a['all_speedup']:.3f}|{a['with_overhead_speedup']:.3f}|{a['padded_overhead']:.3f}|"
              f"{a['warm_anchor_speedup']:.3f}|{a['nontraining_after_check_s']:.0f}|"
              f"{a['guarded_limit_s']:.5f}|{a['guarded_replay_limit_s']:.5f}|")
    print(f"\nAssumptions per update for sensitivity only · {options['optimizer_ms_per_update']} ms "
          f"optimizer ({c['opt_s']:.2f} s per pass), {options['other_ms_per_update']} ms other "
          f"work ({c['misc_s']:.2f} s). Fast remainder assumes {options['faster_unmeasured_factor']}× "
          "the anchor leaf rate for all unmeasured training trees and learned inference. "
          "The slow-anchor column changes only the measured operation's time and allows zero overhead. "
          "Inference is included in the reserve and charged again only for excess.\n")
    print("|Cards|Scaling|Passes|Protected s/image|Train s|Learned inference s|T4 h|CPU wall h|Fits on assumptions|")
    print("|---:|---|---:|---:|---:|---:|---:|---:|---|")
    for a in c["scenarios"]:
        print(f"|{a['cards']}|{a['mode']}|{a['copies']}|{a['protected_s']}|{a['train_s']:,.2f}|"
              f"{a['inference_s']:.2f}|{a['t4_h']:.3f}|{a['cpu_h']:.3f}|{a['fits']}|")
    print("\nNo scenario certifies throughput. Neither protected fits nor the full graph have a "
          "validated upper cost. No readiness or training release.\n")
    print("## Proposed D-472\n")
    v,t = r["design"],r["target"]
    print(f"Unpriced design · {r['features']} channels, {r['features']+1} coefficients per "
          f"learner, {v['train']:,} pairs, {r['pixels']:,} pixel rows, "
          f"up to {r['max_contrasts']:,} contrast rows per penalty term before masking. "
          f"Explicit QR contrast rows per learner · Disk 0, Rival {r['max_contrasts']:,}, "
          f"Paired and Swapped each {2*r['max_contrasts']:,} before masking. "
          f"Each fit also needs the pixel rows and {r['features']} ridge rows. "
          f"Materialized FP64 features {r['feature_bytes']/1e9:.3f} GB. Stream them. "
          f"With {alt['cpu_learning_envelope_s']} CPU seconds provisionally set aside for fitting "
          f"and inference plus the existing CPU reserve and no GPU session, at most "
          f"{r['guarded_s']:.3f} effective wall s per protected image before any replay.\n")
    print(f"Preserve {v['arms']} arms, {v['c']} smooth calibration groups, ranks {v['strict']}/{v['loose']}, "
          f"{v['n']} screen groups, {t['armwise_false_alarm_cap']} alarm cap and "
          f"{t['tolerance_arcsec']} arcsec tolerance. At most {v['alarm']} smooth alarms per arm. "
          f"At least {v['floor']} located and {v['lift']} positive lifts for the candidate, "
          f"and {v['gain']} net wins per rival on each gain. "
          f"{v['tails']} tails × {t['tail']} = {v['spend']:.3f}. "
          "All original confidence bounds, adverse comparisons, failure and transfer rules still apply.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        save()
    elif len(sys.argv)==1:
        report()
    else:
        raise SystemExit("offline report or --archive only")
