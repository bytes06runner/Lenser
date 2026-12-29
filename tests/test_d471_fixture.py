"""No generator calls or science images. D-471 packaging and failure tests."""
import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from scripts import s3_d471_fixture as run, s3_d471_lineage as ancestry, s3_d471_package as pack


def inputs():
    return yaml.safe_load(run.SPEC.read_text()), yaml.safe_load(run.POLICY.read_text())


def test_addresses_no_draw():
    spec, policy = inputs()
    assert run.freeze(spec, policy) == ancestry.keys(spec)
    assert policy["runtime"]["compute_seconds"] == 60*spec["limits"]["fixture_cpu_minutes"]
    assert policy["registration"] == pack.TAG


@pytest.mark.parametrize("item", ["training_allowed", "real_input_allowed", "holdout_allowed",
                                  "performance_preview", "role", "blocks", "addresses"])
def test_reject_scope_changes(item):
    spec, policy = inputs()
    if item in ("role", "blocks"):
        policy["split"][item] = "screen"
    elif item == "addresses":
        policy["lineage"][item] = ""
    else:
        policy[item] = True
    with pytest.raises(ValueError):
        run.freeze(spec, policy)


def test_pair_thresholds_and_unique():
    _, policy = inputs()
    row = dict(role="fixture", streams={}, clean_relative=[0., .01], change_relative=.1,
               deflection_relative=[0., 1e-4, 0.], checks={"ok": True}, passed=True, violations=[])
    assert run.verify_pair(row, {}, policy["tests"])
    for kwargs in (dict(passed=False), dict(violations=["error"]), dict(checks={}),
                   dict(change_relative=.10001), dict(clean_relative=[0., .02]),
                   dict(deflection_relative=[0., 0., float("nan")])):
        assert not run.verify_pair(row | kwargs, {}, policy["tests"])
    with pytest.raises(ValueError):
        run.unique(["0"*64]*2)


def test_serialization_never_exposes_parent():
    x = np.zeros((2, 56, 56))
    x[0, 15, 3] = -1
    y = run.anonymous(x[0])
    assert y.base is None and not y.flags.writeable
    x[0, 15, 3] = 0
    assert y[15, 3] == -1
    for bad in (x, x[0].astype(np.float32), x[0, :52], np.full_like(y, np.nan)):
        with pytest.raises(ValueError):
            run.anonymous(bad)


def test_private_projection():
    assert all(not p.startswith(("data/", "models/", "results/", "notebooks/")) for p in pack.FILES)
    path = Path(pack.ROOT, pack.JOB, "kernel-metadata.json")
    meta = pack.metadata(path.read_bytes())
    for patch in ({"is_private": False}, {"dataset_sources": ["a/b"]},
                  {"enable_gpu": False}, {"kernel_sources": ["a/b"]}):
        with pytest.raises(ValueError):
            pack.metadata(json.dumps(meta | patch))


@pytest.mark.parametrize("key", ["base", "inventory", "addresses"])
def test_pack_ancestry(key):
    _, policy = inputs()
    pack.check_lineage(policy, policy["lineage"])
    with pytest.raises(ValueError, match="ancestry"):
        pack.check_lineage(policy, policy["lineage"] | {key: "changed"})


def test_completion_flag_does_not_qualify():
    from scripts.s3_d471_receipt import assess
    spec, policy = inputs()
    result = dict(stage="complete", trained=False, passed=True, violations=[],
                  allocated_cards=1, seconds=1, setup_seconds=1, gpu={"cuda": "test"},
                  spatial=dict(device="cuda", fixture_seed=policy["split"]["network_check_seed"],
                               passed=True, checks={}, violations=[]), peak_cuda_bytes=1)
    with pytest.raises(ValueError, match="spatial parity"):
        assess({"results": result}, policy, spec)
    result.update(seconds=policy["runtime"]["compute_seconds"]+1)
    with pytest.raises(ValueError, match="duration"):
        assess({"results": result}, policy, spec)
