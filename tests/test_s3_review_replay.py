from scripts import s3_review_replay as replay


def test_classification_from_public_records(capsys):
    replay.main()
    assert 'D-185' in capsys.readouterr().out
    for name in ('hst_readout', 'source_light'):
        r = replay.load(name)
        assert r['promising'] == (r['unconverged'] == 0 and all(r['screens'].values()))
        assert len(set(r['split_hashes'])) == 2


def test_review_budget_and_class_coverage():
    r = replay.load('hst_gate')
    m = r['development']['angular']['methods']
    assert m['raw']['fixed']['accepted'] == m['combined']['fixed']['accepted']
    assert not r['promising_for_replication']
    assert not r['screens']['coverage']
