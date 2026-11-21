"""scripts/p4_sealed_copies.py (D-084): a copy is accepted only if every committed seal file matches."""

import json

from conftest import load_module

mod = load_module("scripts/p4_sealed_copies.py", "p4_sealed_copies")


def _seal(folder, files):
    from lenser.hashing import file_sha256

    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)
    seal = {"set_name": folder.name, "files": {n: file_sha256(folder / n) for n in files}}
    (folder / "SEAL.json").write_text(json.dumps(seal))
    return seal


def test_verify_and_install(tmp_path):
    repo = tmp_path / "repo"
    committed = _seal(repo / "data/sealed/L__R0", {"images_cdm_000000.npy": b"abc", "block_cdm_000000.json": b"{}"})
    for f in committed["files"]:                       # the repo holds only SEAL.json, as in git
        (repo / "data/sealed/L__R0" / f).unlink()
    good = tmp_path / "dl/out/sealed/L__R0"
    _seal(good, {"images_cdm_000000.npy": b"abc", "block_cdm_000000.json": b"{}"})
    bad = tmp_path / "dl2/sealed/L__R0"
    _seal(bad, {"images_cdm_000000.npy": b"abX", "block_cdm_000000.json": b"{}"})
    ladder = {"name": "L", "rungs": {"R0": {}}}
    import lenser.ladder as L

    orig = L.set_name
    L.set_name = lambda lad, r: f"{lad['name']}__{r}"
    try:
        res = mod.run(ladder, repo, [tmp_path / "dl", tmp_path / "dl2"], install=True)
    finally:
        L.set_name = orig
    r = res["rungs"]["R0"]
    assert [c["ok"] for c in r["copies_checked"]] == [True, False]
    assert r["local_complete_and_verified"] and res["all_local_verified"]
    assert (repo / "data/sealed/L__R0/images_cdm_000000.npy").read_bytes() == b"abc"
