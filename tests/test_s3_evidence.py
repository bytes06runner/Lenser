from scripts import s3_evidence as E


def test_public_evidence_tables_replay():
    path = E.ROOT/'docs/generated/P6_bending.md'
    assert E.report() == path.read_text()


def test_blind_scan_tables_replay():
    from scripts import s3_scan_evidence as scan
    assert scan.report() == (E.ROOT/'docs/generated/P6_scan.md').read_text()


def test_plot_denominators():
    from scripts import s3_profile_figure as fig
    n, gains, rates = fig.profile_values()
    assert n == sum(group[-1] for group in rates)
    assert len(gains) == 4
