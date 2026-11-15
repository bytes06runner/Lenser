import json

import pytest

from lenser import provenance
from lenser.results_io import ResultsError, read_results, write_results


def _prov(repo, dirty=False):
    p = provenance.collect(seed=0, config={"k": 1}, dataset_version="v0", repo_root=repo)
    p["git_dirty"] = dirty
    return p


def test_round_trip(tmp_repo, tmp_path):
    path = write_results(tmp_path / "r.json", results={"acc": 0.5}, provenance=_prov(tmp_repo))
    doc = read_results(path)
    assert doc["results"] == {"acc": 0.5}
    assert doc["provenance"]["seed"] == 0


def test_refuses_dirty_tree(tmp_repo, tmp_path):
    with pytest.raises(ResultsError, match="uncommitted"):
        write_results(tmp_path / "r.json", results={}, provenance=_prov(tmp_repo, dirty=True))
    assert not (tmp_path / "r.json").exists()


def test_allow_dirty_keeps_the_flag(tmp_repo, tmp_path):
    path = write_results(tmp_path / "r.json", results={}, provenance=_prov(tmp_repo, dirty=True), allow_dirty=True)
    assert read_results(path)["provenance"]["git_dirty"] is True


def test_refuses_missing_provenance_keys(tmp_repo, tmp_path):
    prov = _prov(tmp_repo)
    del prov["seed"]
    with pytest.raises(ResultsError, match="seed"):
        write_results(tmp_path / "r.json", results={}, provenance=prov)


def test_refuses_nan(tmp_repo, tmp_path):
    with pytest.raises(ValueError):
        write_results(tmp_path / "r.json", results={"x": float("nan")}, provenance=_prov(tmp_repo))
    assert list(tmp_path.glob("*.json")) == []  # no half-written file left behind


def test_read_rejects_hand_written_file(tmp_path):
    (tmp_path / "hand.json").write_text(json.dumps({"results": {"acc": 0.99}}))
    with pytest.raises(ResultsError):
        read_results(tmp_path / "hand.json")
