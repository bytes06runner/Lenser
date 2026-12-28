"""D-462. Fixtures check accounting and sky units without reading candidate data."""
import math
import pytest
from scripts import s3_public_sample as p


def fixture():
    return (dict(sample=dict(galaxy_quasar_pairs=8, galaxies_seen_twice=2,
                             by_survey={"x": 2, "y": 4}),
                 example_target=dict(ra_hms="23:56:00", dec_dms="+00:00:00")),
            dict(cosmos_center_deg=[1, 0], cosmos_veto_deg=3,
                 alpha=.05, half_width=.25, pre_assignment_attrition=.2))


def test_counts_and_wrap():
    data, cfg = fixture()
    s = p.check(data, cfg)
    assert s["ceiling"] == 6
    assert s["minimum_gap"] == math.ceil(math.log(40) / (2 * .25**2)) - 6
    assert s["separation_deg"] == pytest.approx(2)
    assert s["target_inside_veto"]
    cfg["cosmos_veto_deg"] = s["separation_deg"]
    assert p.check(data, cfg)["target_inside_veto"]
    cfg["cosmos_veto_deg"] /= 2
    assert not p.check(data, cfg)["target_inside_veto"]


@pytest.mark.parametrize("pairs, repeats", [(8, 1), (13, 7), (6, False), (5, -1), (8., 2)])
def test_refuse_inconsistent_inputs(pairs, repeats):
    data, cfg = fixture()
    data["sample"].update(galaxy_quasar_pairs=pairs, galaxies_seen_twice=repeats)
    with pytest.raises(ValueError):
        p.check(data, cfg)


def test_replay_keeps_decision_exact():
    from scripts.s3_public_sample_report import check_replay
    saved = p.check(*fixture())
    computed = dict(saved, separation_deg=saved["separation_deg"] + 1e-14)
    check_replay(saved, computed)
    with pytest.raises(ValueError):
        check_replay(saved, dict(computed, target_inside_veto=False))
    with pytest.raises(ValueError):
        check_replay(saved, dict(computed, separation_deg=math.nan))
