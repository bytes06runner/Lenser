"""Bound the printed closure to the archived scalar calculation."""
import pytest

from scripts import s3_d471_close as c


def test_read_only_closure(capsys):
    c.report()
    report = capsys.readouterr().out
    assert report == (c.ROOT/"docs/generated/P6_D471_close.md").read_text()
    r = c.results_io.read_results(c.OUT)["results"]
    assert f"each {2*r['design']['nodes']*r['design']['train']:,} before masking" in report
    with pytest.raises(ValueError, match="already archived"):
        c.save()
