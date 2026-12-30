"""One fixed algebra pass. No generating galaxies, training loop or reusable state."""
from __future__ import annotations

import base64
from copy import deepcopy
from hashlib import sha256
import math
import zlib

import numpy as np
import torch
from torch import fx, nn
from torch.nn import functional as F

from lenser import d471_adjoint as adj
from lenser import d471_readiness as old
from lenser import d471_spatial as spatial


def require(ok, why):
    if not ok:
        raise ValueError(why)


def algebra(spec, sites, seed, pairs):
    """Portable dyadic inputs and fan-in-scaled coefficients from an engineering stream."""
    require(pairs > 0 and pairs % 2 == 0, "blocks")
    rng = np.random.Generator(np.random.PCG64(seed))
    n = spec["physics"]["observation"]["crop"]
    counts = rng.integers(-1536, 3073, (pairs*2, 1, n, n), dtype="<i4").astype("<f4")/32
    targets = np.rint(sites[np.arange(pairs)*7 % len(sites)]*512.).astype("<f8")/512.
    base = old.model(spec, seed)
    with torch.no_grad():
        for layer in base.modules():
            if isinstance(layer, nn.Conv2d):
                limit = math.isqrt(2**48 // layer.weight[0].numel())
                for p in layer.parameters():
                    values = rng.integers(-limit, limit+1, tuple(p.shape), dtype="<i4")
                    p.copy_(torch.from_numpy(values).float() / (2.**24))
    hashes = {key: sha256(a.tobytes()).hexdigest() for key, a in
              (("counts", counts), ("targets", targets), ("sites", sites))}
    hashes["initial"] = old.digest(torch.cat([p.detach().flatten() for p in base.parameters()]))
    return base, torch.from_numpy(counts), torch.from_numpy(targets), hashes


def diff(ref, other):
    """A signed worst coordinate plus every breach of the immutable element rule."""
    require(ref.shape == other.shape and ref.numel(), "comparison shape")
    a, b = ref.double().flatten(), other.double().flatten()
    d = b-a
    require(torch.isfinite(d).all(), "nonfinite comparison")
    limit = 1.e-8 + 1.e-6*a.abs()
    excess = d.abs() > limit
    i = int((d.abs()*excess).argmax() if excess.any() else d.abs().argmax())
    return dict(size=a.numel(), outside=int((d.abs() > limit).sum()),
                different=int((d != 0).sum()), sign=int((a.sign() != b.sign()).sum()),
                index=i, ref=float(a[i]), value=float(b[i]), signed=float(d[i]),
                max_abs=float(d.abs().max()), tolerance=float(limit[i]))


def compare(reference, values):
    rows = {k: diff(reference, x) for k, x in values.items()}
    if "cuda" in values:
        rows["pair"] = diff(values["cpu"], values["cuda"])
    return rows


def checked_cpu(t):
    x = t.detach().cpu()
    require(torch.isfinite(x).all(), "nonfinite trace")
    return x


class Recorder(fx.Interpreter):
    """Execute the frozen U-Net graph and retain the original autograd intermediates."""

    def __init__(self, net):
        super().__init__(fx.symbolic_trace(net))
        self.plan, self.values, self.route, self.backends = [], {}, {}, {}

    def run_node(self, node):
        y = super().run_node(node)
        if node.op == "output" or node.name == "getitem":
            return y
        self.values[node.name] = y
        if node.name in ("counts", "truediv", "asinh"):
            return y
        if node.op == "call_module":
            submodule = self.module.get_submodule(node.target)
            kind = {nn.Conv2d: "conv", nn.ReLU: "relu"}[type(submodule)]
        else:
            kind = {F.interpolate: "up", F.max_pool2d: "pool", torch.cat: "cat"}[node.target]
        parents = tuple(p.name for p in node.all_input_nodes)
        self.plan.append((node.name, kind, parents))
        if kind == "pool":
            self.route[node.name] = checked_cpu(y.grad_fn._saved_result1)
        if kind == "relu":
            self.route[node.name] = checked_cpu(y > 0)
        if kind == "conv":
            x = self.values[parents[0]]
            self.backends[node.name] = str(torch._C._select_conv_backend(
                x, submodule.weight, submodule.bias, list(submodule.stride),
                list(submodule.padding), list(submodule.dilation), False, [0, 0], submodule.groups))
        return y


def optimizer(params, learn):
    return torch.optim.AdamW(params, lr=learn["lr"], weight_decay=learn["weight_decay"],
                             foreach=False, fused=False)


def moments(opt, p, initial):
    s = opt.state[p]
    require(s["step"].item() == 1, "unexpected step")
    after = checked_cpu(p).clone()
    return dict(update=after-initial, weight=after, first=checked_cpu(s["exp_avg"]),
                second=checked_cpu(s["exp_avg_sq"]))


def trace(base, counts, sites, truth, spec, device, common=None):
    net = deepcopy(base).to(device)
    opt = optimizer(net.parameters(), spec["learning"])
    visitor = Recorder(net)
    x = counts.to(device)
    logits = visitor.run(x)
    # Preserve grad mode because inference kernels can pick a different layout.
    require(torch.equal(net(x), logits), "traced forward changed output")
    losses = spatial.spatial_losses(*logits.chunk(2), sites.to(device), truth.to(device), spec)
    params = tuple(net.parameters())
    aux = [torch.autograd.grad(losses.auxiliary[k], params, retain_graph=True)
           for k in ("paired", "swapped")]
    delta = torch.cat([(a-b).ravel() for a, b in zip(*aux, strict=True)])
    require(torch.isfinite(delta).all() and delta.norm() > 0 and
            all(p.grad is None for p in params), "alternate derivatives")
    total = losses.total("paired")
    if common is None:
        common = torch.autograd.grad(total, logits, retain_graph=True)[0].detach()
    fixed = torch.autograd.grad(logits, params, common.to(device), retain_graph=True)
    require(all(p.grad is None for p in params), "diagnostic contamination")
    for v in visitor.values.values():
        if v.requires_grad:
            v.retain_grad()
    total.backward()
    values = {k: checked_cpu(v) for k, v in visitor.values.items()}
    grad = {k: checked_cpu(v.grad) for k, v in visitor.values.items() if v.requires_grad}
    weights, parameters = {}, {}
    for name, sub in visitor.module.named_modules():
        if isinstance(sub, nn.Conv2d):
            node = name.replace(".", "_")
            weights[node] = tuple(checked_cpu(p).clone() for p in sub.parameters())
            for key, p in sub.named_parameters():
                parameters[node+"."+key] = p
    require(len(parameters) == len(params), "parameter coverage")
    gradients = {k: checked_cpu(p.grad) for k, p in parameters.items()}
    by_id = {id(p):checked_cpu(v) for p, v in zip(params, fixed, strict=True)}
    seeded = {k: by_id[id(p)] for k, p in parameters.items()}
    opt.step()
    changes = {k: moments(opt, p, weights[k.split(".")[0]][int(k.endswith(".bias"))])
               for k, p in parameters.items()}
    labels = {"choice_"+k: checked_cpu(v) for k, v in losses.indices.items()}
    return dict(values=values, grad=grad, params=gradients, seeded=seeded, changes=changes, weights=weights,
                route=visitor.route, plan=visitor.plan, backends=visitor.backends,
                objective=dict(total=checked_cpu(total), disk=checked_cpu(losses.disk), **labels,
                               logit_gradient=grad["head"][:, 0]))


def independent(cpu, sites, truth, spec, sigma):
    """Independent full FP64 chain, including addition of all skip-path derivatives."""
    vals = {"counts": cpu["values"]["counts"].double()}
    vals["truediv"] = vals["counts"]/sigma
    vals["asinh"] = vals["truediv"].asinh()
    routes, params = {}, {}
    for name, kind, parents in cpu["plan"]:
        xs = tuple(vals[k] for k in parents)
        wb = tuple(x.double() for x in cpu["weights"].get(name, ()))
        vals[name] = adj.forward(kind, xs, *wb)
        if kind in ("pool", "relu"):
            routes[name] = adj.switches(kind, xs[0])
    obj = old.reference(vals["head"][:, 0], sites.numpy(), truth.numpy(), spec, "paired")
    grad, params = reverse(cpu, vals, obj["logit_gradient"][:, None])
    _, fixed = reverse(cpu, vals, cpu["grad"]["head"].double())
    return dict(values=vals, grad=grad, params=params, objective=obj, route=routes, seeded=fixed)


def reverse(cpu, vals, seed):
    grad, params = {"head": seed}, {}
    for name, kind, parents in reversed(cpu["plan"]):
        xs = tuple(vals[k] for k in parents)
        w = cpu["weights"][name][0].double() if kind == "conv" else None
        dx, dw, db = adj.backward(kind, xs, grad[name], w)
        if w is not None:
            params[name+".weight"], params[name+".bias"] = dw, db
        for key, v in zip(parents, dx, strict=True):
            grad[key] = grad[key] + v if key in grad else v
    return grad, params

def local(kind, xs, cotangent, wb, device, *, frozen_input=False):
    """Cut every incoming edge. Both devices receive the exact same CPU operands."""
    args = tuple(t.detach().to(device).requires_grad_() for t in (*xs, *wb))
    x = args[0]
    if frozen_input:
        x.requires_grad_(False)
    with spatial._deterministic(device):
        if kind == "conv":
            y = F.conv2d(*args, padding=wb[0].size(-1)//2)
        elif kind == "pool":
            y = F.max_pool2d(x, 2)
        elif kind == "relu":
            y = F.relu(x)
        elif kind == "up":
            y = F.interpolate(x, scale_factor=2, mode="bilinear", align_corners=False)
        else:
            require(kind == "cat", "unregistered operator")
            y = torch.cat(args, dim=1)
        grad = torch.autograd.grad(y, args[1:] if frozen_input else args, cotangent.to(device))
    names = ["input"+str(i) for i in range(len(xs))] + (["weight", "bias"] if wb else [])
    return dict(forward=checked_cpu(y), **dict(zip(names[1:] if frozen_input else names, map(checked_cpu, grad), strict=True)))


def analytical(kind, xs, dy, wb):
    w = wb[0] if wb else None
    dx, dw, db = adj.backward(kind, xs, dy, w)
    result = {"input"+str(i): t for i, t in enumerate(dx)}
    if wb:
        result.update(weight=dw, bias=db)
    result["forward"] = adj.forward(kind, xs, *wb)
    return result


def envelope(ref, value, absolute, length):
    """Conditional direct-reduction roundoff model. Never replaces elementwise limits."""
    steps = 2*length+2
    u, v = steps*2.**-24, steps*2.**-53
    require(u < 1 and torch.isfinite(absolute).all(), "roundoff scale")
    bound = (u/(1-u)+v/(1-v))*absolute/(1-v) + steps*2.**-126
    ratio = (value.double()-ref).abs()/bound
    return dict(excess=int((ratio > 1).sum()), max_fraction=float(ratio.max()), terms=length)


def limits(kind, xs, dy, wb):
    if kind == "conv":
        w, _ = wb
        absolute = analytical(kind, tuple(x.abs() for x in xs), dy.abs(), tuple(p.abs() for p in wb))
        n = dy.numel() // dy.shape[1]
        return absolute, dict(forward=w[0].numel()+1, weight=n, bias=n,
                              input0=w.numel()//w.shape[1])
    if kind == "up":
        # On a doubled grid the backward stencil has at most sixteen contributions.
        # The forward difference form can cancel. Bound using the largest neighbour.
        absolute = analytical(kind, (xs[0].abs(),), dy.abs(), ())
        gu = xs[0].abs().amax((2, 3), keepdim=True)
        absolute["forward"] = gu.expand_as(dy)
        return absolute, dict(forward=8, input0=32)
    return {}, {}


def route_check(name, kind, parents, views, ideal):
    report = {}
    for d, run in views.items():
        x = run["values"][parents[0]]
        route = run["route"][name]
        require(torch.equal(route, adj.switches(kind, x.double())), "invalid "+kind+" choice")
        report[d] = old.digest(route)
    if "cuda" in views:
        c, g = (views[d] for d in ("cpu", "cuda"))
        x = ideal["values"][parents[0]]
        i, j = (r["route"][name] for r in (c,g))
        mask = (i != j)
        if kind == "relu":
            margin = x.abs()
        else:
            def at(z, idx):
                return z.flatten(2).gather(2, idx.flatten(2)).reshape_as(idx)
            margin = (at(x, i)-at(x, j)).abs()
        report.update(changed=int(mask.sum()), max_fp64_gap=float(margin[mask].max()) if mask.any() else 0.,
                      min_fp64_gap=float(margin[mask].min()) if mask.any() else None)
    return report


def tensor_blob(x):
    a = x.contiguous().numpy().astype("<f4", copy=False)
    return dict(shape=list(a.shape), sha256=sha256(a.tobytes()).hexdigest(),
                data=base64.b64encode(zlib.compress(a.tobytes())).decode())


def witness(xs, dy, w, key, flat_index):
    """Store exact binary32 operands of the selected reduced coefficient for audit."""
    if key == "bias":
        return [tensor_blob(dy[:, flat_index])]
    out, channel, row, col = np.unravel_index(flat_index, tuple(w.shape))
    pad = w.size(2)//2
    x = F.pad(xs[0][:, channel], (pad,)*4)
    return [tensor_blob(dy[:, out]), tensor_blob(x[:, row:row+dy.size(2), col:col+dy.size(3)])]


def adam64(initial, grad, learn):
    p, g = initial.double(), grad.double()
    step = -learn["lr"]*(learn["weight_decay"]*p + g/(g.abs()+1.e-8))
    return dict(weight=p+step, update=step, first=g*.1, second=g.square()*.001)


def adam_check(key, initial, views, ideal, learn):
    reference = adam64(initial, ideal, learn)
    actual = {d: t["changes"][key] for d, t in views.items()}
    result = {"chain": {}, "own": {}, "common": {}}
    for name, target in reference.items():
        result["chain"][name] = compare(target, {d: r[name] for d, r in actual.items()})
    same = {}
    common_grad = views["cpu"]["params"][key]
    for d, t in views.items():
        native = adam64(initial, t["params"][key], learn)
        result["own"][d] = {k: diff(v, actual[d][k]) for k, v in native.items()}
        # Include subtracting the old FP32 parameter after the decoupled decay.
        scale = initial.double().abs() + learn["lr"]*(1.+learn["weight_decay"]*initial.double().abs())
        result["own"][d]["update_bound"] = envelope(native["update"], actual[d]["update"], scale, 16)
        with spatial._deterministic(d):
            p = nn.Parameter(initial.to(d).clone())
            opt = optimizer([p], learn)
            p.grad = common_grad.to(d)
            opt.step()
            same[d] = moments(opt, p, initial)
        require(all(torch.equal(same["cpu"][k], actual["cpu"][k]) for k in native),
                "standalone optimizer drift")
    for name, target in adam64(initial, common_grad, learn).items():
        result["common"][name] = compare(target, {d: v[name] for d, v in same.items()})
    if "cuda" in views:
        j = result["chain"]["update"]["pair"]["index"]
        result["peak_update"] = dict(index=j, initial=float(initial.flatten()[j]),
                                    ideal_gradient=float(ideal.flatten()[j]))
        for d, run in views.items():
            g = run["params"][key]
            result["peak_update"][d] = dict(gradient=float(g.flatten()[j]),
                observed=float(actual[d]["update"].flatten()[j]),
                predicted=float(adam64(initial,g,learn)["update"].flatten()[j]))
    return result


def parameter_check(name, ref, views, learn, report):
    """Decompose native gradient differences using device-specific captured operands."""
    cpu = views["cpu"]
    wb = cpu["weights"][name]
    names = (name+".weight", name+".bias")
    grads = {k: compare(ref["params"][k], {d: run["params"][k] for d, run in views.items()})
             for k in names}
    for key, p in zip(names, wb, strict=True):
        report["adam"][key] = adam_check(key, p, views, ref["params"][key], learn)
        pair = grads[key].get("pair")
        if pair and pair["outside"] and "native_witness" not in report:
            i, suffix = pair["index"], key.split(".")[1]
            parents = next(ps for n, _, ps in cpu["plan"] if n == name)
            item = report["native_witness"] = dict(layer=name, key=suffix, index=i,
                initial=float(p.flatten()[i]), ideal=float(ref["params"][key].flatten()[i]))
            for d, run in views.items():
                xs = tuple(run["values"][a] for a in parents)
                item[d] = dict(terms=witness(xs, run["grad"][name], wb[0], suffix, i),
                               step=float(run["changes"][key]["update"].flatten()[i]))
    return grads


def isolate(cpu, views, row, name, kind, parents, output):
    """Local forward, VJP and FP64 sums on shared and device-specific operands."""
    wb = cpu["weights"].get(name, ())
    weights = tuple(p.double() for p in wb)
    xs = tuple(cpu["values"][p] for p in parents)
    dy = cpu["grad"][name]
    frozen = parents == ("asinh",)
    native = {d: local(kind, xs, dy, wb, d, frozen_input=frozen) for d in views}
    require(torch.equal(native["cpu"]["forward"], cpu["values"][name]), "CPU local forward")
    local_grads = {}
    for device, t in views.items():
        actual_x = tuple(t["values"][p].double() for p in parents)
        actual_dy = t["grad"][name].double()
        ref = analytical(kind, actual_x, actual_dy, weights)
        absolute, counts = limits(kind, actual_x, actual_dy, weights)
        local_grads[device] = {}
        for i, parent in enumerate(parents):
            key = "input"+str(i)
            local_grads[device][parent] = (ref[key], absolute.get(key), counts.get(key))
        actual = t["values"][name]
        path = row.setdefault("forward_local", {})
        path[device] = {"error":diff(ref["forward"], actual)}
        if "forward" in counts:
            path[device]["roundoff"] = envelope(ref["forward"], actual, absolute["forward"], counts["forward"])
        if device == "cpu":
            row["common"] = {}
            for key, exact in ref.items():
                if key == "input0" and frozen:
                    continue
                by_device = {d: values[key] for d, values in native.items()}
                audit = row["common"][key] = compare(exact, by_device)
                if key in counts:
                    audit["roundoff"] = {d: envelope(exact, v, absolute[key], counts[key])
                                         for d, v in by_device.items()}
                else:
                    require(all(v["different"] == 0 for v in audit.values()), "switch or copy")
                if key in ("weight","bias") and "pair" in audit:
                    pair = audit["pair"]
                    if pair["outside"] and "witness" not in output:
                        i = pair["index"]
                        output["witness"] = dict(layer=name, key=key, index=i,
                            value=float(exact.flatten()[i]), absolute=float(absolute[key].flatten()[i]),
                            terms=witness(xs, dy, wb[0], key, i))
        if kind == "conv":
            row.setdefault("own", {})[device] = own = {}
            for key in ("weight", "bias"):
                g = t["params"][name+"."+key]
                own[key] = dict(error=diff(ref[key], g),
                                roundoff=envelope(ref[key], g, absolute[key], counts[key]))
                if device == "cpu":
                    require(torch.equal(g, native["cpu"][key]), "reduction replay")
                if "pair" in row["params"][name+"."+key]:
                    i = row["params"][name+"."+key]["pair"]["index"]
                    own[key]["at_peak"] = float(ref[key].flatten()[i])
                    own[key]["peak_abs_sum"] = float(absolute[key].flatten()[i])
    return local_grads


def analyze(views, spec, sites, truth, sigma, output):
    cpu = views["cpu"]
    require(all(t["plan"] == cpu["plan"] for t in views.values()), "graph order")
    ref = independent(cpu, sites, truth, spec, sigma)
    output["plan"] = cpu["plan"]
    output["backends"] = {k:v["backends"] for k,v in views.items()}
    for group in ("values", "grad", "route", "objective", "seeded"):
        output[group] = {k:compare(ref[group][k],
                                   {d:t[group][k] for d,t in views.items()})
                         for k in cpu[group]}
    output["input_reference"] = {}
    require(all(torch.equal(a,b) for d,run in views.items() for name,wb in run["weights"].items()
                for a,b in zip(wb,cpu["weights"][name],strict=True)), "weight initialization")
    for d, t in views.items():
        own = old.reference(t["values"]["head"][:, 0], sites.numpy(), truth.numpy(), spec, "paired")
        output["input_reference"][d] = {k:diff(own[k], val) for k,val in t["objective"].items()}
    output.update(layers={}, adam={}, accumulation={})
    pending = {d:{} for d in views}
    for name, kind, parents in reversed(cpu["plan"]):
        output["stage"] = name
        row = output["layers"][name] = {}
        if kind == "conv":
            row["params"] = parameter_check(name, ref, views, spec["learning"], output)
        if kind in ("pool","relu"):
            row["routes"] = route_check(name, kind, parents, views, ref)
        partial = isolate(cpu, views, row, name, kind, parents, output)
        for d, upstream in pending.items():
            incoming = upstream.pop(name, [])
            if len(incoming) == 1:
                exact, scale, length = incoming[0]
                dl = views[d]["grad"][name]
                item = row.setdefault("incoming", {})[d] = {"error":diff(exact, dl)}
                if length is not None:
                    item["roundoff"] = envelope(exact, dl, scale, length)
            if len(incoming) > 1:
                require(len(incoming) == 2, "unexpected branch")
                require(all(n is None for _, _, n in incoming), "unexpected skip primitive")
                a, b = (r[0] for r in incoming)
                combined = a+b
                output["accumulation"].setdefault(name, {})[d] = dict(
                    error=diff(combined, views[d]["grad"][name]),
                    roundoff=envelope(combined, views[d]["grad"][name],
                                      a.abs()+b.abs(), 2))
            for p, value in partial[d].items():
                upstream.setdefault(p, []).append(value)
    require(all(list(p) == ["asinh"] for p in pending.values()), "missing adjoint")
    output["checks"] = checks(output)
    output["stage"] = "complete"


def probe(spec, cfg, sites, role, output):
    opts = cfg["controls"][role]
    require(not cfg["science"] and not spec["limits"]["authorized"] and
            cfg["atol"] == 1.e-8 and cfg["rtol"] == 1.e-6, "scope")
    base, counts, truth, hashes = algebra(spec, sites, opts["seed"], opts["pairs"])
    require(hashes == opts["sha256"], "input drift")
    output.update(inputs=hashes, role=role)
    sites = torch.from_numpy(sites)
    views, common = {}, None
    for d in (("cpu","cuda") if role == "kaggle" else ("cpu",)):
        output["stage"] = d
        with spatial._deterministic(d):
            views[d] = trace(base, counts, sites, truth, spec, d, common)
        common = views["cpu"]["objective"]["logit_gradient"]
    output["stage"] = "reference"
    analyze(views, spec, sites, truth, base.sigma, output)


def checks(out):
    """Integrity and roundoff diagnostics. None of these decisions promotes readiness."""
    excess = 0
    wrong_copy = 0
    for layer in out["layers"].values():
        for values in layer["common"].values():
            excess += sum(r["excess"] for r in values.get("roundoff", {}).values())
        for group in ("forward_local", "incoming"):
            for item in layer.get(group, {}).values():
                if "roundoff" in item:
                    excess += item["roundoff"]["excess"]
                else:
                    wrong_copy += item["error"]["different"]
        for rec in layer.get("own", {}).values():
            excess += sum(item["roundoff"]["excess"] for item in rec.values())
    excess += sum(item["roundoff"]["excess"] for v in out["accumulation"].values()
                  for item in v.values())
    excess += sum(v["update_bound"]["excess"] for item in out["adam"].values()
                  for v in item["own"].values())
    return dict(objective_pair=sum(v.get("pair",{}).get("outside",0) for v in out["objective"].values()),
                reference_failures=sum(s["outside"] for a in out["input_reference"].values()
                                      for s in a.values()),
                copy_failures=wrong_copy, conditional_excess=excess,
                changed_switches=sum(v.get("pair",{}).get("different",0) for v in out["route"].values()),
                changed_choices=sum(v.get("pair",{}).get("different",0)
                                    for k,v in out["objective"].items() if k.startswith("choice_")),
                changed_common_adam=sum(x["common"]["update"].get("pair",{}).get("outside",0)
                                        for x in out["adam"].values()))
