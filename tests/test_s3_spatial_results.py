"""Integrity checks for the fixed D-179 to D-181 development records."""
from pathlib import Path

from lenser.hashing import file_sha256
from lenser.results_io import read_results

ROOT = Path(__file__).resolve().parents[1] / 'results'


def test_score_rule_retention_and_discrimination_verdicts():
    gpu = ROOT / 'kaggle/p6_s3_spatial/v1/spatial.json'
    review = ROOT / 'p6/s3_spatial_review_v1.json'
    rules = read_results(ROOT / 'p6/s3_score_rules_v1.json')
    ref = read_results(review)
    assert all(not r['provenance']['git_dirty'] for r in (read_results(gpu), ref, rules))
    assert file_sha256(gpu) == ref['results']['record']
    assert file_sha256(review) == rules['results']['parent']
    r = rules['results']
    for part in ('fit_ids', 'held_ids'):
        assert r[part] == ref['results'][part]
    assert set(r['fit_ids']).isdisjoint(r['held_ids'])
    tolerance = rules['provenance']['config']['clean_accuracy_tolerance']
    clean = r['groups']['clean']['scores']
    retained = {arm for arm, metrics in clean.items()
                if metrics['accuracy'] >= clean['original']['accuracy'] - tolerance}
    assert retained == {'original', 'scaled', 'dirichlet'}
    hard = r['groups']['shifted_varied']
    assert hard['scores']['original'] == ref['results']['groups']['shifted_varied']['scores']['original']
    assert hard['paired']['boosted_minus_original']['any_auc']['ci95'][0] <= 0
    assert hard['scores']['dirichlet']['brier'] > r['uniform_brier']
    for contrast in ref['results']['groups']['shifted_varied']['paired'].values():
        assert contrast['any_auc']['ci95'][1] < 0
