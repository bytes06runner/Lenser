"""Static D-476 checks. No image access, sample generation, model or launcher."""
from fractions import Fraction

import pytest
from scipy.stats import binom

from scripts import s3_d476 as reader


def inputs():
    law = reader.frozen("configs/p6_s3_d471_proposal_v1.yaml")
    plan = reader.frozen("results/p6/s3_d472_review_v1.json")["plan"]["design"]
    return plan, law, reader.design()["localization"]


def test_rank_and_outcome_spending():
    d, law, extra = inputs()
    h, l, a, b, ranks, outcomes, total, limit = reader.risk(d, law, extra)
    assert float(h) == pytest.approx(binom.cdf(3, 128, .1), abs=1e-15)
    assert float(l) == pytest.approx(binom.sf(24, 128, .1), abs=1e-15)
    assert (ranks, outcomes) == (4, 16)
    assert total == Fraction(46, 1000) + ranks*a + outcomes*b == Fraction(1, 20)
    assert binom.cdf(limit, 640, .1) <= float(b) < binom.cdf(limit+1, 640, .1)
    assert limit == 35 and d["alarm"] == 41
    # Original cuts are fixed. Spending less per rank than the actual tail fails.
    with pytest.raises(ValueError):
        reader.risk(d, law, dict(extra, rank_tail="0.0008"))
    with pytest.raises(ValueError):
        reader.risk(d, law, dict(extra, extra_outcome_tail="0.001"))
    with pytest.raises(ValueError):
        reader.risk(d, law, dict(extra, core=extra["core"][:-1]))


def test_no_speed_or_cache_credit():
    d, _, _ = inputs()
    prior = reader.frozen("results/p6/s3_d474_review_v1.json")["ledger"]
    cfg = reader.frozen("configs/p6_s3_d475_v1.yaml")["schedule"]
    v = reader.frozen("results/p6/s3_d475_review_v1.json")
    (low, calls, quote), overhead = reader.budget(v, prior, cfg, d)
    assert low == 6494863542 * 2848
    assert calls == 5772968708 * 5696
    assert overhead == 72588435959 - 71458506540
    assert quote == calls + overhead*5696
    assert reader.seconds(low-18480*reader.NS) == "17.371367616"
    assert reader.design()["resources"]["authorized_extra_s"] == 0
    for bad in (dict(v, parallel_complete=1), dict(v, recovery=0),
                dict(v, ledger=dict(v["ledger"], left=30300))):
        with pytest.raises(ValueError):
            reader.budget(bad, prior, cfg, d)


def test_class_mapping_and_no_release():
    policy = reader.design()
    a = policy["classification"]
    assert [a["canonical"][i] for i in a["card_to_canonical"]] == ["axion", "cdm", "no_sub"]
    assert not a["authorized_data"] and not a["eligible_weights"]
    source = (reader.ROOT/a["document"]).read_text()
    for rev in [a["upstream"], a["dlens"], *a["cards"].values()]:
        assert len(rev) == 40 and rev in source
    assert policy["localization"]["paper_workspace"] in (
        reader.ROOT/"docs/research/P6_D474_evidence.md").read_text()
