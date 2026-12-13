import numpy as np
from scripts import s3_operating_point as O


def test_cosmos_cluster_and_synthetic_identity():
    keys = O.clusters(np.arange(4), np.array([0, 1, 0, 2]), np.array([1, 1, 1, 1]))
    assert keys.tolist() == [-2, 1, -2, 3]
    assert O.split(keys)[0] == O.split(keys)[2]


def test_calibration_threshold_does_not_use_scoring_labels():
    p = np.tile(np.eye(3), (100, 1, 1))
    plain = np.arange(100) < 50
    k = np.arange(100)
    p[~O.split(k), :, :] = [1, 0, 0]
    r = O.compare(dict.fromkeys(O.E.ARMS, p), k, plain, n_boot=20)
    s = r['scores']['teacher_off']
    assert s['threshold'] == 1 and s['pooled_recovery'] == 0
    assert r['ci95']['intervention_minus_control']['varied_false_alarm'] == [0, 0]
