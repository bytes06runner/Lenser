"""Tiny deterministic checks only. No saved fixtures, images, scenes or results."""
from copy import deepcopy
import inspect

import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import OptimizeResult

from lenser import arc_null, joint_light, positive_refit
from lenser import d471_safety as g
from lenser import d471_safety_controls as controls


def raw():
    return OptimizeResult(x=np.zeros(2), jac=np.ones(2), fun=1., nfev=2, nit=1,
                          status=0, success=True)


@pytest.mark.parametrize("key,value", [
    ("success", False), ("success", 1), ("status", False), ("status", 1),
    ("status", -1), ("status", .5), ("nfev", 0), ("nit", -1), ("jac", None),
    ("jac", np.zeros(1)), ("fun", np.nan)])
def test_fail_closed_on_bad_result(key, value):
    r = raw()
    r[key] = value
    with pytest.raises(g.Rejected):
        g.validate_result(r, np.zeros(2), "bounded")


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_invalid_raw_gradient_rejected_before_clipping(value):
    r = raw()
    r.jac[1] = value
    with pytest.raises(g.Rejected, match="raw.jac"):
        g.validate_result(r, r.x, "bounded")
    with pytest.raises(g.Rejected):
        g._callback(lambda x: (0., r.jac))(r.x)
    with pytest.raises(g.Rejected):
        g.checked((np.ones(2), {"block": sparse.csc_matrix([[value]])}), "prior")
    with pytest.raises(g.Rejected):
        g.grid_index(np.array([value]), "pixel")


def test_finite_arguments_overflow_before_clip_and_mask():
    r = raw()
    r.x[0], r.jac[0] = 1.e308, -1.e308
    with np.errstate(over="ignore"), pytest.raises(g.Rejected, match="raw.step"):
        g.validate_result(r, r.x, "bounded")
    with pytest.raises(g.Rejected):
        g.grid_index(np.array([1.e25]), "pixel")


def test_bound_sentinel_confined_to_source_upper_only():
    pairs = [(-1., 1.)]*12 + [(0., 0.), (0., np.inf)]
    assert g.bounded_pairs(pairs, "bounds") is pairs
    for i, pair in [(0, (0., np.inf)), (12, (np.nan, 0.)), (13, (0., -np.inf)),
                    (11, (1., 0.)), (13, (-np.inf, np.inf))]:
        bad = pairs.copy()
        bad[i] = pair
        with pytest.raises(g.Rejected):
            g.bounded_pairs(bad, "bounds")


def test_observers_reject_finite_operands_with_nonfinite_hidden_step():
    def clipped(x):
        return np.clip(x*x, -1., 1.)
    def overwrite(x):
        tmp = x.copy()
        tmp += x
        tmp[:] = 0.
        return tmp
    x = np.array([1.e308])
    for fn in (clipped, overwrite):
        with np.errstate(over="ignore"):
            assert np.isfinite(fn(x)).all()
            with pytest.raises(g.Rejected):
                g._observed(fn)(x)


def test_observer_valid_projection_matches_frozen_and_checks_sparse_solver():
    design = sparse.csr_matrix([[1.], [2.], [3.]])
    prior = sparse.eye(1, format="csc")
    inputs = (np.ones(3), np.eye(3), design, prior, np.ones(1))
    guarded = g._observed(arc_null.project, _factor=g._observed(arc_null._factor))
    assert controls.fingerprint(arc_null.project(*inputs)) == controls.fingerprint(guarded(*inputs))
    class BadSolve:
        def solve(self, b):
            return np.full(b.shape, np.inf)
    with pytest.raises(g.Rejected):
        guarded(*inputs, factor=(prior, BadSolve()))
    # An infinite norm can otherwise make the accuracy comparison vacuous.
    huge = np.full((3, 1), 1.e200)
    with np.errstate(over="ignore"), pytest.raises(g.Rejected):
        guarded(inputs[0], huge, *inputs[2:])


def test_measurement_isolation_and_valid_reference():
    before = [(fn, fn.__code__, inspect.getsource(fn)) for fn in
              (arc_null.measure, positive_refit.PositiveRefit.solve, joint_light.JointLight.solve)]
    case = controls.compare_valid(2, None)
    assert case["passed"] and case["operators"] == 1
    for fn, code, source in before:
        assert fn.__code__ is code and inspect.getsource(fn) == source


def test_independent_history_reconciliation():
    rows = [dict(stage=k, status=2, accepted=True) for k in
            ("rigid", "flexible", "slope", "detector")]
    summary = dict(status=0, vector_sha256="abc", cost=1., steps=2)
    rows += [dict(summary, stage=k, accepted=True) for k in ("initial", "continued")]
    fit = dict(start_status=[2]*3, source_fit=dict(status=[]), detector_fit=dict(status=[2]))
    g._histories(fit, summary, summary, rows)
    for status in [[], [1], [2, 2], [True], [2.]]:
        bad = deepcopy(fit)
        bad["detector_fit"]["status"] = status
        with pytest.raises(g.Rejected):
            g._histories(bad, summary, summary, rows)


def test_empty_and_misaligned_mass_banks_and_single_use():
    model, data, fields = controls.algebra(0)
    for count, bank in [(0, fields), (3, fields), (1, fields[:-2])]:
        guard = g._Measurement(3, count)
        with pytest.raises(g.Rejected, match="incomplete field"):
            guard.measure(model, data, fields=bank)
        assert not guard.attempts and guard.operators == 0
        with pytest.raises(g.Rejected, match="consumed"):
            guard.measure(model, data, fields=fields)
    with pytest.raises(g.Rejected, match="moment"):
        g._Measurement(3, 1).maps(dict(terms=dict(center=np.ones(4))))


def test_convex_status_and_solver_diagnostics_are_identical():
    for record in controls.optimizer_parity():
        assert record["observed"] == record["reference"]


@pytest.mark.parametrize("key", ["fun", "jac"])
def test_masked_faults_are_never_skipped(key):
    r = raw()
    r[key] = np.ma.array([1., np.nan], mask=[False, True])
    with pytest.raises(g.Rejected):
        g.validate_result(r, r.x, "bounded")


def test_grid_before_mask_checks_flattened_address():
    for function in (g.source_grid.hats, g.source_grid.negative_gradient):
        checked = g._observed(function)
        extra = () if function is g.source_grid.hats else (np.ones(81),)
        with pytest.raises(g.Rejected):
            checked(np.ones(1), np.array([2.**60]), 9, 1., *extra)
        actual = checked(np.ones(1), np.array([-50.]), 9, 1., *extra)
        if extra:
            assert not np.any(actual)
        else:
            assert actual.nnz == 0


def test_public_boundary_and_map_ties():
    from scripts.s3_d471_safety import ROOT, pack, yaml
    guard = g.NumericalGuard(yaml.safe_load((ROOT/pack.SPEC).read_text()))
    with pytest.raises(g.Rejected, match="blind input"):
        guard.run(np.ones((2, 2)))
    with pytest.raises(g.Rejected, match="consumed"):
        guard.run(np.ones((2, 2)))
    m = g._Measurement(3, 1)
    terms = dict(center=[1., 2., 2., 1., 0., 3.], bias=np.zeros(6),
                 variance=np.ones(6), energy=np.ones(6), robust=np.ones(6))
    raw_maps, banks = m.maps(dict(terms=terms, rms=1.))
    assert g.d471_guard._decision(raw_maps[0])[2:] == (None, (1, 2))
    assert g.d471_guard._decision(banks["both_fine"])[2:] == (2, (2,))


def test_registered_denominators_and_output_refusal():
    from scripts import s3_d471_safety as runner
    plan = runner.yaml.safe_load((runner.ROOT/runner.CONFIG).read_text())
    names = [name for name, *_ in controls.fault_plan()]
    assert len(names) == len(set(names)) == plan["negative_count"]
    assert set(names) == controls.expected_faults(plan)
    previous = runner.results_io.read_results(runner.ROOT/runner.PRIOR)["results"]["fit"]
    assert sorted(previous["failures"]) == sorted(plan["historical_controls"])
    with pytest.raises(g.Rejected):
        controls.assess(dict(negative={}, valid={}, convex=[]), [], plan)
    incomplete = dict(negative=dict.fromkeys(names[:-1]), valid={}, convex=[])
    with pytest.raises(g.Rejected):
        controls.assess(incomplete, previous["failures"], plan)
    bad = dict(reason="optimizer status", calls=2, expected_call=2, operators=1,
               attempt=dict(stage="source", accepted=False))
    assert not controls.passed_fault(bad, 2, "source", "optimizer status")


def test_warning_veto_and_exclusive_publication(monkeypatch, tmp_path):
    from scripts import s3_d471_safety as runner
    monkeypatch.setattr(controls, "assess", lambda *_: [])
    with pytest.raises(ValueError, match="verdict drift"):
        runner.verify(dict(seconds=1, unexpected_warnings={"bad": 1}, failures=[], passed=True),
                      dict(plan={"max_seconds": 2}, prior_failures=[]))
    out = tmp_path/"old"
    out.write_text("original")
    monkeypatch.setattr(runner.results_io, "write_results", lambda p, **kw: p.write_text("new"))
    with pytest.raises(FileExistsError):
        runner.publish(out, {}, {})
    assert out.read_text() == "original"

@pytest.mark.parametrize("key,bad", [("cost", np.ones(1)), ("optimality", np.ones(1)),
                                      ("njev", 1.5), ("njev", -1), ("njev", False)])
def test_malformed_diagnostics_even_if_candidate_is_discarded(key, bad):
    row = OptimizeResult(x=np.ones(2), fun=np.ones(3), jac=np.ones((3, 2)), grad=np.ones(2),
                         active_mask=np.zeros(2), cost=2., optimality=0., success=True,
                         status=1, nfev=3, njev=2)
    row[key] = bad
    with pytest.raises(g.Rejected):
        g.validate_result(row, row.x, "trf", pixels=3)


@pytest.mark.parametrize("phase", ["convex", "valid", "fault"])
def test_partial_trace_survives_abort(phase, monkeypatch):
    from scripts import s3_d471_safety as runner
    def interrupt(active):
        active["attempts"] = [{"stage": "dummy"}]
        raise TimeoutError
    def convex(cases, active):
        cases.append({"solver": "completed"})
        if phase == "convex":
            interrupt(active)
    def compare(*args, active):
        if phase == "valid":
            interrupt(active)
        return {"completed": True}
    monkeypatch.setattr(controls, "optimizer_parity", convex)
    monkeypatch.setattr(controls, "compare_valid", compare)
    monkeypatch.setattr(controls, "fault_case", lambda *args, active: interrupt(active))
    data = {}
    with pytest.raises(TimeoutError):
        runner.run(data, {"plan": {"valid": {"toy": []}}})
    assert data["convex"] == [{"solver": "completed"}]
    assert data["active"]["attempts"] == [{"stage": "dummy"}]
    assert data["active"]["name"]
    if phase == "fault":
        assert data["valid"]["toy"]["completed"]


def test_matching_but_invalid_fingerprints_and_status_are_blocked():
    from scripts import s3_d471_safety as runner
    plan = runner.yaml.safe_load((runner.ROOT/runner.CONFIG).read_text())
    # Unit-only records exercise the decision reader without executing the batch.
    plan["valid"] = {"unit": [2, None]}
    negative = {name: dict(operators=0, calls=args[0], expected_call=args[0], reason=reason,
                           attempt=dict(stage=stage, accepted=False))
                for name, args, stage, reason in controls.fault_plan()}
    valid = controls.compare_valid(2, None)
    source = dict(convex=controls.optimizer_parity(), negative=negative, valid={"unit": valid})
    def check(data):
        return controls.assess(data, plan["historical_controls"], plan)
    assert not check(source)
    bad = deepcopy(source)
    bad["convex"][1].update(status=1)
    assert check(bad) == ["minimize"]
    bad["convex"][0].update(reference="", observed="")
    assert check(bad) == ["least_squares", "minimize"]
    attempts = valid["attempts"]
    attempts[-1]["vector_sha256"] = attempts[-2]["vector_sha256"]
    assert check(source) == ["unit"]
    del negative["jac_nan"]
    with pytest.raises(g.Rejected):
        check(source)
