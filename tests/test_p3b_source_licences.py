"""Offline test for scripts/p3b_source_licences.py."""

from conftest import load_module

L = load_module("scripts/p3b_source_licences.py", "p3b_source_licences")


def test_summarise_reads_zenodo_fields():
    rec = {"doi": "10.5281/zenodo.1", "metadata": {"title": "T", "license": {"id": "cc-by-4.0"}, "publication_date": "2012-01-01",
           "creators": [{"name": "A"}]}, "files": [{"key": "a.tar.gz", "size": 10, "checksum": "md5:x"}]}
    s = L.summarise(rec)
    assert s["license"] == "cc-by-4.0" and s["files"][0]["key"] == "a.tar.gz" and s["creators"] == ["A"]
