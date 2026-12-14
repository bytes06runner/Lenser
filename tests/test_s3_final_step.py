import pytest

torch = pytest.importorskip("torch")
from scripts import s3_final_step as final


def test_final_requires_matching_history_and_preserves_selection(tmp_path, monkeypatch):
    monkeypatch.setattr(final.E.T, "FiLMResNet18", lambda pretrained: torch.nn.Linear(2, 3))
    model = torch.nn.Linear(2, 3)
    selected = final.E.train.sha_state(model)
    folder = tmp_path / "checkpoint.pt"
    hist = [{"group_brier": {2: 0.2}, "dro_weights": [1 / 27] * 27}]
    data = dict(state=dict(step=6, history=hist, best={"step": 2}, best_state=model.state_dict()),
                model=torch.nn.Linear(2, 3).state_dict(), fingerprint={"arm": "test"})
    torch.save(data, folder)
    record = dict(fingerprint=data["fingerprint"], steps=6, history=final.json.loads(final.json.dumps(hist)),
                  best_step=2, model_sha256=selected)
    _, result = final.checkpoint(folder, {"results": record})
    assert result["selected"] == selected and result["final_state"] != selected
    assert result["clean_weight"] == pytest.approx(3 / 27)
    with pytest.raises(ValueError, match="schedule"):
        final.checkpoint(folder, {"results": dict(record, steps=5)})
    with pytest.raises(ValueError, match="digest"):
        final.checkpoint(folder, {"results": dict(record, model_sha256="wrong")})
