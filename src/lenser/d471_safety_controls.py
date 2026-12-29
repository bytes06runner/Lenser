"""New, fixed algebra controls. No sampler, simulator, detector tuning or files."""
from copy import copy
from hashlib import sha256
import json
import re
from types import FunctionType, MethodType, SimpleNamespace

import numpy as np
from scipy.optimize import OptimizeResult, least_squares, minimize

from lenser import (arc_null, arc_scale, inference_gate, joint_light, positive_refit)
from lenser.d471_safety import _Measurement, Rejected, require


def fingerprint(value):
    """Compare floating values by representation, retaining signed zero."""
    def encode(x):
        if isinstance(x, np.ndarray):
            return [x.dtype.str, x.shape, sha256(x.tobytes()).hexdigest()]
        if isinstance(x, np.generic):
            return encode(x.item())
        if isinstance(x, float):
            return x.hex()
        if isinstance(x, dict):
            return {k: encode(v) for k, v in x.items()}
        if isinstance(x, (tuple, list)):
            return [encode(v) for v in x]
        return x
    return sha256(json.dumps(encode(value), sort_keys=True, allow_nan=False).encode()).hexdigest()


def algebra(components):
    """Small indexed tensor, sinusoidal columns and a duplicated site for ties."""
    fit = inference_gate.AngularFit(.375, .18, 1., 4, 8, sampling=2)
    index = np.arange(fit.x.size, dtype=float) + 1.
    columns = np.array([[np.sin(k*index), np.cos(k*index)] for k in (.47, .81, .47)])
    columns *= .01
    scan = SimpleNamespace(fit=fit, grid=np.array([[1., 0.], [0., 1.], [1., 0.]]),
                           fields=columns.transpose(1, 2, 0))
    cfg = dict(nodes=9, spacing=.32, smooth_width=.08, scale_arcsec=.2,
               max_strength=1.5, initial_steps=8, refine_steps=4, ftol=1.e-5, tol=1.e-6,
               max_nfev=8, components=components, min_peak=0.,
               amplitude_bound=15., position_bound=3.5)
    model = positive_refit.PositiveRefit(joint_light.JointLight(scan, cfg), cfg)
    matrix = (16. + np.arange(fit.n**2) % 7).reshape(fit.n, fit.n)
    return model, matrix, np.concatenate([columns, columns/2])


class Returns:
    """Test doubles exercise the real callbacks. Costs force selection branches.

    All statuses, costs and trials here are controls, never estimates of
    convergence on galaxies. Change one raw field at one requested call.
    """
    def __init__(self, discard_at=None, fault=None, worse=False):
        self.discard_at = discard_at
        self.fault = fault
        self.log, self.settings, self.diagnostics = [], [], []
        self.worse = worse

    def begin(self, fun, x0, kw):
        options = dict(kw)
        if callable(options["jac"]):
            options["jac"] = "analytic"
        self.settings.append(fingerprint((x0, options)))
        if self.fault and self.fault[0] == len(self.settings) and self.fault[1] == "callback":
            bad = x0.copy()
            bad[0] = self.fault[2]
            fun(bad)

    def emit(self, raw):
        self.log.append(fingerprint(raw))
        self.diagnostics.append({k: raw[k] for k in ("status", "success", "message")} |
            dict(evaluations=raw.nfev, jacobian_evaluations=raw.njev,
                 cost=raw.cost if "cost" in raw else raw.fun,
                 x_sha256=sha256(raw.x.tobytes()).hexdigest(),
                 jac_sha256=sha256(raw.jac.tobytes()).hexdigest()) |
            (dict(optimality=raw.optimality, active=raw.active_mask.tolist())
             if "cost" in raw else dict(steps=raw.nit)))
        if self.fault is not None and len(self.log) == self.fault[0]:
            _, key, value, index = self.fault
            if key == "truncate":
                raw.fun, raw.jac = raw.fun[:-1], raw.jac[:-1]
            elif key == "limit":
                raw.status, raw.success = value, False
            elif index is None:
                raw[key] = value
            else:
                raw[key] = raw[key].copy()
                raw[key].flat[index] = value
        return raw

    def trf(self, fun, x0, **kw):
        self.begin(fun, x0, kw)
        x = x0.copy()
        residual = fun(x)
        jac = kw["jac"](x)
        # Repeated cost means the extra component is attempted and discarded.
        depth = max(0, (len(x)-16)//3)
        level = depth if self.discard_at is None else min(depth, self.discard_at-1)
        cost = 1./(1+level) + float(self.worse and depth == self.discard_at)
        return self.emit(OptimizeResult(x=x, fun=residual, jac=jac, cost=cost,
                         grad=jac.T@residual, active_mask=np.zeros_like(x, dtype=int),
                         optimality=0., nfev=1, njev=1, status=2, success=True,
                         message="controlled least squares return"))

    def bounded(self, fun, x0, **kw):
        self.begin(fun, x0, kw)
        x = x0.copy()
        # Distinct continued vector to expose accidental substitution downstream.
        x[-1] += 1./kw["options"]["maxiter"]
        loss, grad = fun(x)
        return self.emit(OptimizeResult(x=x, fun=loss, jac=grad, status=0, success=True,
                         nit=1, nfev=1, njev=1, message="controlled bounded return"))


def _reference(model, image, fields, returns):
    """Use the exact frozen code objects with only the solver globals rebound."""
    def bind(obj, method, **replacements):
        fn = getattr(type(obj), method)
        local = FunctionType(fn.__code__, dict(fn.__globals__, **replacements),
                             fn.__name__, fn.__defaults__, fn.__closure__)
        local.__kwdefaults__ = fn.__kwdefaults__
        setattr(obj, method, MethodType(local, obj))

    model = copy(model)
    model.joint = copy(model.joint)
    model.f = model.joint.f = copy(model.f)
    bind(model.f, "solve_image", least_squares=returns.trf)
    bind(model.joint, "solve", least_squares=returns.trf)
    bind(model, "solve", minimize=returns.bounded)
    log = {}

    def capture(obj, name):
        method = getattr(obj, name)
        def call(*args, **kwargs):
            log[name] = method(*args, **kwargs)
            return log[name]
        setattr(obj, name, call)

    capture(model.joint, "measure")
    capture(model, "fit_null")
    record = arc_null.measure(model, image, fields=fields)
    raw = arc_null.scores(record["terms"], record["rms"])["guarded"].reshape(2, -1)
    return record, log["measure"], log["fit_null"], (raw, arc_scale.searches(raw, 1))


def _observations(raw, joint, null, maps, returns):
    decisions = {k: np.flatnonzero(v == v.max()) for k, v in maps[1].items()}
    return {k: fingerprint(v) for k, v in dict(
        solver_returns=returns.log, settings=returns.settings, joint=joint, null=null, moments=raw,
        maps=maps, leaders=decisions).items()}


def compare_valid(components, discard_at, worse=False, *, active=None):
    model, image, fields = algebra(components)
    expected = Returns(discard_at, worse=worse)
    if active is not None:
        active.update(phase="frozen reference", attempts=expected.diagnostics)
    ref = _observations(*_reference(model, image, fields, expected), expected)
    actual = Returns(discard_at, worse=worse)
    guard = _Measurement(len(fields)//2, 1)
    if active is not None:
        active.update(phase="protected", attempts=guard.attempts)
    guard._trf, guard._bounded = actual.trf, actual.bounded
    record = guard.measure(model, image, fields=fields)
    obs = _observations(record, guard.joint_fit, guard.null_fit, guard.maps(record), actual)
    ref["diagnostics"] = fingerprint(expected.diagnostics)
    obs["diagnostics"] = fingerprint([{k: row[k] for k in keys}
                                      for row, keys in zip(guard.attempts, expected.diagnostics,
                                                           strict=True)])
    attempted = min(discard_at, components) if discard_at else components
    order = ["rigid", "flexible", "slope"] + ["source"]*attempted + ["detector"]*attempted
    order += ["initial", "continued"]
    retained = attempted - int(discard_at is not None)
    depths = [len(guard.joint_fit[key + "_fit"]["params"]) for key in ("source", "detector")]
    return dict(reference=ref, observed=obs, operators=guard.operators, attempts=guard.attempts,
                retained_widths=depths, distinct_nulls=record["digest"] != record["continued"],
                passed=ref == obs and guard.operators == 1 and record["digest"] != record["continued"]
                and [a["stage"] for a in guard.attempts] == order and depths == [16+3*retained]*2)


def fault_case(call, key, value, index, discard_at=2, *, active=None):
    model, image, fields = algebra(3)
    returns = Returns(discard_at, (call, key, value, index))
    guard = _Measurement(len(fields)//2, 1)
    if active is not None:
        active.update(phase="protected", attempts=guard.attempts)
    guard._trf, guard._bounded = returns.trf, returns.bounded
    reason = None
    try:
        guard.measure(model, image, fields=fields)
    except Rejected as exc:
        reason = str(exc)
    return dict(reason=reason, operators=guard.operators, calls=len(returns.settings),
                attempt=guard.attempts[-1], expected_call=call)


def optimizer_parity(cases=None, active=None):
    """Independent fixed convex controls with genuine SciPy termination records."""
    x0 = np.linspace(-.6, .6, 17)
    x0[12] = 0.
    a = np.linspace(1., 1.5, len(x0))
    target = np.linspace(-.25, .25, len(x0))
    bounds = [(-1., 1.)]*12 + [(0., 0.)] + [(0., np.inf)]*4

    def residual(x):
        return a*x - target

    def objective(x):
        r = residual(x)
        return .5*np.dot(r, r), a*r

    if cases is None:
        cases = []
    for fn, fun, kwargs in [
            (least_squares, residual, dict(jac=lambda x: np.diag(a), method="trf",
                                           bounds=(-1., 1.))),
            (minimize, objective, dict(jac=True, method="L-BFGS-B", bounds=bounds))]:
        guard = _Measurement(3, 1)
        guard._scale = np.ones_like(x0)
        if active is not None:
            active.update(name=fn.__name__, phase="reference", attempts=guard.attempts)
        original = fn(fun, x0, **kwargs)
        if active is not None:
            active["phase"] = "protected"
        protected = guard._attempt("convex", fn, fun, x0, **kwargs)

        def digest(result):
            data = dict(result)
            matrix = data.pop("hess_inv", None)
            if matrix is not None:
                data["curvature"] = (matrix.sk, matrix.yk, matrix.rho)
            return fingerprint(data)

        cases.append(dict(solver=fn.__name__, reference=digest(original),
                          observed=digest(protected), status=int(protected.status)))
    return cases


def fault_plan():
    """A cheaper first addition and an equal-cost discard on each plane."""
    stages = ("rigid", "flexible", "slope", "source_first", "source_last",
              "detector_first", "detector_last", "initial", "continued")
    for call, label in enumerate(stages, 1):
        stage = label.split("_")[0]
        trf = stage not in ("initial", "continued")
        limit = 0 if trf else 1
        for suffix, key, value, index, reason in (
            ("limit", "limit", limit, None, "optimizer status"),
            ("false_success", "success", False, None, "optimizer status"),
            ("wrong_status", "status", limit, None, "optimizer status"),
            ("infeasible", "x", -1.e6, 0, "infeasible result")):
            yield label+"_"+suffix, (call, key, value, index), stage, reason
        yield label+"_callback", (call, "callback", np.nan, 0), stage, "trial parameters"
        if label.endswith("_last"):
            yield label+"_truncated", (call, "truncate", None, None), stage, "invalid least squares result"
        if not trf:
            yield label+"_nonzero", (call, "x", .125, 12), stage, "nonzero null"
        for kind, value in (("nan", np.nan), ("neginf", -np.inf), ("posinf", np.inf)):
            for field in (("x", "fun", "jac", "grad", "cost", "optimality") if trf
                          else ("x", "fun", "jac")):
                scalar = field in ("cost", "optimality") or (field == "fun" and not trf)
                name = field+"_"+kind
                if stage != "initial" or field != "jac":
                    name = label+"_"+name
                yield name, (call, field, value, None if scalar else 0), stage, "raw."+field
            if not trf:
                yield label+"_fixed_"+kind, (call, "jac", value, 12), stage, "raw.jac"


def passed_fault(row, call, stage, reason):
    return (row["operators"] == 0 and row["calls"] == row["expected_call"] == call
            and row["attempt"]["stage"] == stage and row["attempt"]["accepted"] is False
            and row["reason"] == reason)


def expected_faults(plan):
    """Build the independent ID manifest from the registered design."""
    roster = plan["roster"]
    names = set(roster["additional"])
    for label in roster["stages"]:
        names.update(label+"_"+s for s in roster["all"])
        mode = "bounded" if label in ("initial", "continued") else "trf"
        for field in roster[mode]:
            prefix = "" if (label, field) == ("initial", "jac") else label+"_"
            names.update(prefix+field+"_"+s for s in roster["nonfinite"])
    require(len(names) == plan["negative_count"], "incorrect registered denominator")
    return names


def digest_valid(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def assess(data, history, plan):
    """Recalculate the decision including missing cases. No solver calls."""
    cases = {name: (args[0], stage, reason) for name, args, stage, reason in fault_plan()}
    negatives = data["negative"]
    valid = data["valid"]
    solvers = data["convex"]
    require(history and sorted(history) == sorted(plan["historical_controls"]) and
            set(negatives) == set(cases) == expected_faults(plan) and set(history) <= set(cases),
            "missing failure controls")
    require(set(valid) == set(plan["valid"]) and
            [v["solver"] for v in solvers] == ["least_squares", "minimize"], "missing parity")
    failures = [name for name, args in cases.items() if not passed_fault(negatives[name], *args)]
    for name in plan["valid"]:
        row = valid[name]
        count, discard, *_ = plan["valid"][name]
        depth = (discard-1) if discard is not None else count
        order = ["rigid", "flexible", "slope"]
        order += ["source"]*(discard or count) + ["detector"]*(discard or count)
        order += ["initial", "continued"]
        attempts = row["attempts"]
        if not (row["operators"] == 1 and row["distinct_nulls"]
                and row["retained_widths"] == [16+3*depth]*2
                and set(row["reference"]) == {"solver_returns", "settings", "diagnostics", "joint", "null",
                                               "moments", "maps", "leaders"}
                and all(digest_valid(h) for h in row["reference"].values())
                and row["reference"] == row["observed"] and row["passed"]
                and len(attempts) == len(order)
                and all(digest_valid(a["vector_sha256"]) for a in attempts)
                and attempts[-1]["vector_sha256"] != attempts[-2]["vector_sha256"]
                and [a["stage"] for a in attempts] == order
                and all(a["accepted"] and a["success"] and a["status"] in
                        ((0,) if a["stage"] in ("initial", "continued") else (1, 2, 3, 4))
                        for a in attempts)):
            failures.append(name)
    for row in solvers:
        codes = (0,) if row["solver"] == "minimize" else (1, 2, 3, 4)
        if (type(row["status"]) is not int or row["status"] not in codes or
                not digest_valid(row["reference"]) or row["reference"] != row["observed"]):
            failures.append(row["solver"])
    return failures
