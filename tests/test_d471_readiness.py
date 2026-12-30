"""Small independent checks only. Never invoke the device probe or any closed panel."""
from base64 import b64decode
from hashlib import sha256
import json

import numpy as np
import pytest
import torch
import yaml

from scripts import s3_d471_ready_pack as pack
from lenser import d471_readiness as ready, d471_guard, d471_spatial as spatial

SPEC = yaml.safe_load((pack.ROOT/pack.old.SPEC).read_text())
CFG = yaml.safe_load((pack.ROOT/pack.CONFIG).read_text())


def test_scope_and_lineage():
    files = set(pack.FILES)
    assert len(files) == len(pack.FILES)
    assert {"LICENSE", pack.CONFIG, pack.RUNNER, pack.old.SPEC} <= files
    assert all(not any(word in f for word in ("fixture", "render", "sealed", "results/",
                                             "data/", "safety_controls")) for f in files)
    assert not CFG["science"] and SPEC["holdout"] == "sealed" and not SPEC["limits"]["authorized"]
    assert sha256((pack.ROOT/pack.old.SPEC).read_bytes()).hexdigest() == CFG["proposal_sha256"]
    assert all(type(v) is str for v in CFG["pins"].values())
    assert CFG["disposable_seed"] == int(sha256(("lenser-"+pack.TAG).encode()).hexdigest()[:8], 16)
    assert CFG["disposable_seed"] not in SPEC["sources"].values()
    assert set(CFG["order"]) == set(SPEC["learning"]["methods"])
    assert CFG["timeout_seconds"] == 60*SPEC["limits"]["fixture_cpu_minutes"]
    assert CFG["queue_seconds"] == 300
    meta = json.loads((pack.ROOT/pack.JOB/"kernel-metadata.json").read_text())
    assert pack.metadata(meta, CFG) == meta
    for bad in (dict(dataset_sources=["dirty"]), dict(is_private=False), dict(docker_image="latest")):
        with pytest.raises(ValueError):
            pack.metadata(meta | bad, CFG)


def test_fixed_geometry_and_hashes():
    a = ready.inputs(SPEC)
    # The deployment supplies exact bytes. Different libm implementations can
    # round trigonometric functions differently when checking the grid locally.
    encoded = (pack.ROOT/"tests/fixtures/d471_ready_sites.b64").read_text().strip()
    sites = np.frombuffer(b64decode(encoded, validate=True), dtype="<f8").reshape(-1, 2)
    native = d471_guard.grid(SPEC)
    assert sites.shape == native.shape
    np.testing.assert_allclose(sites, native, rtol=0, atol=2.e-15)
    checks = {k: sha256(x.tobytes()).hexdigest() for k, x in (a | {"grid": sites}).items()}
    args = ready.projection_inputs(SPEC)
    assert CFG["input_sha256"] == checks | {"projection": ready.projection_digest(args)}
    args[2].indices[0] += 1
    assert ready.projection_digest(args) != CFG["input_sha256"]["projection"]
    o = SPEC["physics"]["observation"]
    sigma = np.sqrt(o["seconds"]*o["scale_arcsec"]**2*10**(.4*(o["zp"]-o["sky_mag_arcsec2"]))
                    + o["read_e"]**2)
    assert a["matrix"].max() > 4*sigma
    distances = np.linalg.norm(a["targets"][:, None]-sites, axis=-1)
    assert distances.min(1).max() < SPEC["learning"]["disk_radius_pixels"]*o["scale_arcsec"]


@pytest.mark.parametrize("arm", CFG["order"])
def test_independent_derivative_and_selection(arm):
    n = SPEC["physics"]["observation"]["crop"]
    sites = np.array([[.8, .1], [-.7, 0.], [.3, -.8], [.2, 1.]])
    truth = np.array([[.82, .11], [-.72, .01]])
    z = torch.cos(torch.arange(n*n*4, dtype=torch.float64)/13).reshape(4,n,n).requires_grad_()
    terms = spatial.spatial_losses(*z.chunk(2), torch.tensor(sites), torch.tensor(truth), SPEC)
    terms.total(arm).backward()
    ref = ready.reference(z, sites, truth, SPEC, arm)
    torch.testing.assert_close(ref["logit_gradient"], z.grad, rtol=1.e-11, atol=1.e-13)
    torch.testing.assert_close(ref["total"], terms.total(arm), rtol=1.e-11, atol=1.e-13)
    for method, index in terms.indices.items():
        assert torch.equal(ref["choice_"+method], index)


def test_exact_discrete_and_numeric_veto():
    a = dict(initial=torch.tensor([.1]), loss=torch.tensor([.1]), choice=torch.tensor([1]))
    def check(b):
        return ready.decision(ready.compare(a, b, CFG["atol"], CFG["rtol"]))
    assert check(a)
    assert check(a | {"loss": a["loss"]+1.e-8})
    assert not check(a | {"initial": a["initial"]+1.e-8})
    assert not check(a | {"loss": a["loss"]+.001})
    assert not check(a | {"choice": a["choice"]+1})
    for value in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            check(a | {"loss": torch.tensor([value])})


def test_missing_or_malformed_control_stops():
    with pytest.raises(ValueError, match="unregistered"):
        ready.probe(SPEC, CFG | {"order": ["disk"]}, None, {})
    with pytest.raises(ValueError, match="input drift"):
        ready.probe(SPEC, CFG, np.zeros((1,2)), {})
    assert not ready.decision({})


def test_receipt_must_be_complete():
    from scripts.s3_d471_ready_check import accepted
    assert not accepted(CFG, {}, {"success": True}, {})
    for flag in (True, False):
        assert not accepted(CFG, {}, {"success": flag}, {"results": {"passed": True}, "provenance": {}})


def test_locks_and_scope():
    assert CFG["pins"].keys() == CFG["artifacts"].keys()
    for name, row in CFG["artifacts"].items():
        assert len(bytes.fromhex(row["sha256"])) == 32
        assert row["url"].startswith("https://files.pythonhosted.org/")
        assert row["url"].endswith("/"+row["filename"])
        assert "-"+CFG["pins"][name] in row["filename"]
    launcher = (pack.ROOT/pack.JOB/"launch.py").read_text()
    for flag in ("--no-index", "--no-build-isolation", "--no-deps", "--require-hashes"):
        assert flag in launcher
    assert CFG["timeout_seconds"]*CFG["allocated_t4_max"]/3600 <= SPEC["limits"]["kaggle_single_gpu_hours"]
