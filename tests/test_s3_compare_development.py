"""Small checks for matched development comparisons."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import s3_compare_development as comparison
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("key", ["psf_fwhm", "background_rms"])
def test_intervention_preserves_original_and_other_settings(key):
    paint = {name: np.array([0.1, 0.3]) for name in ("background_rms", "psf_fwhm")}
    prior = {key + "_log_uniform": [0.01, 0.4]}
    new = comparison.changed_paint(paint, prior, key)
    np.testing.assert_allclose(new[key], [0.2, 0.4])
    for name in paint:
        np.testing.assert_allclose(paint[name], [0.1, 0.3])
        if name != key:
            np.testing.assert_array_equal(new[name], paint[name])


def test_half_recovery_does_not_split_tied_scores():
    tied = comparison.recovery_at_half_sensitivity(np.ones(3), np.ones(6))
    assert tied == {"auroc": 0.5, "false_positive_rate": 1.0, "recovery_rate": 1.0}
    perfect = comparison.recovery_at_half_sensitivity(np.zeros(3), np.arange(1, 7))
    assert perfect == {"auroc": 1.0, "false_positive_rate": 0.0, "recovery_rate": 0.5}
