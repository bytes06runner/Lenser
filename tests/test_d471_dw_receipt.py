"""Read the closed operational receipt only. No submissions, tensors or device access."""
from copy import deepcopy

import pytest

from scripts import s3_d471_dw_report as record


def history():
    events = ["SUBMIT","VERSION_1","QUEUED",record.ALERT,"QUEUED",record.REQUEST,record.ACK]
    return [{"event":event,"elapsed_us":time*10**6}
            for time,event in zip([1,3,6,100,160,197,214],events,strict=True)]


def test_cancellation_is_a_distinct_terminal_status():
    assert record.check_history(history())[record.ACK] == 214
    for field,value in (("event","RUNNING"),("event","COMPLETE"),("elapsed_us",300_000_000)):
        h=history()
        h[-1][field]=value
        with pytest.raises(ValueError):
            record.check_history(h)


@pytest.mark.parametrize("index,field,value",[(1,"event","VERSION_2"),(2,"event","RUNNING"),
        (4,"event","ERROR"),(4,"event","RUNNING"),(5,"elapsed_us",200_000_001),(6,"elapsed_us",1)])
def test_ambiguous_and_late_histories_fail(index,field,value):
    h=history()
    h[index][field]=value
    with pytest.raises(ValueError):
        record.check_history(h)


def test_unmeasured_means_no_cost_decision():
    if not record.OUT.exists():
        pytest.skip("operational receipt not archived yet")
    r = record.results_io.read_results(record.OUT)["results"]
    record.check(r)
    for key,bad in (("wall_ns",0),("output_files",["dw.json"]),("measured",True),
                    ("decision","REJECT_SCHEDULE"),("returned","f"*64),("version",2)):
        altered=deepcopy(r)
        altered[key]=bad
        with pytest.raises(ValueError):
            record.check(altered)
