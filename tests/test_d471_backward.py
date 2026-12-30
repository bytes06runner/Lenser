"""Non-scientific, small independent checks of the new diagnostic."""
from pathlib import Path

import pytest
import torch
import yaml

from lenser import d471_backward as b, d471_spatial as spatial

ROOT = Path(__file__).resolve().parents[1]


def test_small_tape():
    s = yaml.safe_load((ROOT/"configs/p6_s3_d471_proposal_v1.yaml").read_text())
    s["learning"]["channels"] = [4, 8]
    x = torch.arange(4*56**2).view(4,1,56,56).float()
    x = (x*13 % 83)*2 - 27
    sites = torch.cartesian_prod(*[torch.linspace(-1.3,1.3,12,dtype=torch.float64)]*2)
    truth = sites[[12, 80]]
    base = b.old.model(s, 641)
    with spatial._deterministic("cpu"):
        cpu = b.trace(base, x, sites, truth, s, "cpu")
    out = {}
    b.analyze({"cpu":cpu}, s, sites, truth, base.sigma, out)
    assert out["stage"] == "complete" and "head" in out["layers"]
    assert len(out["accumulation"]) == 1 and out["adam"]
    assert all(item["outside"] == 0 for item in out["input_reference"]["cpu"].values())


def test_signed_difference_and_bound():
    a = torch.tensor([1., 0., -1.],dtype=torch.float64)
    c = a + torch.tensor([2.e-7,-3.e-7,0.],dtype=torch.float64)
    row = b.diff(a, c)
    assert row["outside"] == 1 and row["signed"] < 0 and row["index"] == 1
    assert b.envelope(a, c, a.abs(), 10)["excess"] == 1
    with pytest.raises(ValueError):
        b.diff(c, a*float("nan"))


def test_disposable_step():
    p = torch.tensor([.5,-.1,0.], dtype=torch.float32)
    g = torch.tensor([1.e-8,-.35,0.], dtype=torch.float32)
    learn = dict(lr=.0003,weight_decay=.0001)
    param = torch.nn.Parameter(p.clone())
    opt = b.optimizer([param], learn)
    param.grad = g
    opt.step()
    observed = b.moments(opt,param,p)
    expected = b.adam64(p,g,learn)
    for k in expected:
        torch.testing.assert_close(expected[k], observed[k].double(), atol=4.e-8, rtol=1.e-6)
    assert expected["update"][0] < 0 < expected["update"][1]


def test_weighted_violation_coordinate():
    a = torch.tensor([100., 0.], dtype=torch.float64)
    other = a + torch.tensor([1.e-5, -9.e-8], dtype=torch.float64)
    row = b.diff(a, other)
    assert row["index"] == 1 and row["signed"] < 0 and row["outside"] == 1


def test_objective_difference_veto():
    record = dict(layers={}, accumulation={}, route={}, input_reference={}, adam={},
                  objective={"total":{"pair":{"outside":1}}})
    assert b.checks(record)["objective_pair"] == 1


def test_packaging_does_not_run_closed_checks():
    from scripts import s3_d471_back_pack as pack
    assert pack.SLUG.endswith("d471-backward-v1")
    assert pack.FILES.count(pack.RUNNER) == 1
    assert pack.RUNNER not in pack.FROZEN
    assert not any("render" in f or "fixture" in f or f.startswith(("data/","results/"))
                   for f in pack.FILES)
    assert not any(f.startswith("scripts/") and f != pack.RUNNER for f in pack.FILES)
