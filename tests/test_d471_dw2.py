"""Offline tests only. No driver, service access, model or numerical experiment."""
import json
from types import SimpleNamespace

import pytest
import yaml

from lenser.d471_dw import screen
from scripts import s3_d471_dw2_pack as pack, s3_d471_dw2_supervise as monitor


def test_reservations_and_decision():
    cfg = yaml.safe_load((pack.ROOT/pack.CONFIG).read_text())
    gpu, cpu = pack.budget(cfg)
    assert (gpu, cpu) == (10800, 32400)
    ns, rem = divmod((gpu-3600)*10**9*cfg["calls"], 2*cfg["reverse_passes"])
    assert rem == 0
    assert screen(cfg, ns-1) == "BELOW_CEILING"
    assert screen(cfg, ns) == "REJECT_SCHEDULE"
    for k, v in (("training_wall_s",4500), ("training",True), ("registration",pack.first.TAG),
                 ("retries",1), ("timeout_seconds",901), ("queue_seconds",301), ("science",True),
                 ("image","changed"), ("seed",1), ("atol",0.1)):
        with pytest.raises(ValueError):
            pack.budget({**cfg, k:v})


def test_private_projection():
    cfg = yaml.safe_load((pack.ROOT/pack.CONFIG).read_text())
    meta = json.loads((pack.ROOT/pack.JOB/"kernel-metadata.json").read_text())
    assert pack.metadata(meta, cfg)["id"] != pack.first.SLUG
    for k,v in (("id",pack.first.SLUG), ("is_private",False), ("model_sources",["model"]),
                ("dataset_sources",["a"]), ("kernel_sources",["b"])):
        with pytest.raises(ValueError):
            pack.metadata({**meta,k:v}, cfg)
    assert set(pack.FILES) == (set(pack.first.FILES)-{pack.first.CONFIG}) | {pack.CONFIG}
    projected = pack.blob(pack.PARENT, pack.first.RUNNER)
    assert pack.CONFIG.encode() in projected and pack.first.CONFIG.encode() not in projected
    assert projected.index(b"cuCtxGetCurrent") < projected.index(b"cuModuleLoadData")
    assert projected.index(b"context_buffer =") < projected.index(b"kernel = load_driver(")
    with pytest.raises(ValueError):
        pack.blob(pack.PARENT,"anything-else")


@pytest.mark.parametrize("sequence", [
    ["QUEUED"]*12 + ["CANCEL_REQUESTED","CANCEL_ACKNOWLEDGED"],
    ["QUEUED"]*12 + ["RUNNING"]*64 + ["COMPLETE"],
    ["RUNNING","COMPLETE"],
])
def test_one_shot_supervision(monkeypatch, tmp_path, sequence):
    clock = [0]
    def sleep(seconds):
        clock[0] += seconds
    ticks = SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[0], sleep=sleep)
    pending = iter(sequence)
    launches = []

    def command(args, limit):
        if args[0] == "push":
            launches.append(args)
            return "Kernel version 1 successfully pushed"
        assert args == ["status",pack.SLUG+"/1"]
        return "KernelWorkerStatus."+next(pending)

    monkeypatch.setattr(monitor, "time", ticks)
    monkeypatch.setattr(monitor, "command", command)
    monkeypatch.setattr(monitor, "OPS", tmp_path)
    monkeypatch.setattr(monitor, "sys", SimpleNamespace(argv=["test","--active-events-verified"]))
    monkeypatch.setattr(pack, "build", lambda path: dict(issued=0, metadata=dict(id=pack.SLUG)))
    monitor.main()
    with pytest.raises(FileExistsError):
        monitor.main()
    assert len(launches) == 1 and launches[0][-4:] == ["-t","900","--accelerator","NvidiaTeslaT4"]
    log = [json.loads(s) for s in (tmp_path/"events.jsonl").read_text().splitlines()]
    assert log[-1]["event"] == sequence[-1]
    alerts = [(e["time"], e["event"]) for e in log if "ACTIVE_EVENTS" in e["event"]]
    expected = [(100,"CANCEL_IN_ACTIVE_EVENTS")] if sequence[0] == "QUEUED" else []
    if len(sequence)>75:
        expected.append((750,"RUNTIME_CANCEL_IN_ACTIVE_EVENTS"))
    assert alerts == expected
