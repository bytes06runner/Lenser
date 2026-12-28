"""Tiny graph fixtures only. No science inputs."""
import pytest

from scripts.s3_refsdal_ancestry_report import lineage


def test_bridge_closure_and_distinct_namespaces():
    edges = {"c": ["h"], "b": ["h"], "a": ["j"], "d": ["k"]}
    obs = {"c": ["k"], "b": ["i"], "a": ["i"], "d": ["h"]}
    keys = {"muse": {m: ["same"] for m in edges},
            "hst": {"h": ["1"], "j": ["1"], "k": ["1"]}}
    hits = {"c": {"field": "test", "block": "a"}}
    seed, cubes, direct, hst, eso, table = lineage("test", hits, edges, obs, keys)
    assert seed == {"c"} and cubes == {"a", "b", "c"}
    assert direct == {"h"} and hst == {"h", "j"}
    assert eso == {"i", "k"} and table == {"1": ["h", "j"]}
    with pytest.raises(ValueError, match="no archived"):
        lineage("other", hits, edges, obs, keys)
    with pytest.raises(ValueError, match="single consistent"):
        lineage("test", {**hits, "d": hits["c"]}, edges, obs, keys)
    with pytest.raises(ValueError, match="unlinked seed"):
        lineage("test", {**hits, "e": hits["c"]}, edges, obs, keys)
    hits["c"]["block"] = "c"
    with pytest.raises(ValueError, match="single consistent"):
        lineage("test", hits, edges, obs, keys)
    del keys["hst"]["j"]
    with pytest.raises(ValueError, match="missing endpoints"):
        lineage("test", hits, edges, obs, keys)
