from scripts import s3_evidence as E


def test_public_evidence_tables_replay():
    path = E.ROOT/'docs/generated/P6_bending.md'
    assert E.report() == path.read_text()
