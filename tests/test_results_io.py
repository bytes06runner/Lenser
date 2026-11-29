import json

import pytest

from lenser import provenance
from lenser.results_io import ResultsError, read_results, write_results


def _prov(repo, entry, dirty=False):
    p = provenance.collect(seed=0, config={"k": 1}, dataset_version="v0", entry_point=entry, repo_root=repo)
    p["git_dirty"] = dirty
    return p


def test_round_trip(tmp_repo, entry, tmp_path):
    path = write_results(tmp_path / "r.json", results={"acc": 0.5}, provenance=_prov(tmp_repo, entry))
    doc = read_results(path)
    assert doc["results"] == {"acc": 0.5}
    assert doc["provenance"]["seed"] == 0


def test_refuses_dirty_tree(tmp_repo, entry, tmp_path):
    with pytest.raises(ResultsError, match="uncommitted"):
        write_results(tmp_path / "r.json", results={}, provenance=_prov(tmp_repo, entry, dirty=True))
    assert not (tmp_path / "r.json").exists()


def test_allow_dirty_keeps_the_flag(tmp_repo, entry, tmp_path):
    path = write_results(tmp_path / "r.json", results={}, provenance=_prov(tmp_repo, entry, dirty=True), allow_dirty=True)
    assert read_results(path)["provenance"]["git_dirty"] is True


def test_refuses_missing_provenance_keys(tmp_repo, entry, tmp_path):
    prov = _prov(tmp_repo, entry)
    del prov["seed"]
    with pytest.raises(ResultsError, match="seed"):
        write_results(tmp_path / "r.json", results={}, provenance=prov)


def test_refuses_clean_flag_with_uncommitted_entry_point(tmp_repo, entry, tmp_path):
    prov = _prov(tmp_repo, entry)
    prov["entry_point"] = dict(prov["entry_point"], clean=False)
    with pytest.raises(ResultsError, match="entry_point"):
        write_results(tmp_path / "r.json", results={}, provenance=prov)


def test_refuses_nan(tmp_repo, entry, tmp_path):
    with pytest.raises(ValueError):
        write_results(tmp_path / "r.json", results={"x": float("nan")}, provenance=_prov(tmp_repo, entry))
    assert list(tmp_path.glob("*.json")) == []  # no half-written file left behind


def test_read_rejects_hand_written_file(tmp_path):
    (tmp_path / "hand.json").write_text(json.dumps({"results": {"acc": 0.99}}))
    with pytest.raises(ResultsError):
        read_results(tmp_path / "hand.json")


def test_read_rejects_schema_copy_with_placeholder_provenance(tmp_path):
    fake = {
        "schema": "lenser.results/v1",
        "provenance": {k: None for k in provenance.REQUIRED_KEYS} | {"git_dirty": False},
        "results": {},
        "macros": {"AccFake": 1},
    }
    (tmp_path / "fake.json").write_text(json.dumps(fake))
    with pytest.raises(ResultsError, match="invalid"):
        read_results(tmp_path / "fake.json")


def test_numpy_scalars_are_written_as_plain_values(tmp_repo, entry, tmp_path):
    """D-154: the stage-2 confirm statistics crashed at the write on a numpy bool nested in the results."""
    import numpy as np

    res = {"a": {"b": {"c": {"fixed": np.bool_(True), "n": np.int64(3), "x": np.float64(0.25)}}}}
    doc = read_results(write_results(tmp_path / "r.json", results=res, provenance=_prov(tmp_repo, entry)))
    assert doc["results"]["a"]["b"]["c"] == {"fixed": True, "n": 3, "x": 0.25}
    assert type(doc["results"]["a"]["b"]["c"]["fixed"]) is bool


def test_numpy_nan_and_arrays_are_still_refused(tmp_repo, entry, tmp_path):
    import numpy as np

    with pytest.raises(ValueError):
        write_results(tmp_path / "r.json", results={"x": np.float64("nan")}, provenance=_prov(tmp_repo, entry))
    with pytest.raises(TypeError):
        write_results(tmp_path / "r.json", results={"x": np.zeros(2)}, provenance=_prov(tmp_repo, entry))
    assert list(tmp_path.glob("*.json")) == []
