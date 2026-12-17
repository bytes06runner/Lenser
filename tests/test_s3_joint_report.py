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
