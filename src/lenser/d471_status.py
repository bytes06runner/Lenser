"""Exercise the unchanged status gate with controlled optimizer outputs.

No galaxy model, image, fit on a scene, or score generation. The operator
sentinel is the first instruction after the frozen acceptance predicate.
"""
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.optimize import OptimizeResult, least_squares, minimize

from lenser import arc_null, positive_refit
from lenser.d471_numerics import finite


class ReachedOperators(Exception):
    """Reached the first call after the acceptance predicate."""


def entered(joint, initial, continued, amplitude=0.):
    x = np.zeros(14)
    x[12] = amplitude
    model = SimpleNamespace(joint=SimpleNamespace(measure=lambda image: joint),
                            fit_null=lambda image, params: (None, None, x, initial, continued))
    with patch.object(arc_null, "operators", side_effect=ReachedOperators):
        try:
            arc_null.measure(model, None)
        except ReachedOperators:
            return True
        except ValueError as exc:
            if str(exc) != "incomplete foreground fit":
                raise
            return False
    raise RuntimeError("control sentinel bypassed")


def quadratic(x):
    d = finite(x - .375)
    return float(finite(finite(d*d).sum()/2)), d.copy()


def optimizer_cases():
    """Real SciPy convergence and budget exhaustion on fixed convex problems."""
    def linear(x):
        return finite(x - np.array([.375, -.25]))
    trf = [least_squares(linear, np.zeros(2), method="trf", max_nfev=n) for n in (8, 1)]
    lb = [minimize(quadratic, np.zeros(14), method="L-BFGS-B", jac=True,
                   bounds=[(-1., 1.)]*12 + [(0., 0.), (-1., 1.)],
                   options={"maxiter": n}) for n in (8, 1)]
    for pair in (trf, lb):
        for r in pair:
            for key in ("x", "fun", "jac"):
                finite(r[key])
        if not pair[0].success or pair[1].success:
            raise RuntimeError("missing positive or exhaustion control")
    if not (trf[0].status > 0 and trf[1].status == 0 and lb[0].status == 0 and lb[1].status != 0):
        raise RuntimeError("unexpected SciPy status convention")
    return trf, lb


def joint_record(ok, key=None, status=None):
    # Both component lists include the status of any attempted but rejected candidate.
    parts = {"start": [ok]*3, "source": [ok, ok], "detector": [ok, ok]}
    if key is not None:
        name, index = key
        parts[name][index] = status
    return dict(start_status=parts["start"], source_fit=dict(status=parts["source"], params=[]),
                detector_fit=dict(status=parts["detector"]))


def refit_status(record):
    """Isolate result handling in the real PositiveRefit.solve from any field calculation."""
    n = len(record.x)
    model = SimpleNamespace(lo=-np.ones(n), hi=np.ones(n), scale=np.ones(n),
                            fields=[np.zeros((2, 1))], cfg={"tol": 1.e-6})
    with patch.object(positive_refit, "minimize", return_value=record):
        return positive_refit.PositiveRefit.solve(model, np.zeros(n), None, None, None, 1)[1]


def status_panel():
    trf, lb = optimizer_cases()
    ok, cap = (int(r.status) for r in trf)
    good, stopped = (refit_status(r) for r in lb)
    if [good["status"], stopped["status"]] != [r.status for r in lb]:
        raise ArithmeticError("unexpected refit status conversion")
    clean = joint_record(ok)
    cases = {"valid": entered(clean, good, good),
             "valid_no_components": entered(dict(start_status=[ok]*3,
                 source_fit=dict(status=[], params=[]), detector_fit=dict(status=[])), good, good),
             "initial_limit": entered(clean, stopped, good),
             "continued_limit": entered(clean, good, stopped),
             "nonzero_null": entered(clean, good, good, amplitude=.125)}
    for plane, names in (("start", ["rigid", "flexible", "slope"]),
                         ("source", ["source_first", "source_last"]),
                         ("detector", ["detector_first", "detector_last"])):
        for i, name in enumerate(names):
            cases[name+"_limit"] = entered(joint_record(ok, (plane, i), cap), good, good)
    # Faults injected at the optimizer return boundary. These are not failures
    # observed in the old data or assertions that SciPy produced them.
    faults = {}
    for field in ("fun", "x", "jac"):
        for label, value in (("nan", np.nan), ("posinf", np.inf), ("neginf", -np.inf)):
            bad = OptimizeResult(lb[0].copy())
            if field == "fun":
                bad.fun = value
            else:
                bad[field] = bad[field].copy()
                bad[field][0] = value
            result = dict(entered=False, projected_finite=None)
            try:
                diag = refit_status(bad)
            except ValueError as exc:
                if str(exc) != "nonfinite refit":
                    raise
            else:
                result.update(entered=entered(clean, diag, good),
                              projected_finite=bool(np.isfinite(diag["projected_inf"])))
            faults[field+"_"+label] = result
    failures = [k for k, v in cases.items() if v != k.startswith("valid")]
    failures += [k for k, v in faults.items() if v["entered"]]
    return dict(trf=[ok, cap], lbfgsb=[good["status"], stopped["status"]],
                entered=cases, injected=faults, failures=failures, passed=not failures)
