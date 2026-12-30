"""Bounded D-471 engineering measurements with disposable optimizer state only."""
from copy import deepcopy
from hashlib import sha256
from time import perf_counter

import numpy as np
import torch
from scipy import sparse

from lenser import arc_null, d471_safety as safety, d471_spatial as spatial


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs(spec):
    """Integer index patterns and binary fractions, unrelated to a galaxy."""
    n = spec["physics"]["observation"]["crop"]
    batch = spec["learning"]["blocks_per_update"] * spec["sources"]["training_sources_per_block"]
    z, y, x = np.indices((batch*2, n, n), dtype=np.int64)
    code = ((x+3*z+1)*(y+z+11) + 13*x*x + 7*z*z + 17*y) % 4093
    values = ((code-1700)/32).astype("<f4")[:, None]
    i = np.arange(batch)
    targets = np.stack([np.where(i % 2, -1, 1)*(211 + 7*i),
                        (i*109 % 333)-161], axis=1).astype("<f8") / 256
    # A separate numerical stress tensor for the foreground optimizer.
    matrix = 4. + ((13*x[0] + 7*y[0] + x[0]*y[0]) % 193)/16
    # Two deterministic ramp functions, with no morphology or lens simulation.
    matrix += np.maximum(0, 310 - 18*abs(x[0]-17) - 24*abs(y[0]-28))
    matrix += np.maximum(0, 230 - 21*abs(x[0]-39) - 18*abs(y[0]-33))
    return dict(counts=values, targets=targets, matrix=matrix.astype("<f8"))


def digest(tensor):
    return sha256(tensor.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def model(spec, seed):
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        return spatial.UNet(spec["learning"]["channels"], spec["physics"]["observation"])


def timer(device):
    if device == "cuda":
        torch.cuda.synchronize()
    return perf_counter()


def train_step(net, optimizer, batch, grid, truth, spec, arm):
    """The whole update, including the alternate nomination diagnostic."""
    optimizer.zero_grad(set_to_none=True)
    logits = net(batch)
    injected, smooth = logits.chunk(2)
    terms = spatial.spatial_losses(injected, smooth, grid, truth, spec)
    diagnostics = {}
    if arm in ("paired", "swapped"):
        params = tuple(net.parameters())
        for key in ("paired", "swapped"):
            v = torch.autograd.grad(terms.auxiliary[key], params, retain_graph=True)
            diagnostics[key] = torch.cat([g.reshape(-1) for g in v])
        require(all(p.grad is None for p in params), "diagnostic gradient contamination")
        diagnostics["difference"] = torch.linalg.vector_norm(
            diagnostics["paired"] - diagnostics["swapped"])
        indices = terms.indices
        diagnostics["disagreements"] = (indices["paired"] != indices["swapped"]).sum()
        for key in ("paired", "swapped"):
            diagnostics[key+"_same_rival"] = (indices[key] == indices["rival"]).sum()
        require(torch.isfinite(diagnostics["difference"]) and diagnostics["difference"] > 0
                and diagnostics["disagreements"] > 0, "auxiliary intervention absent")
    loss = terms.total(arm)
    require(torch.isfinite(loss) and torch.isfinite(logits).all(), "invalid objective")
    logits.retain_grad()
    loss.backward()
    require(logits.grad is not None and torch.isfinite(logits.grad).all(), "logit gradient")
    require(all(p.grad is not None and torch.isfinite(p.grad).all() for p in net.parameters()),
            "missing or invalid parameter gradient")
    optimizer.step()
    for p in net.parameters():
        require(torch.isfinite(p).all() and all(torch.isfinite(v).all()
                for v in optimizer.state[p].values()), "invalid optimizer update")
    return logits, terms, diagnostics


def trial(base, spec, arrays, sites, arm, device, times, *, preallocate=False):
    # No weight reuse across trials and no serialization of disposable weights.
    learn = spec["learning"]
    obs = spec["physics"]["observation"]
    net = deepcopy(base).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=learn["lr"], weight_decay=learn["weight_decay"],
                            foreach=False, fused=False)
    if preallocate:
        # Same first step, with moment storage already allocated on the device.
        for p in net.parameters():
            opt.state[p].update(step=torch.tensor(0., dtype=torch.float32),
                                exp_avg=torch.zeros_like(p), exp_avg_sq=torch.zeros_like(p))
    tick = timer(device)
    data = [torch.from_numpy(a).to(device) for a in (arrays["counts"], sites, arrays["targets"])]
    times[device+"_transfer"] = timer(device)-tick
    initial = torch.cat([p.detach().flatten() for p in net.parameters()])
    t = timer(device)
    logits, terms, diag = train_step(net, opt, *data, spec, arm)
    times[device] = timer(device) - t
    batch, grid, truth = data
    require(torch.isfinite(logits).all() and logits.dtype == torch.float32, "invalid logits")
    scores = spatial.sample_logits(logits.detach(), grid, obs["scale_arcsec"])
    radius = obs["scale_arcsec"] * learn["disk_radius_pixels"]
    outside, target = spatial._grid_masks(grid, truth, radius, spec["decision"]["tolerance_arcsec"])
    pixels = spatial.pixel_disk(truth, obs["crop"], obs["scale_arcsec"], radius)
    flat = lambda xs: torch.cat([x.detach().reshape(-1) for x in xs])
    weights = flat(net.parameters())
    state = {key: flat(opt.state[p][key] for p in net.parameters())
             for key in ("exp_avg", "exp_avg_sq", "step")}
    result = dict(initial=initial, inputs=batch, grid=grid, truth=truth,
                  logits=logits, logit_gradient=logits.grad, samples=scores, pixels=pixels, target=target, outside=outside,
                  disk=terms.disk, total=terms.total(arm), gradients=flat(p.grad for p in net.parameters()),
                  weights=weights, update=weights-initial, **state)
    for prefix, group in (("loss", terms.auxiliary), ("choice", terms.indices), ("aux_grad", diag)):
        result.update({prefix+"_"+key: val for key, val in group.items()})
    return {key: v.detach().cpu() for key, v in result.items()}


def compare(cpu, gpu, atol, rtol):
    """Report every mismatch in this one paired observation before stopping."""
    require(cpu.keys() == gpu.keys() and cpu, "missing parity tensors")
    table = {}
    for key, a in cpu.items():
        b = gpu[key]
        require(a.shape == b.shape and a.dtype == b.dtype and a.numel(), "shape/dtype "+key)
        require(torch.isfinite(a).all() and torch.isfinite(b).all(), "nonfinite "+key)
        diff = (b.double()-a.double()).abs()
        exact = key in {"initial", "inputs", "grid", "truth", "step"} or not a.is_floating_point()
        bound = 0 if exact else atol + rtol*a.double().abs()
        table[key] = dict(elements=a.numel(), mismatches=int((diff > bound).sum()),
                          max_abs=diff.max().item(), cpu=digest(a), gpu=digest(b), exact=exact)
    return table


def decision(table):
    return bool(table) and all(r["mismatches"] == 0 and (not r["exact"] or r["cpu"] == r["gpu"])
                               for r in table.values())


def projection_inputs(spec):
    pixels = spec["physics"]["observation"]["crop"]**2
    n = spec["baseline"]["source_fit"]["nodes"]**2 + 12
    blocks = spec["baseline"]["angles"] * len(spec["baseline"]["radii_arcsec"])
    i, j = np.arange(pixels), np.arange(blocks)
    design = sparse.csr_matrix((np.r_[1.+(i%11)/16, (i%7+1)/32],
                                (np.r_[i, i], np.r_[i*19 % n, (i*19+1) % n])), shape=(pixels, n))
    prior = sparse.eye(n, format="csc")
    t = ((i[:, None]*(j+3)+j*j+7) % 251-125)/128
    return ((i%97-48)/64, t, design, prior, (np.arange(n)%59-29)/64)


def projection_digest(args):
    h = sha256()
    for a in args:
        for x in ((a.data, a.indices, a.indptr) if sparse.issparse(a) else (a,)):
            h.update(repr((a.shape, getattr(a, "format", None), x.shape, x.dtype.str)).encode())
            h.update(x.tobytes())
    return h.hexdigest()


def projection_cost(spec, args, output):
    """Coupled sparse algebra only, excluding solver fitting and image generation."""
    protected_factor = safety._observed(arc_null._factor)
    protected = safety._observed(arc_null.project, _factor=protected_factor)
    from lenser.d471_guard import grid
    blocks, rem = divmod(2*len(grid(spec)), args[1].shape[1])
    require(not rem and blocks > 0, "incomplete template bank")
    readings = dict(plain=[], protected=[])
    output["projection_seconds"] = readings
    for order in (("plain", "protected"), ("protected", "plain")):
        results = {}
        for key in order:
            fn = arc_null.project if key == "plain" else protected
            start = perf_counter()
            factor = (arc_null._factor if key == "plain" else protected_factor)(*args[2:4])
            results[key] = [fn(*args, factor=factor) for _ in range(blocks)]
            readings[key].append(perf_counter()-start)
        for raw, checked in zip(results["plain"], results["protected"], strict=True):
            require(raw.keys() == checked.keys() and all(np.array_equal(raw[k], values)
                    for k, values in checked.items()), "projection parity")
    output["projection_ratio"] = sum(readings["protected"])/sum(readings["plain"])


def probe(spec, cfg, sites, output):
    """No alternative device, arm, seed, tolerance or retry on failure."""
    from lenser.d471_guard import grid
    require(cfg["order"] == ["paired", "swapped", "disk", "rival"] and
            cfg["atol"] == 1.e-8 and cfg["rtol"] == 1.e-6 and cfg["timing_repeats"] == 3,
            "unregistered comparison")
    arrays = inputs(spec)
    observed = {key: sha256(a.tobytes()).hexdigest() for key, a in arrays.items()}
    args = projection_inputs(spec)
    observed["projection"] = projection_digest(args)
    observed["grid"] = sha256(sites.tobytes()).hexdigest()
    require(observed == cfg["input_sha256"], "algebra input drift")
    require(np.allclose(sites, grid(spec), rtol=0, atol=2.e-15), "grid drift")
    output["inputs"] = observed
    output["stage"] = "projection overhead"
    projection_cost(spec, args, output)
    base = model(spec, cfg["disposable_seed"])
    output["trials"] = {}
    for arm in cfg["order"]:
        output["stage"] = arm
        row = output["trials"][arm] = {"seconds": {}}
        records = {}
        row["reference"] = {}
        for device in ("cpu", "cuda"):
            row["active"] = device
            with spatial._deterministic(device):
                records[device] = trial(base, spec, arrays, sites, arm, device, row["seconds"])
            ref = row["reference"][device] = reference_table(
                records[device], sites, arrays["targets"], spec, cfg, arm)
            require(decision(ref), "independent logit algebra "+device)
        row["active"] = "compare"
        table = row["parity"] = compare(records["cpu"], records["cuda"], cfg["atol"], cfg["rtol"])
        row["failed"] = [name for name, check in table.items() if check["mismatches"]]
        if arm in ("paired", "swapped"):
            row["diagnostic"] = {k: float(r["aux_grad_difference"]) for k, r in records.items()}
            require(min(row["diagnostic"].values()) > 0, "identical auxiliary gradients")
        require(decision(table), "CPU/GPU parity")
        del records
    output["stage"] = "protected fit"
    start = perf_counter()
    guard = safety.NumericalGuard(spec)
    try:
        guard.run(arrays["matrix"])
    finally:
        output["protected_seconds"] = perf_counter()-start
        output["attempts"] = guard.trace.attempts
        output["operator_calls"] = guard.trace.operators
        output["null_completed"] = guard.trace.null_fit is not None
    output["stage"] = "warm timings"
    timings = output["timings"] = {}
    for arm in cfg["order"]:
        times = timings[arm] = []
        for _ in range(cfg["timing_repeats"]):
            row = {}
            with spatial._deterministic("cuda"):
                result = trial(base, spec, arrays, sites, arm, "cuda", row, preallocate=True)
            times.append(row)
            expected = output["trials"][arm]["parity"]
            require(all(digest(x) == expected[k]["gpu"] for k, x in result.items()),
                    "nonrepeatable CUDA path")
    output["stage"] = "measured"

def reference(logits, sites, truth, spec, arm):
    """Independent CPU double interpolation, nominations, loss and logit derivative."""
    from scipy.special import expit
    z = logits.detach().cpu().numpy().astype(np.float64)
    m, n = len(truth), z.shape[-1]
    obs, learn = spec["physics"]["observation"], spec["learning"]
    scale = obs["scale_arcsec"]
    xy = sites/scale + (n-1)/2
    x, y = np.floor(xy).astype(int).clip(0, n-2).T
    dx, dy = (xy - np.stack([x, y], axis=1)).T
    stencil = [(y, x, (1-dx)*(1-dy)), (y+1, x, (1-dx)*dy),
               (y, x+1, dx*(1-dy)), (y+1, x+1, dx*dy)]
    sampled = sum(w*z[:, r, c] for r, c, w in stencil)
    distances = np.linalg.norm(truth[:, None]-sites, axis=2)
    outside = distances > spec["decision"]["tolerance_arcsec"]
    targets = distances.argmin(axis=1)
    rows = np.arange(m)
    yy, xx = np.indices((n, n))
    coords = (np.stack([xx, yy], axis=2)-(n-1)/2)*scale
    disk = np.linalg.norm(coords-truth[:, None, None], axis=3) <= scale*learn["disk_radius_pixels"]
    label = np.concatenate((disk, np.zeros_like(disk)))
    pos, neg = z[label], z[~label]
    objective = (np.logaddexp(0, -pos).mean()+np.logaddexp(0, neg).mean())/2
    gradient = np.where(label, -expit(-z)/(2*pos.size), expit(z)/(2*neg.size))
    out = dict(samples=sampled, outside=outside, pixels=disk, target=targets, disk=objective)
    slopes = {}
    for name, donor in (("paired", m+rows), ("rival", rows), ("swapped", m+(rows ^ 1))):
        chosen = np.array([np.flatnonzero(mask)[np.argmax(sampled[j, mask])]
                           for mask, j in zip(outside, donor, strict=True)])
        out["choice_"+name] = chosen
        delta = learn["margin"] + sampled[rows, chosen] - sampled[rows, targets]
        out["loss_"+name] = learn["coefficient"] * np.logaddexp(0, delta).mean()
        slopes[name] = learn["coefficient"]*expit(delta)/m
    for name in ("paired", "swapped"):
        out["loss_"+name] = (out["loss_"+name] + out["loss_rival"])/2
    out["total"] = objective if arm == "disk" else objective + out["loss_"+arm]
    if arm != "disk":
        for key in (arm, "rival"):
            chosen = out["choice_"+key]
            for r, c, w in stencil:
                gradient[rows, r[chosen], c[chosen]] += w[chosen]*slopes[key]/2
                gradient[rows, r[targets], c[targets]] -= w[targets]*slopes[key]/2
    out["logit_gradient"] = gradient
    return {k: torch.as_tensor(v) for k, v in out.items()}


def reference_table(record, sites, truth, spec, cfg, arm):
    expected = reference(record["logits"], sites, truth, spec, arm)
    actual = {k: record[k].to(dtype=v.dtype) for k, v in expected.items()}
    return compare(expected, actual, cfg["atol"], cfg["rtol"])
