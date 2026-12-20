"""Reconstruct exploratory D-344 scores from the two internal validation archives."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import p3_resnet_views as V


def read(recipe):
    doc = V.read_results(V.result_path(recipe))
    p = doc["provenance"]
    if p["git_dirty"] or p["config"]["source"] != V.file_sha256(V.source(recipe)):
        raise ValueError("changed training history")
    training = V.read_results(V.source(recipe))["results"]
    result = doc["results"]
    y = np.array(result["labels"])
    members = np.asarray(result["probabilities"])
    history = [chunk for chunk in training["chunks"] if chunk["model"] == "resnet18"]
    history.sort(key=lambda c: c["seed"])
    if [h["seed"] for h in history] != [m["seed"] for m in result["members"]]:
        raise ValueError("seed order changed")
    for x, row in zip(members, result["members"], strict=True):
        if any(row[k] != v for k,v in V.compare(*x,y).items()):
            raise ValueError("member metrics changed")
    if V.compare(*members.mean(0),y) != result["ensemble"]:
        raise ValueError("ensemble metrics changed")
    return result, history


def main():
    samples = {name: read(name) for name in V.RUNS}
    a, b = samples.values()
    if a[0]["order"] != b[0]["order"] or a[0]["labels"] != b[0]["labels"]:
        raise ValueError("different validation images")
    for u, v in zip(a[1], b[1], strict=True):
        if (u["seed"], u["init_state_sha256"]) != (v["seed"], v["init_state_sha256"]):
            raise ValueError("initialization mismatch")
    epoch = min(len(h["history"]) for _, hs in samples.values() for h in hs)
    print("# ResNet-18 on reused internal validation images\n")
    print("D-344 · [Original](../../results/p6/p3_resnet_views_original_v1.json) · "
          "[Revised](../../results/p6/p3_resnet_views_revised_v1.json) · "
          "[Method](../research/P6_arc_bank_error.md)\n")
    print("Previously used for checkpoint selection. The Kaggle test folder and the localization holdout "
          "were excluded. These scores cannot establish a win against a published test score.\n")
    print(f"Same starting weights by seed. Validation images per checkpoint {len(a[0]['labels'])}. "
          f"Maximum original-view logit deviation from the archived validation run "
          f"{max(row['replay_max_logit_error'] for r,_ in samples.values() for row in r['members']):.7f}. "
          f"Changed labels across checkpoints {sum(row['replay_flips'] for r,_ in samples.values() for row in r['members'])}.\n")
    print(f"Recipe | Epochs | Mean accuracy after epoch {epoch} | Mean selected accuracy | Mean selected NLL")
    print("---|---:|---:|---:|---:")
    for name,(result,hs) in samples.items():
        common = np.mean([h["history"][epoch-1]["val_accuracy"] for h in hs])
        print(name, len(hs[0]["history"]), f"{common:.2%}",
              f"{np.mean([h['val']['accuracy'] for h in hs]):.2%}",
              f"{np.mean([h['val']['nll'] for h in hs]):.5f}", sep=" | ")
    print("\nEqual-weight probability averages across orientations and, for ensemble rows, seeds. "
          "Corrected and spoiled compare all views with identity on the same images. Recall columns are percentages. "
          "ECE uses equal-width bins. Lower NLL and ECE are better.\n")
    print("Recipe | Seed | Views | Accuracy | NLL | ECE | No sub | Sphere | Vortex | Corrected | Spoiled")
    print("---|---|---|---:|---:|---:|---:|---:|---:|---:|---:")
    for name,(r,_) in samples.items():
        for m in [*r["members"], r["ensemble"]]:
            for key,label in (("original","identity"), ("averaged","all")):
                z = m[key]
                cm = np.array(z["confusion"])
                recall = cm.diagonal()/cm.sum(1)
                counts = [m["corrected"], m["spoiled"]] if key=="averaged" else ["—","—"]
                print(name, m.get("seed","ensemble"), label, f"{z['accuracy']:.2%}", f"{z['nll']:.5f}",
                      f"{z['ece_15_equal_width']:.5f}", *(f"{q:.2%}" for q in recall), *counts, sep=" | ")

    from lenser.stats import holm, mcnemar_exact
    pairs = []
    for name, (r,_) in samples.items():
        a, b = np.asarray(r["probabilities"]).mean(0)
        labels = np.asarray(r["labels"])
        paired = mcnemar_exact(a.argmax(1)==labels,b.argmax(1)==labels)
        if (paired["b"],paired["c"]) != (r["ensemble"]["spoiled"],r["ensemble"]["corrected"]):
            raise ValueError("paired counts")
        pairs.append((name,paired))
    adjusted = holm([m["p_value"] for _,m in pairs])
    print("\n## Paired accuracy check on the same validation examples\n")
    print("Exploratory exact two-sided McNemar comparison of identity versus all views. "
          "Holm adjusts across the recipes only. This does not account for checkpoint selection, "
          "earlier exploration or possible dependence between images. No external model is tested.\n")
    print("Recipe | Corrected | Spoiled | Raw p | Holm p")
    print("---|---:|---:|---:|---:")
    for (name,m),adj in zip(pairs,adjusted,strict=True):
        print(name,m["c"],m["b"],f"{m['p_value']:.6g}",f"{adj:.6g}",sep=" | ")


if __name__ == "__main__":
    main()
