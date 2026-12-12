"""Stage 3 teacher recheck tests without reading packed sources or rendering images."""

import json

import numpy as np
import pytest

from scripts import s3_teacher_recheck as R


def test_pinned_validation_replay():
    if np.__version__ != "2.1.3":
        pytest.skip("the historical draw requires NumPy 2.1.3")
    pytest.importorskip("torch")
    pytest.importorskip("scipy")

    teacher = json.loads(R.committed_file(*R.TEACHER_RECORD))
    cfg = teacher["provenance"]["config"]["cfg"]
    rows = R.validation_rows(cfg, R.pinned_recipe(cfg), 2000, 1353)
    assert rows.shape == (3072, 4)
    assert tuple(map(len, R.used_ids(rows))) == (1407, 666)
    assert R.check_replay(rows) == "bbdf81f3218b28e6da9e150163dc81fe43bf36ea16103e51de4564db0dd8cbc8"
    with pytest.raises(ValueError, match="validation replay mismatch"):
        R.check_replay(rows[::-1])  # Counts alone cannot validate the RNG replay.

    fit, score = R.split_unused(rows, 2000, 1353, np.random.default_rng(R.SEED))
    assert fit.shape == (200, 2)
    assert score.shape == (393, 2)
    for used, chosen in zip(R.used_ids(rows), np.concatenate([fit, score]).T):
        assert len(np.unique(chosen)) == 593
        assert not np.intersect1d(used, chosen).size


def test_replay_refuses_other_numpy(monkeypatch):
    monkeypatch.setattr(np, "__version__", "2.1.4")
    with pytest.raises(ValueError, match=r"requires NumPy 2\.1\.3, found 2\.1\.4"):
        R.validation_rows(None, None, 2000, 1353)


def test_split_excludes_actual_real_sources_and_all_used_lenses():
    # Columns are lens row, class, family, candidate COSMOS index.
    rows = np.array([[0, 1, 1, 4], [2, 0, 2, 2], [3, 1, 0, 3], [3, 2, 0, 3]])
    used_lenses, used_cosmos = R.used_ids(rows)
    assert used_lenses.tolist() == [0, 2, 3]
    assert used_cosmos.tolist() == [3]

    def split():
        return R.split_unused(rows, 8, 6, np.random.default_rng(12), n_fit=2, n_score=3)

    fit, score = split()
    assert fit.shape == (2, 2)
    assert score.shape == (3, 2)
    lens, cosmos = np.concatenate((fit, score)).T
    assert sorted(lens) == [1, 4, 5, 6, 7]
    assert sorted(cosmos) == [0, 1, 2, 4, 5]
    np.testing.assert_array_equal(np.concatenate(split()), np.concatenate((fit, score)))

    with pytest.raises(ValueError, match="cannot split"):
        R.split_unused(rows, 8, 6, np.random.default_rng(12), n_fit=2, n_score=4)


def test_scoring_counts_images_and_uses_scene_level_bounds():
    logits = np.tile(np.zeros((3, 3)), (393, 1, 1))
    score = R.score_metrics(logits, 1.0)
    assert score["ece"] == pytest.approx(0.0)
    assert score["nll"] == pytest.approx(np.log(3))
    assert score["brier"] == pytest.approx(2 / 3)
    assert score["bin_counts"] == [0] * 5 + [1179] + [0] * 9
    radius = np.sqrt((10 / 393) * np.log(2**15 * 2 / 0.05))
    assert score["ece_interval"] == pytest.approx([0.0, radius])

    # Probability-space clipping would mask these confident wrong predictions.
    assert R.nll(np.array([[0.0, 1000.0, 1000.0]]), np.array([0]), 2.0) == pytest.approx(500 + np.log(2))
