import pytest

from scripts.s3_arc_pool import remaining


def test_catalogue_history_counts_calibration_and_trial_once():
    catalogue = set(range(8))
    assert remaining(catalogue, {0, 12}, [1, 2], [3, 4]) == {5, 6, 7}
    for cohort in ([0], [2], [4, 4], [8]):
        with pytest.raises(ValueError, match='history'):
            remaining(catalogue, {0}, [1, 2], cohort)
