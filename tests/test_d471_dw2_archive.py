"""Read the published cost evidence only. No job, new operands or simulations."""
from copy import deepcopy
from io import StringIO
from contextlib import redirect_stdout

import pytest

from scripts import s3_d471_dw2_report as receipt


def test_reproduce_cost_report():
    text = StringIO()
    with redirect_stdout(text):
        receipt.report()
    assert text.getvalue() == (receipt.ROOT/"docs/generated/P6_D471_dw2.md").read_text()


def test_archived_receipt_is_fail_closed():
    r = receipt.results_io.read_results(receipt.OUT)["results"]
    doc = receipt.results_io.read_results(receipt.DEVICE)
    raw = receipt.DEVICE.read_bytes()
    with pytest.raises(ValueError, match="closed receipt"):
        receipt.archive()
    for damage in (lambda x:x["confirmation"]["dw.json"].update(bytes=0),
                   lambda x:x["http"]["content_length"]["tree.ptx"].update(bytes=0),
                   lambda x:x["file_sha256"].pop(receipt.pack.first.RUNNER),
                   lambda x:x.update(returned="f"*64),
                   lambda x:x.update(issued=x["issued"]-10),
                   lambda x:x["metadata"].update(is_private=False)):
        copy = deepcopy(r)
        damage(copy)
        with pytest.raises(ValueError):
            receipt.check(copy, doc, raw)
    with pytest.raises(ValueError, match="output bytes"):
        receipt.check(r, doc, raw+b"\n")
