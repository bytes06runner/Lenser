"""Produce the closed D-464 observation graph once, or verify its pinned inputs."""
from pathlib import Path
import subprocess
import sys

import shapely

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame_tap as T

S, F = T.S, T.S.F
LOCK = "516666be6625a3b39b979be0e4459b8f8e8754be"


def locked():
    for file in (S.CONFIG, Path(S.__file__), Path(T.__file__), ROOT/"docs/research/P6_D464_plan.md"):
        expected = subprocess.check_output(["git", "show", LOCK+":"+str(file.relative_to(ROOT))], cwd=ROOT)
        if expected != file.read_bytes():
            raise ValueError("changed frame or selection")
    return S.yaml.safe_load(S.CONFIG.read_text())


def calculate():
    cfg = locked()
    if shapely.__version__ != "2.1.2":
        raise ValueError("use the recorded polygon library")
    masks, roots, targets = S.sky_masks(cfg)
    tables, receipts = T.inventory(cfg)
    prior, _ = S.old.P.verified(S.old.OUT, S.old.ARCHIVE)
    design = dict(lock=LOCK, frame=cfg, receipts=receipts, parent=S.old.ARCHIVE,
                  parent_digest=F.digest(S.old.OUT), previous=prior["previous"],
                  additional=prior["extra_sha256"], cluster=F.digest(S.old.MACS),
                  geos=shapely.geos_version_string)
    metrics, catalog = {}, {}
    for key in ("hst","muse"):
        catalog[key], metrics[key] = S.select(tables[key], key, cfg, masks, roots)
        print(key,metrics[key],flush=True)
    edges,tiny = S.intersect(catalog["hst"],catalog["muse"],cfg["projection_floor_arcsec2"])
    counts = S.graph(edges)
    print(counts,flush=True)
    return design, dict(screen=metrics, intersections=edges, graph=counts, subfloor=tiny,
                        design=targets)


def archive():
    if S.OUT.exists():
        raise FileExistsError(S.OUT)
    before = F.code_fingerprint(ROOT)
    config, data = calculate()
    base, _ = S.old.P.verified(F.OUT, S.old.P.PIN)
    prov = F.collect(seed=base["seed"], config=config, entry_point=__file__,
                     dataset_version="CADC-HST-ESO-ObsCore/"+F.digest(S.CONFIG),
                     packages=(*S.old.DEFAULT_PACKAGES, "astropy","shapely"), repo_root=ROOT)
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("unclean calculation")
    F.write_results(S.OUT, results=data, provenance=prov)


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        archive()
    elif sys.argv[1:] == ["--verify-cache"]:
        saved = F.read_results(S.OUT)
        if (saved["provenance"]["config"],saved["results"]) != calculate():
            raise ValueError("archive disagreement")
        print("Exact local reconstruction verified.")
    else:
        raise SystemExit("Use --archive or --verify-cache")
