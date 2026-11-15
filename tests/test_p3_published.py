"""Offline tests for scripts/p3_published_baselines.py."""

from conftest import load_module

pb = load_module("scripts/p3_published_baselines.py", "p3_published_baselines")

DA = """### Equivariant Network model
- Supervised training on source inferring on **source**: accuracy = 97.09; AUROC = 0.996.
- Supervised training on source inferring on **target**: accuracy = 67.53; AUROC = 0.856.
### ResNet-18
- Supervised training on source inferring on **source**: accuracy = 96.84; AUROC = 0.996.
"""

TR = """## __Self-Supervised Learning__
### __[DINO](https://x)__
  | Model II   | 0.9 |  0.9938  | 0.4250 | 0.5616 |
## __Supervised Learning__
### __[CvT](https://y)__
  | Model I   |  91.54  | 0.9714  | 0.9657 | 0.9991 |
  | Model II  | 99.41  | 0.9987  | 0.9990 | 1.0000 |
### __[LeViT](https://z)__
  | Model I   | 91.64   |  0.9720 | 0.8612 | 0.9997 |
"""


def test_parse_da_lines_with_headings():
    rows = pb.parse_da(DA)
    assert [(r["model"], r["tested_on"], r["accuracy_percent"]) for r in rows] == [
        ("Equivariant Network model", "source", 97.09), ("Equivariant Network model", "target", 67.53),
        ("ResNet-18", "source", 96.84)]


def test_parse_transformers_skips_self_supervised_and_summarises():
    rows = pb.parse_transformers(TR)
    assert [(r["model"], r["dataset"]) for r in rows] == [("CvT", "Model I"), ("CvT", "Model II"), ("LeViT", "Model I")]
    s = pb.summarise(rows, "Model I")
    assert s == {"n": 2, "min": 91.54, "median": (91.54 + 91.64) / 2, "max": 91.64}
