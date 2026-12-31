"""Offline scalar and accounting checks. No fixture or opaque optimizer execution."""
from copy import deepcopy
from fractions import Fraction as Q
from math import sqrt
import struct

import pytest
import yaml

from scripts import s3_d471_close as c


def test_even_and_signed_exact_rounding():
    for bits in (24,53):
        step = Q(1,2**(bits-1))
        for sign in (-1,1):
            assert c.rn(sign*(1+step/2), bits) == sign
            assert c.rn(sign*(1+3*step/2), bits) == sign*(1+2*step)
            assert c.rn(sign*(1-step/4), bits) == sign
    with pytest.raises(ValueError):
        c.rn(Q(1,2**150))


def test_integer_midpoint_square_root():
    for value in (Q(2), Q(1,1000), Q(17,319), Q(1,1<<80)):
        independent = struct.unpack(">f",struct.pack(">f",sqrt(float(value))))[0]
        assert c.root32(value) == independent
    half = Q(1,1<<24)
    assert c.root32((1+half)**2) == 1
    assert c.root32((1+3*half)**2) == 1+4*half
    assert c.root32((1+half)**2+Q(1,1<<95)) == 1+2*half


@pytest.fixture(scope="module")
def study():
    return c.calculate()


def test_common_and_incomplete_attribution(study):
    k = study["kaggle"]
    u = k["counts"]["update"]
    assert u["cpu"]["outside"] == u["cuda"]["outside"] > 0
    assert not u["pair"]["outside"]
    cases = [x for x in k["extrema"]["cpu"].values() if x["outside"]]
    assert 0 < len(cases) < u["cpu"]["outside"]
    assert all(x["nearest_pass"] and x["reproduced"] and
               x["nearest_error"] < x["threshold"] < abs(x["signed_error"]) for x in cases)
    assert any(not x["reproduced"] for x in k["extrema"]["cuda"].values())
    assert any(x["nearest_error"] > x["threshold"] for x in study["mac"]["extrema"]["cpu"].values())


@pytest.mark.parametrize("field", ["index","ref","tolerance","value"])
def test_refuse_inconsistent_saved_summaries(field):
    r, policy = c.archive.read_job("backward")
    learn = yaml.safe_load(c.archive.archived("configs/p6_s3_d471_proposal_v1.yaml"))["learning"]
    entry = deepcopy(r["adam"]["encoder_0_0.weight"]["common"])
    entry["update"]["cpu"][field] += 1
    with pytest.raises(ValueError):
        c.reconstruct(entry,"cpu",learn,c.PARAM["optimizer"],policy)


def test_counts_and_performance_accounting(study):
    v, cst = study["design"], study["cost"]
    rows = cst["table"]
    assert sum(x["weights"]+x["outputs"] for x in rows) == study["kaggle"]["counts"]["update"]["cpu"]["size"]
    assert cst["direct"]["dx"] == (sum(x["direct"] for x in rows[1:])*cst["passes"])
    assert cst["padded"]["db"] == sum(x["outputs"]*(1 << (cst["batch"]*x["side"]**2-1).bit_length())
                                         for x in rows)*cst["passes"]
    assert cst["evaluation_images"] == (v["arms"]-2)*(v["c"]+2*v["n"])
    assert cst["anchor_s"] == pytest.approx(cst["wall_ns"]*cst["passes"]/1e9/cst["calls"])
    for case in cst["cases"]:
        assert case["wall_s"]*case["cards"]+cst["gpu_reserve"] == cst["gpu_s"]
        assert case["slack_s"]*case["bare_speedup"] == pytest.approx(cst["direct_s"]-cst["anchor_s"])
    for row in cst["scenarios"]:
        assert row["fits"] == (row["t4_h"]*3600 <= cst["gpu_s"] and row["cpu_h"]*3600 <= cst["cpu_s"])
        assert row["cpu_h"]*3600 == pytest.approx(row["t4_h"]*3600/row["cards"] +
                     cst["cpu_reserve"]+row["copies"]*row["protected_s"]*v["images"])
    assert any(x["fits"] for x in cst["scenarios"])
    assert not any(x["fits"] for x in cst["scenarios"] if x["cards"] == c.timing.CFG["allocated_t4_max"])


def test_non_executable_holdout(study):
    assert c.PARAM["holdout"] == "sealed" and not c.PARAM["authorized"]
    assert c.PARAM["alternative"]["status"]=="proposal_only"
    assert not c.PARAM["alternative"]["new_science"]
    original = yaml.safe_load(c.archive.archived("configs/p6_s3_d471_proposal_v1.yaml"))
    assert study["target"] == original["decision"] and c.design(original) == study["design"]
    assert study["feature_bytes"] > original["limits"]["disk_gb"]*10**9
