"""Read-only numerical observers for the frozen D-471 Guarded measurement.

Per measurement, bind private copies of the pinned functions to the same
arithmetic plus identity checks. No assignments to imported modules,
original classes, solver results or model arrays. No scene or file loader.
"""
from __future__ import annotations

import ast
from copy import copy, deepcopy
from hashlib import sha256
import inspect
from numbers import Integral, Number
from textwrap import dedent
from types import MethodType

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import SuperLU

from lenser import (arc_null, arc_prediction, arc_scale, d471_guard, halo_scan,
                    inference_gate, joint_light, positive_refit, source_grid)


class Rejected(ValueError):
    """A failed check invalidates the entire measurement."""


def require(valid, site):
    if not valid:
        raise Rejected(site)


def checked(value, site):
    """Inspect numerical payloads without changing their type, bits or order."""
    require(not np.ma.isMaskedArray(value), site)
    if sparse.issparse(value):
        checked(value.data, site)
    elif isinstance(value, SuperLU):
        checked((value.L, value.U), site)
    elif isinstance(value, dict):
        for key, part in value.items():
            checked(part, f"{site}.{key}")
    elif isinstance(value, (tuple, list)):
        for part in value:
            checked(part, site)
    elif isinstance(value, (np.ndarray, Number, np.bool_)):
        require(np.isfinite(value).all(), site)
    return value


def upper(value, site):
    """Only source-node upper bounds carry the optimizer's +inf sentinel."""
    require(not np.ma.isMaskedArray(value) and value.ndim == 1 and value.size > 13
            and np.isfinite(value[:13]).all()
            and np.isposinf(value[13:]).all(), site)
    return value


def bounded_pairs(value, site):
    for pair in value:
        require(not np.ma.isMaskedArray(pair) and len(pair) == 2 and
                not any(np.ma.isMaskedArray(v) for v in pair), site)
    lo, hi = np.asarray(value).T
    checked(lo, site)
    upper(hi, site)
    require(np.all(lo <= hi), site)
    return value


def grid_index(value, site, n=1):
    checked(value, site)
    # Both bilinear kernels form b*n+a before masking. Include the +1
    # neighbour on each axis. Use Python ints so the proof cannot overflow.
    if value.size:
        radius = max(abs(int(value.min())), abs(int(value.max())))
        require((radius+1)*(int(n)+1) <= np.iinfo(np.intp).max, site)
    return value


def integer(value):
    return isinstance(value, Integral) and not isinstance(value, (bool, np.bool_))


def real_scalar(value):
    return (isinstance(value, (int, float, np.integer, np.floating))
            and not isinstance(value, (bool, np.bool_)) and np.isfinite(value))


def diagnostics(result, trf):
    """Only serialize finite numbers. Leave the optimizer result untouched."""
    row = {"message": str(result.get("message", ""))}
    for key, name in (("status", "status"), ("nfev", "evaluations"),
                      ("njev", "jacobian_evaluations"), ("nit", "steps")):
        if integer(result.get(key)):
            row[name] = int(result[key])
    if isinstance(result.get("success"), (bool, np.bool_)):
        row["success"] = bool(result.success)
    for key, name in (("cost" if trf else "fun", "cost"), ("optimality", "optimality")):
        value = result.get(key)
        if real_scalar(value):
            row[name] = float(value)
    for key in ("x", "fun", "jac", "grad", "active_mask"):
        value = result.get(key)
        if isinstance(value, np.ndarray) and not np.ma.isMaskedArray(value) and np.isfinite(value).all():
            if key == "active_mask":
                row["active"] = value.tolist()
            else:
                row[key+"_sha256"] = sha256(value.tobytes()).hexdigest()
    if trf and "x_sha256" in row:
        row["vector_sha256"] = row["x_sha256"]
    return row


def validate_result(result, initial, method, pixels=None):
    """Check raw returns before a cost comparison, rescaling, or projection."""
    trf = method == "trf"
    require(integer(result.get("status")) and
            isinstance(result.get("success"), (bool, np.bool_)) and result.success and
            result.status in ((1, 2, 3, 4) if trf else (0,)), "optimizer status")
    required = ("x", "fun", "jac", "nfev") + (
        ("cost", "optimality", "active_mask", "grad") if trf else ("nit",))
    for key in required:
        require(key in result and result[key] is not None, "missing " + key)
        checked(result[key], "raw." + key)
    checked(result, "raw")
    for key in ("njev", "nit"):
        if key in result:
            require(integer(result[key]) and result[key] >= 0, "invalid " + key)
    require(result.x.shape == initial.shape and integer(result.nfev) and result.nfev > 0,
            "invalid parameter or evaluation count")
    if trf:
        require(result.fun.ndim == 1 and result.fun.size and
                (pixels is None or result.fun.size == pixels) and
                result.jac.shape == (result.fun.size, initial.size) and
                result.grad.shape == result.active_mask.shape == initial.shape and
                np.isin(result.active_mask, [-1, 0, 1]).all() and
                real_scalar(result.cost) and real_scalar(result.optimality) and
                result.cost >= 0 and result.optimality >= 0, "invalid least squares result")
    else:
        require(real_scalar(result.fun) and result.jac.shape == initial.shape and
                integer(result.nit) and result.nit >= 0, "invalid bounded result")
        inverse = result.get("hess_inv")
        if inverse is not None:
            for key in ("sk", "yk", "rho"):
                checked(getattr(inverse, key), "inverse." + key)
        # A finite raw pair can still overflow on subtraction before clipping.
        checked(result.x - result.jac, "raw.step")
    return result


class _Observe(ast.NodeTransformer):
    """Embed identity checks at expression boundaries, including temporaries.

    Only the module-owned functions selected below are compiled. Never
    inspect uninitialized np.empty storage. Its assigned expressions and
    the complete array at consumption are checked. Bound sentinel handling
    is confined to the upper-bound expressions in PositiveRefit.solve.
    """
    def __init__(self, fn):
        self.name = fn.__qualname__
        self.refit = fn is positive_refit.PositiveRefit.solve

    def wrap(self, node, helper="_check471"):
        call = ast.Call(ast.Name(helper, ast.Load()),
                        [node, ast.Constant(f"{self.name}:{node.lineno}")], [])
        return ast.copy_location(call, node)

    def visit_Call(self, node):
        name = ast.unparse(node.func)
        self.generic_visit(node)
        if name == "np.floor":
            call = self.wrap(node, "_index471")
            call.args.append(ast.Name("n", ast.Load()))
            return call
        if self.refit and name == "list":
            return self.wrap(node, "_pairs471")
        if name == "np.empty":
            return node
        return self.wrap(node, "_bound471" if self.refit and name == "self.hi.copy" else "_check471")

    def visit_BinOp(self, node):
        bound = self.refit and isinstance(node.left, ast.Name) and node.left.id == "hi"
        return self.wrap(self.generic_visit(node), "_bound471" if bound else "_check471")

    def visit_UnaryOp(self, node):
        return self.wrap(self.generic_visit(node))

    def visit_Subscript(self, node):
        self.generic_visit(node)
        return self.wrap(node) if isinstance(node.ctx, ast.Load) else node

    def visit_AugAssign(self, node):
        self.generic_visit(node)
        # These targets are names or basic slices with no side effects.
        read = deepcopy(node.target)
        read.ctx = ast.Load()
        return [node, ast.copy_location(ast.Expr(self.wrap(read)), node)]


class _Strip(ast.NodeTransformer):
    """Removing just observer calls must recover the exact expression tree."""
    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id in {"_check471", "_bound471", "_pairs471", "_index471"}:
            return self.visit(node.args[0])
        return self.generic_visit(node)

    def visit_Expr(self, node):
        if (isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "_check471"
                and isinstance(node.value.args[0], (ast.Name, ast.Subscript))):
            return None
        return self.generic_visit(node)


def _observed(fn, **bindings):
    source = dedent(inspect.getsource(fn))
    tree = ast.parse(source)
    original = ast.dump(tree)
    tree = ast.fix_missing_locations(_Observe(fn).visit(tree))
    require(ast.dump(_Strip().visit(deepcopy(tree))) == original, "observer changed expression")
    namespace = dict(fn.__globals__, _check471=checked, _bound471=upper,
                     _pairs471=bounded_pairs, _index471=grid_index, **bindings)
    exec(compile(tree, "<observed " + fn.__qualname__ + ">", "exec"), namespace)
    return namespace[fn.__name__]


def _interpolate(kernel):
    """Check the JIT boundary, including coordinates before integer conversion."""
    def invoke(u, v, n, step, light, adjoint, *args):
        checked((u, v, step, light, adjoint), "interpolation inputs")
        require(step > 0, "grid spacing")
        for axis in (u, v):
            index = checked(axis / step + n//2, "interpolation coordinate")
            require(np.all(np.abs(index) < 2.**63), "interpolation index")
        return checked(kernel(u, v, n, step, light, adjoint, *args), "interpolation result")
    return invoke


def _callback(fn):
    def evaluate(x, *args):
        checked(x, "trial parameters")
        return checked(fn(x, *args), "objective or derivative")
    return evaluate


def _histories(fit, initial, continued, attempts):
    """Check all recorded attempts against the summaries consumed downstream."""
    start = fit["start_status"]
    require(len(start) == 3, "incomplete initialization")
    history = list(zip(("rigid", "flexible", "slope"), start))
    for plane in ("source", "detector"):
        history.extend((plane, code) for code in fit[plane + "_fit"]["status"])
    history.extend((("initial", initial["status"]), ("continued", continued["status"])))
    require(all(integer(code) for _, code in history) and
            history == [(r["stage"], r["status"]) for r in attempts] and
            all(r["accepted"] for r in attempts), "optimizer history mismatch")
    for row, record in zip(attempts[-2:], (initial, continued)):
        require(row["vector_sha256"] == record["vector_sha256"] and
                row["cost"] == record["cost"] and row["steps"] == record["steps"],
                "null summary mismatch")


class _Measurement:
    """One measurement per instance. Keep the attempt log even on rejection."""

    def __init__(self, sites, count):
        self.sites = sites
        self.count = count
        self.attempts = []
        self._pixels = None
        self.operators = 0
        self.started = False
        self.joint_fit = None
        self.null_fit = None
        self._trf = inference_gate.least_squares
        self._bounded = positive_refit.minimize
        self.scores = _observed(arc_null.scores)

    def _attempt(self, stage, solver, fun, x0, **kw):
        trf = solver is self._trf
        row = dict(stage=stage, accepted=False)
        self.attempts.append(row)
        checked(x0, "start")
        if trf:
            lo, hi = checked(kw["bounds"], "component bounds")
            kw["jac"] = _callback(kw["jac"])
        else:
            lo, hi = np.asarray(kw["bounds"]).T
            bounded_pairs(kw["bounds"], "null bounds")
        result = solver(_callback(fun), x0, **kw)
        # Retain all safe diagnostics even for an attempt about to be vetoed.
        row.update(diagnostics(result, trf))
        validate_result(result, x0, "trf" if trf else "bounded", self._pixels)
        if not trf:
            require(result.x[12] == 0, "nonzero null")
        require(np.all(result.x >= lo) and np.all(result.x <= hi), "infeasible result")
        if not trf:
            x = checked(result.x*self._scale, "physical parameters")
            row.update(steps=int(result.nit), vector_sha256=sha256(x.tobytes()).hexdigest())
        row["accepted"] = True
        return result

    def _fit_model(self, original):
        """Keep model parameter arrays and dispatch isolated from caller state."""
        refit, joint, f = map(copy, (original, original.joint, original.f))
        refit.joint = joint
        refit.f = joint.f = f
        self._pixels = f.n**2
        self._scale = refit.scale
        checked((refit.scale, refit.lo, refit.blur, refit.fields, refit.log_r, refit.dx,
                 refit.dy, refit.cfg, joint.r, joint.lo, joint.hi, joint.scan.grid,
                 joint.scan.fields, f.x, f.y, f.dx, f.dy, f.radius, f.sky, f.sigma,
                 joint.width, refit.step), "model")
        upper(refit.hi, "source bounds")
        require(np.all(refit.scale > 0) and np.all(refit.lo <= refit.hi), "scales/bounds")

        def bind(obj, name, **bindings):
            return MethodType(_observed(getattr(type(obj), name), **bindings), obj)

        angular = iter(("rigid", "flexible"))
        null = iter(("initial", "continued"))

        def angular_attempt(*args, **kwargs):
            return self._attempt(next(angular), self._trf, *args, **kwargs)

        def bounded_attempt(*args, **kwargs):
            return self._attempt(next(null), self._bounded, *args, **kwargs)

        def component_attempt(*args, **kwargs):
            return self._attempt(self._plane, self._trf, *args, **kwargs)

        f.solve_image = bind(f, "solve_image", least_squares=angular_attempt)
        f.forward = bind(f, "forward")
        f.project = bind(f, "project")
        joint.rays = bind(joint, "rays")
        joint.model = bind(joint, "model")
        solve = bind(joint, "solve", least_squares=component_attempt)

        def components(start, obs, sigma, plane, *, initial=False):
            self._plane = "slope" if initial else plane
            return solve(start, obs, sigma, plane, initial=initial)

        joint.solve = components
        measure = bind(joint, "measure", response=_observed(halo_scan.response))

        def joint_measure(image):
            self.joint_fit = checked(measure(image), "joint")
            return self.joint_fit

        joint.measure = joint_measure
        refit.start = bind(refit, "start")
        refit.rays = bind(refit, "rays")
        refit.loss = bind(refit, "loss", _sample=_interpolate(positive_refit._sample),
                          _grad=_interpolate(positive_refit._grad),
                          smoothness=_observed(positive_refit.smoothness))
        refit.solve = bind(refit, "solve", minimize=bounded_attempt)
        fit_null = bind(refit, "fit_null")

        def fit(image, params):
            self.null_fit = checked(fit_null(image, params), "null")
            _, _, x, a, b = self.null_fit
            _histories(self.joint_fit, a, b, self.attempts)
            require(sha256(x.tobytes()).hexdigest() == a["vector_sha256"], "null vector")
            return self.null_fit

        refit.fit_null = fit
        return refit

    def measure(self, model, image, *, fields=None):
        require(not self.started, "guard already consumed")
        self.started = True
        require(type(model) is positive_refit.PositiveRefit and
                type(model.joint) is joint_light.JointLight and
                type(model.f) is inference_gate.AngularFit and model.joint.f is model.f,
                "unexpected detector")
        require(fields is not None and fields.shape == (2*self.sites, 2, model.f.x.size)
                and fields.dtype == np.float64 and 0 < self.count < self.sites,
                "incomplete field banks")
        checked((image, fields), "measurement inputs")
        refit = self._fit_model(model)
        build = _observed(arc_prediction.operators, hats=_observed(source_grid.hats),
                          negative_gradient=_observed(source_grid.negative_gradient),
                          parity=_observed(arc_prediction.parity))

        def operators(obj, x, peak):
            self.operators += 1
            return build(obj, x, peak)

        factor = _observed(arc_null._factor)
        measure = _observed(arc_null.measure, operators=operators, _factor=factor,
                            precision=_observed(arc_prediction.precision),
                            _sample=_interpolate(positive_refit._sample),
                            project=_observed(arc_null.project, _factor=factor),
                            scores=self.scores)
        output = checked(measure(refit, image, fields=fields), "measurement")
        require(self.operators == 1, "operator boundary")
        return output

    def maps(self, record):
        require(all(np.shape(row) == (2*self.sites,) for row in record["terms"].values()),
                "incomplete moment banks")
        raw = self.scores(record["terms"], record["rms"])["guarded"].reshape(2, -1)
        return checked((raw, arc_scale.searches(raw, self.count)), "maps")


class NumericalGuard:
    """Single-use adapter for the pinned blind input. No scoring on exceptions."""

    def __init__(self, spec):
        d471_guard._validate(spec)
        self._used = False
        self._spec = deepcopy(spec)
        self._sites = d471_guard.grid(spec)
        b = spec["baseline"]
        self._count = len(b["radii_arcsec"])*b["angles"]
        self.trace = _Measurement(len(self._sites), self._count)

    def run(self, image):
        require(not self._used, "guard already consumed")
        self._used = True
        d471_guard._validate(self._spec)
        b, physics = self._spec["baseline"], self._spec["physics"]
        size = physics["observation"]["crop"]
        require(type(image) is np.ndarray and image.dtype == np.float64 and
                image.dtype.metadata is None and image.shape == (size, size), "blind input")
        crop = checked(image.copy(order="C"), "crop")
        crop.setflags(write=False)
        model, cosmo = d471_guard._model(b, physics)
        require(np.array_equal(self._sites[:self._count], model.joint.scan.grid), "coarse grid")
        fields = _observed(arc_scale.fields, halo=_observed(halo_scan.halo))(
            model, cosmo, model.cfg["scan"], self._sites, b["mass_fraction"])
        record = self.trace.measure(model, crop, fields=fields)
        return self.trace.maps(record)
