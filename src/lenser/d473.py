"""Artificial scheduling controls. Never read science data or train a learner."""
from hashlib import sha256, shake_256
import json
import math
import re
import warnings

import numpy as np


def require(condition, name):
    if not condition:
        raise ValueError(name)


def canonical(value):
    """Canonical bytes preserve the sign of zero in diagnostics too."""
    return json.dumps(value, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()


def digest(blob):
    return sha256(blob).hexdigest()


def wire(array, shape):
    require(type(array) is np.ndarray and array.shape == shape and
            array.dtype == np.dtype("<f8") and array.dtype.metadata is None and
            np.isfinite(array).all(), "invalid array")
    return array.tobytes(order="C")


def panel(cfg, n, excluded):
    """Four deterministic warped level sets with fixed, independent byte textures."""
    y, x = (np.indices((n, n), dtype=np.float64) - (n-1)/2) / n
    images = {}
    for j in range(4):
        key = f"{cfg['namespace']}|{cfg['seed']}|{j}"
        b = np.frombuffer(shake_256(key.encode()).digest(n*n), np.uint8).reshape(n, n)
        # Each pair contains one narrower and one wider contour, opposite tilts.
        u, v = (x + (1-2*(j//2))*.011), (y + (-1)**j*.013)
        q = np.hypot(u + .012*np.sin((12+j)*v), v + .009*np.cos((14-j)*u))
        z = (q - (.222 + .012*(j % 2)) - .010*np.cos((11+j)*u + 16*v)) / (.046+.004*(j % 2))
        a = (520 + 94*np.sin((17+j)*x - (9+2*j)*y + j))*np.exp(-z*z) + .22*(b-127.5)
        images[j] = wire(a, (n, n))
    ids = set(map(digest, images.values()))
    require(len(ids) == 4 and ids.isdisjoint(excluded), "input collision")
    return images


def peaks(values, lim):
    top, second = map(float, np.sort(values)[-2:][::-1])
    def tol(x):
        return lim["separation"]*(lim["atol"]+lim["rtol"]*abs(x))
    require((top == second or top-second > tol(top)+tol(second))
            and (top == 0 or abs(top)>tol(top)), "ambiguous Guarded score")
    leaders = np.flatnonzero(values == top).tolist()
    return dict(top=top, second=second, leaders=leaders, positive=top>0,
                choice=leaders[0] if top>0 and len(leaders)==1 else None)


def history(rows, maximum):
    """Reconcile every attempt, including non-improving final candidates."""
    stages = [a["stage"] for a in rows]
    expected = ["rigid", "flexible", "slope"]
    for plane in ("source", "detector"):
        require(stages.count(plane) <= maximum, "too many components")
        expected.extend([plane]*stages.count(plane))
    require(stages == expected + ["initial", "continued"], "attempt order")
    widths = {"rigid":11, "flexible":15, "slope":16}
    canonical(rows)
    for row in rows:
        name = row["stage"]
        trf = name not in ("initial", "continued")
        require(row["accepted"] is True and row["success"] is True and
                type(row["status"]) is int and row["status"] in ((1,2,3,4) if trf else (0,))
                and isinstance(row["message"], str) and type(row["evaluations"]) is int
                and row["evaluations"]>0 and type(row["jacobian_evaluations"]) is int
                and row["jacobian_evaluations"]>=0 and math.isfinite(row["cost"]), "fit status")
        keys = ["x", "jac", "vector"]
        if trf:
            keys.extend(["fun", "grad"])
            require(row["cost"]>=0 and 0<=row["optimality"]<math.inf
                    and row["vector_sha256"]==row["x_sha256"]
                    and all(x in (-1,0,1) for x in row["active"]), "trf diagnostics")
            if name in widths:
                require(len(row["active"]) == widths[name], "trf width")
        else:
            require(type(row["steps"]) is int and row["steps"]>=0, "bounded fit")
        require(all(re.fullmatch("[a-f0-9]{64}",row[k+"_sha256"]) for k in keys), "fit hash")
    retained = {}
    for plane in ("source", "detector"):
        best = rows[2]
        candidates = [r for r in rows if r["stage"] == plane]
        for i, trial in enumerate(candidates):
            require(len(trial["active"]) == 16+3*(i+1), "component width")
            if trial["cost"] >= best["cost"]:
                require(i+1 == len(candidates), "continued discarded fit")
                break
            best = trial
        retained[plane] = best["x_sha256"]
    return retained


def unpack(raw, spec, lim):
    """Rebuild the frozen reductions from both raw FP64 planes."""
    base = spec["baseline"]
    count = len(base["radii_arcsec"])*base["angles"]
    k = base["subdivision"]
    sites = ((len(base["radii_arcsec"])-1)*k+1)*base["angles"]*k
    wire(raw, (2, sites))
    maps = {"both_fine":np.maximum(raw[0],raw[1]), "small_fine":raw[1],
            "reference_coarse":raw[0,:count]}
    scores = {"raw":raw, **maps}
    arrays = {name:wire(a,a.shape) for name,a in scores.items()}
    return dict(fp={name:digest(blob) for name,blob in arrays.items()},
                fp64le={name:blob.hex() for name,blob in arrays.items()},
                peaks={name:peaks(maps[name],lim) for name in base["banks"]})


def validate(row, image_id, grid_id, spec, lim):
    require(row["image"] == image_id and row["grid"] == grid_id and
            row["operators"] == 1 and row["null"] == row["attempts"][-2]["vector_sha256"],
            "measurement identity")
    kept = history(row["attempts"], spec["baseline"]["solver"]["components"])
    require(row["retained"] == kept, "component summary")
    raw = np.frombuffer(bytes.fromhex(row["scores"]["fp64le"]["raw"]), "<f8").reshape(2,-1)
    require(canonical(unpack(raw,spec,lim)) == canonical(row["scores"]), "map or peak mismatch")
    require(all(w.endswith(" encountered in matmul") for w in row["warnings"]), "warning")
    return canonical(row)


def measure(blob, spec, lim, trace):
    """Only a single anonymous, immutable crop reaches the original Guarded path."""
    from lenser.d471_safety import NumericalGuard

    n = spec["physics"]["observation"]["crop"]
    image = np.frombuffer(blob, "<f8").reshape(n,n)
    require(wire(image,(n,n)) == blob and not image.flags.writeable, "transfer")
    monitor = NumericalGuard(spec)
    g = monitor.trace
    trace.update(image=digest(blob), grid=digest(wire(monitor._sites,(g.sites,2))))
    with warnings.catch_warnings(record=True) as events:
        warnings.simplefilter("error")
        warnings.filterwarnings("always", message=r".* encountered in matmul$", category=RuntimeWarning)
        try:
            raw, maps = monitor.run(image)
        finally:
            trace.update(attempts=g.attempts, operators=g.operators,
                         warnings=[str(e.message) for e in events])
        require(all(issubclass(e.category, RuntimeWarning) for e in events),"unexpected warning")
    trace["scores"] = unpack(raw,spec,lim)
    for name in (*spec["baseline"]["banks"], "reference_coarse"):
        size = g.count if name=="reference_coarse" else g.sites
        require(wire(maps[name],(size,)).hex() == trace["scores"]["fp64le"][name],
                "bank drift")
    require(wire(image,(n,n)) == blob, "modified input")
    trace["null"] = digest(g.null_fit[2].tobytes())
    trace["retained"] = {key:digest(np.asarray(g.joint_fit[key+"_fit"]["params"],"<f8").tobytes())
                         for key in ("source","detector")}
    return trace
