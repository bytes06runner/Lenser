"""Verify public records without a simulator, telescope images or private weights."""
from scripts import s3_joint_report as report


def test_joint_report_replays():
    assert report.report() == (report.ROOT/'docs/generated/P6_joint.md').read_text()


def test_archive_overlap_and_locked_search():
    (trial, cfg), (transfer, tc), (stress, sc) = report.replay()
    for key in ('source','macro','images'):
        def values(run):
            return {x for view in run['truth'] for g in view for x in (g[key] if key=='images' else [g[key]])}
        a,b,c = map(values,(trial,transfer,stress))
        assert not (a & b or a & c or b & c)
    for key in ('scan','scale_split','localization','masses','components','ftol','scale_arcsec'):
        assert cfg[key]==tc[key]==sc[key]
    for v in trial['negatives']:
        assert len(v)==len(trial['negatives'][0])
    assert report.sensitivity(trial,cfg['localization']).shape==(len(trial['negatives'][0]),3)


def test_shift_geometry():
    from scripts.s3_joint_signal import diagnostic
    import numpy as np
    import pytest
    x,y,z = np.eye(3)
    r = diagnostic(3*x+4*y,2*y+z,5*x+3*z,x[:,None])
    assert r['raw']==5 and r['projected']==4
    assert r['alignment']==pytest.approx(2/np.sqrt(5))
    assert r['mismatch']==pytest.approx(3/np.sqrt(5))
    with pytest.raises(ValueError,match='degenerate'):
        diagnostic(x,y,z,x[:,None])


def test_joint_signal_replay():
    from scripts.s3_evidence import load
    from scripts.s3_joint_signal import report as render
    assert render(load('joint_signal')[0])==(report.ROOT/'docs/generated/P6_joint_signal.md').read_text()
