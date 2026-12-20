"""D-344. Replay P3 ResNets on internal validation images only."""
import argparse
import io
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import data, metrics, models, provenance, train
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

RUNS = {
    "original": "p3_baselines_kaggle/20261115-2133_18ba9ca/p3_baselines_kaggle_v1",
    "revised": "p3_baselines_kaggle_v2/20261116-0312_e98efc9/p3_baselines_kaggle_v2",
}


def source(recipe):
    return ROOT / "results/kaggle" / RUNS[recipe] / "results.json"


def result_path(recipe):
    return ROOT / f"results/p6/p3_resnet_views_{recipe}_v1.json"


def validation(cfg, recorded):
    from hashlib import sha256
    manifest = ROOT / cfg["manifest"]
    if file_sha256(manifest) != recorded["manifest_sha256"]:
        raise ValueError("changed manifest")
    base = ROOT / cfg["search_roots"][-1] / "dataset"
    hashes = {}
    for line in manifest.read_text().splitlines():
        digest, _, name = line.split(None, 2)
        if name.startswith("train/"):
            hashes[name] = digest
    paths, labels = [], []
    for folder, label in data.KAGGLE_CLASS_FOLDERS.items():
        files = sorted((base / "train" / folder).glob("*.npy"))
        paths.extend(p.relative_to(base).as_posix() for p in files)
        labels.extend([label] * len(files))
    if data.digest(paths) != recorded["file_list_digest"]["train+val"] or set(paths) != set(hashes):
        raise ValueError("file list changed")
    y = np.asarray(labels)
    _, val = data.stratified_split(y, cfg["val_fraction"], cfg["split_seed"])
    images = []
    for i in val:
        raw = (base / paths[i]).read_bytes()
        if sha256(raw).hexdigest() != hashes[paths[i]]:
            raise ValueError("changed image")
        images.append(data.minmax(np.load(io.BytesIO(raw), allow_pickle=False).squeeze()).astype(np.float16))
    return np.stack(images), y[val], data.digest([paths[i] for i in val])


def views(x):
    for mirror in (False, True):
        for k in range(4):
            a = np.rot90(x, k, axes=(-2, -1))
            yield np.flip(a, axis=-1) if mirror else a


def compare(a, b, y):
    original = a.argmax(1) == y
    revised = b.argmax(1) == y
    return dict(corrected=int((~original & revised).sum()), spoiled=int((original & ~revised).sum()),
                original=metrics.summary(a, y), averaged=metrics.summary(b, y))


def run(recipe):
    import torch

    out = result_path(recipe)
    if out.exists():
        raise FileExistsError(out)
    path = source(recipe)
    doc = read_results(path)
    cfg = doc["provenance"]["config"]
    if doc["provenance"]["git_dirty"] or cfg["name"] != path.parent.name:
        raise ValueError("invalid training provenance")
    recorded = doc["results"]["data"]
    stamp = provenance.code_fingerprint(ROOT)
    config = dict(source=file_sha256(path), fingerprint=stamp, transforms="D4 mean probability",
                  device="mps", seeds=cfg["seeds"], split="original internal validation")
    prov = provenance.collect(seed=cfg["kaggle_copy"]["split_seed"], config=config,
                              dataset_version=recorded["dataset_version"], entry_point=__file__, repo_root=ROOT)
    if prov["git_dirty"]:
        raise ValueError("dirty code")
    device = torch.device(config["device"])
    x, y, order = validation(cfg["kaggle_copy"], recorded)
    members, results = [], []
    for seed in cfg["seeds"]:
        chunk, = (c for c in doc["results"]["chunks"] if c["model"] == "resnet18" and c["seed"] == seed)
        files = {}
        for name, row in chunk["files"].items():
            p = ROOT / "models/p3" / cfg["name"] / row["path"]
            if file_sha256(p) != row["sha256"]:
                raise ValueError("changed model or logits")
            files[name] = p
        with np.load(files["logits"], allow_pickle=False) as z:
            np.testing.assert_array_equal(z["val_labels"], y)
            old = z["val_logits"]
        ckpt = torch.load(files["model"], weights_only=True, map_location="cpu")
        model = models.build_model(chunk["model"], pretrained=False)
        model.load_state_dict(ckpt["state_dict"])
        if models.state_sha256(model) != chunk["final_state_sha256"]:
            raise ValueError("wrong weights")
        model.to(device)
        probs = []
        for k, view in enumerate(views(x)):
            logits = train.predict_logits(model, view, ckpt["input_mean"], ckpt["input_std"], device,
                                          batch_size=chunk["train_config"]["batch_size"])
            if k == 0:
                diff = float(np.max(abs(logits-old)))
                flips = int((logits.argmax(1) != old.argmax(1)).sum())
                np.testing.assert_allclose(logits, old, rtol=1e-3, atol=1e-3)
            probs.append(metrics.softmax(logits))
        base, mean = probs[0], np.mean(probs, axis=0)
        results.append(dict(seed=seed, replay_max_logit_error=diff, replay_flips=flips, **compare(base, mean, y)))
        members.append([base, mean])
        print(recipe, seed, diff, flips, results[-1]["averaged"]["accuracy"], flush=True)
    a, b = np.mean(members, axis=0)
    if stamp != provenance.code_fingerprint(ROOT) or config["source"] != file_sha256(path):
        raise ValueError("changed code or archive")
    write_results(out, results=dict(order=order, members=results, ensemble=compare(a,b,y),
                                    labels=y.tolist(), probabilities=np.asarray(members).tolist()), provenance=prov)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe", choices=RUNS)
    run(parser.parse_args().recipe)
