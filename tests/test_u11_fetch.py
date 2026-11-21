"""scripts/u11_fetch_zenodo.py (D-098): resumable download and checksum verification, with no network."""

import hashlib
import io

import pytest

from conftest import load_module

fz = load_module("scripts/u11_fetch_zenodo.py", "u11_fetch_zenodo")


class _Resp(io.BytesIO):
    def __init__(self, data, status=200):
        super().__init__(data)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_download_resumes_and_verifies_size(tmp_path, monkeypatch):
    data = bytes(range(256)) * 10
    part = tmp_path / "x.bin.part"
    part.write_bytes(data[:1000])
    seen = {}

    def fake_get(url, headers=None):
        seen["h"] = headers
        start = int(headers["Range"].split("=")[1].rstrip("-")) if headers else 0
        return _Resp(data[start:], 206 if headers else 200)

    monkeypatch.setattr(fz, "_get", fake_get)
    fz.download("u", tmp_path / "x.bin", len(data), log=lambda *_: None)
    assert seen["h"] == {"Range": "bytes=1000-"} and (tmp_path / "x.bin").read_bytes() == data
    md5, sha = fz.file_hashes(tmp_path / "x.bin")
    assert md5 == hashlib.md5(data).hexdigest() and sha == hashlib.sha256(data).hexdigest()
    monkeypatch.setattr(fz, "_get", lambda url, headers=None: _Resp(data[:10]))
    with pytest.raises(SystemExit, match="bytes"):
        fz.download("u", tmp_path / "y.bin", len(data), log=lambda *_: None)


def test_run_refuses_a_wrong_checksum_and_a_new_record_version(tmp_path, monkeypatch):
    import json

    body = b"hello"
    rec = {"doi": "d", "metadata": {"version": "0.0.3", "title": "t", "license": {"id": "cc-by-4.0"}},
           "files": [{"key": "a.csv", "size": len(body), "checksum": "md5:" + hashlib.md5(body).hexdigest(),
                      "links": {"self": "file"}}]}

    def fake_get(url, headers=None):
        return _Resp(json.dumps(rec).encode()) if "api/records" in url else _Resp(body)

    monkeypatch.setattr(fz, "_get", fake_get)
    cfg = {"record_id": 1, "expected_version": "0.0.3", "dest": "d", "files": ["a.csv"]}
    out = fz.run(cfg, tmp_path, log=lambda *_: None)
    assert out["files"]["a.csv"]["md5"] == hashlib.md5(body).hexdigest() and out["license"] == "cc-by-4.0"
    rec["files"][0]["checksum"] = "md5:" + "0" * 32
    (tmp_path / "d" / "a.csv").unlink()
    with pytest.raises(SystemExit, match="MD5"):
        fz.run(cfg, tmp_path, log=lambda *_: None)
    rec["metadata"]["version"] = "0.0.4"
    with pytest.raises(SystemExit, match="version"):
        fz.run(cfg, tmp_path, log=lambda *_: None)


fh = load_module("scripts/u11_fetch_hst.py", "u11_fetch_hst")


def test_vizier_tsv_parser_and_refusal_of_a_non_table():
    text = "#c\n\nName\tbSIE\n \tarcsec\n----------\t-----\nJ0008-0004\t 1.16\nJ0029-0055\t 0.96\n"
    assert fh.parse_tsv(text) == [{"Name": "J0008-0004", "bSIE": "1.16"}, {"Name": "J0029-0055", "bSIE": "0.96"}]
    with pytest.raises(ValueError):
        fh.parse_tsv("Content-Type: application/x-votable+xml\nDocumentRef: VOTx1\n")


def test_zip_members_are_hashed_without_extracting(tmp_path):
    import zipfile

    z = tmp_path / "a.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("x_acs_wfc_f814w.fits", b"abc")
    m = fh.members(z)
    assert m == [{"name": "x_acs_wfc_f814w.fits", "size": 3, "sha256": hashlib.sha256(b"abc").hexdigest()}]
    assert list(tmp_path.iterdir()) == [z]
