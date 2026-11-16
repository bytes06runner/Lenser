#!/usr/bin/env python3
"""P2 source check: are the DeepLense data and simulator what their READMEs say?

Usage (needs network and the `sim` extra for astropy):
  python scripts/p2_source_check.py configs/p2_source_check.yaml results/p2/source_check.json

It records, in one results file (with provenance):
  1. links:        HTTP status of every documented dataset download link;
  2. deeplensesim: SHA-256 of each listed DeepLenseSim file at the pinned commit, and for
                   each named code pattern whether it is present and on which lines;
  3. licenses:     SPDX licence id of each listed GitHub repository;
  4. einstein_radius: main-halo Einstein radius computed (a) the way DeepLenseSim does it
                   and (b) with the textbook angular-diameter distances;
  5. subhalo_mass_function: seeded draws from DeepLenseSim's inverse-CDF sampler with the
                   slope in its code and the slope in its docstring.

Nothing is downloaded except the small text files listed in the config. Upstream
repositories are only read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import yaml

from lenser import provenance
from lenser.results_io import write_results

USER_AGENT = "lenser-p2-source-check (research reproducibility script)"
ARCSEC_PER_RAD = 180.0 / math.pi * 3600.0


# ---------------------------------------------------------------- network helpers

def _open(url: str, timeout: float = 30.0):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout)


def http_status(url: str, retries: int = 2) -> dict:
    """Final HTTP status of a GET (redirects followed). Network failures are recorded, not raised."""
    last_err = ""
    for attempt in range(retries + 1):
        try:
            with _open(url) as resp:
                return {"status": resp.status, "final_url": resp.geturl(), "error": None}
        except urllib.error.HTTPError as e:
            return {"status": e.code, "final_url": e.geturl() or url, "error": None}
        except (urllib.error.URLError, TimeoutError, OSError) as e:  # pragma: no cover - network
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(2 * (attempt + 1))
    return {"status": None, "final_url": url, "error": last_err}


def fetch_text(url: str) -> bytes:
    with _open(url) as resp:
        return resp.read()


# ---------------------------------------------------------------- pure helpers (tested offline)

def find_pattern(text: str, regex: str) -> list[int]:
    """1-based line numbers where `regex` matches (multiline mode)."""
    lines = []
    for m in re.finditer(regex, text, flags=re.M):
        lines.append(text.count("\n", 0, m.start()) + 1)
    return lines


def count_list_items(text: str, regex: str) -> int | None:
    """Number of comma-separated items captured by group 1 of `regex` (None if no match)."""
    m = re.search(regex, text, flags=re.M)
    if not m:
        return None
    return len([x for x in m.group(1).split(",") if x.strip()])


def theta_e_point_mass(mass_kg: float, d_l: float, d_s: float, d_ls: float) -> float:
    """Einstein radius in arcsec of a point mass: theta_E = sqrt(4 G M / c^2 * D_LS / (D_L D_S)).

    Distances in metres. The formula is only physical with angular-diameter distances.
    """
    G = 6.67430e-11
    c = 299792458.0
    return math.sqrt(4.0 * G * mass_kg / c**2 * d_ls / (d_l * d_s)) * ARCSEC_PER_RAD


def sample_power_law(rng: np.random.Generator, n: int, m_min: float, m_max: float, beta: float) -> np.ndarray:
    """DeepLenseSim's inverse-CDF sampler (lens.py draw_old_cdm_sub_masses), seeded.

    Draws masses with dN/dm proportional to m**beta between m_min and m_max (beta != -1).
    """
    u = rng.uniform(0.0, 1.0, size=n)
    lo, hi = m_min ** (beta + 1.0), m_max ** (beta + 1.0)
    return (lo + (hi - lo) * u) ** (1.0 / (beta + 1.0))


def mass_function_summary(masses: np.ndarray, thresholds: list[float]) -> dict:
    return {
        "median_msun": float(np.median(masses)),
        "mean_msun": float(np.mean(masses)),
        "fraction_above": {f"{t:.0e}": float(np.mean(masses > t)) for t in thresholds},
    }


# ---------------------------------------------------------------- sections

def check_links(links: list[dict]) -> list[dict]:
    out = []
    for item in links:
        res = http_status(item["url"])
        out.append({**item, **res})
        time.sleep(1.0)
    return out


def check_deeplensesim(cfg: dict) -> dict:
    repo, commit = cfg["repo"], cfg["commit"]
    texts: dict[str, str] = {}
    files = {}
    for rel in cfg["files"]:
        raw = fetch_text(f"https://raw.githubusercontent.com/{repo}/{commit}/{rel}")
        texts[rel] = raw.decode("utf-8", errors="replace")
        files[rel] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    patterns = {}
    for name, (rel, regex) in cfg["patterns"].items():
        lines = find_pattern(texts[rel], regex)
        patterns[name] = {"file": rel, "regex": regex, "found": bool(lines), "lines": lines}
    cl = cfg["count_list_items"]
    return {
        "repo": repo,
        "commit": commit,
        "files": files,
        "patterns": patterns,
        "hand_picked_galaxy_count": count_list_items(texts[cl["file"]], cl["regex"]),
    }


def check_licenses(repos: list[str]) -> dict:
    out = {}
    for repo in repos:
        try:
            meta = json.loads(fetch_text(f"https://api.github.com/repos/{repo}"))
            lic = meta.get("license") or {}
            out[repo] = {"spdx_id": lic.get("spdx_id"), "default_branch": meta.get("default_branch")}
        except urllib.error.HTTPError as e:  # pragma: no cover - network
            out[repo] = {"spdx_id": None, "error": f"HTTP {e.code}"}
        time.sleep(1.0)
    return out


def check_einstein_radius(cfg: dict) -> dict:
    from astropy import constants as const
    from astropy import units as u
    from astropy.cosmology import FlatLambdaCDM

    cfg = {k: float(v) for k, v in cfg.items()}  # YAML 1.1 reads "1.0e12" as a string
    cosmo = FlatLambdaCDM(H0=cfg["H0"], Om0=cfg["Om0"], Ob0=cfg["Ob0"])
    zl, zs = cfg["z_lens"], cfg["z_source"]
    m_kg = (cfg["mass_msun"] * const.M_sun).to(u.kg).value
    # (a) DeepLenseSim lens.py mass_to_radius: luminosity distances and D_LS = D_S - D_L
    dl_lum = cosmo.luminosity_distance(zl).to(u.m).value
    ds_lum = cosmo.luminosity_distance(zs).to(u.m).value
    theta_dls = theta_e_point_mass(m_kg, dl_lum, ds_lum, ds_lum - dl_lum)
    # (b) textbook: angular-diameter distances, D_LS from the lens to the source
    dl = cosmo.angular_diameter_distance(zl).to(u.m).value
    ds = cosmo.angular_diameter_distance(zs).to(u.m).value
    from lenser.sim.deeplense_like import angular_diameter_distance_between

    dls = angular_diameter_distance_between(cosmo, zl, zs).to(u.m).value
    theta_ad = theta_e_point_mass(m_kg, dl, ds, dls)
    return {
        "theta_E_deeplensesim_arcsec": theta_dls,
        "theta_E_angular_diameter_arcsec": theta_ad,
        "ratio_deeplensesim_over_textbook": theta_dls / theta_ad,
    }


def check_mass_function(cfg: dict) -> dict:
    out = {}
    lo, hi = float(cfg["m_min"]), float(cfg["m_max"])
    thresholds = [float(t) for t in cfg["thresholds_msun"]]
    for label in ("slope_code", "slope_docstring"):
        rng = np.random.default_rng(int(cfg["seed"]))
        beta = float(cfg[label])
        m = sample_power_law(rng, int(cfg["n_draws"]), lo, hi, beta)
        out[label] = {"beta": beta, **mass_function_summary(m, thresholds)}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten (new dated config + new results file)")
    config = yaml.safe_load(Path(args.config).read_text())

    results = {
        "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "links": check_links(config["links"]),
        "deeplensesim": check_deeplensesim(config["deeplensesim"]),
        "licenses": check_licenses(config["licenses"]["github_repos"]),
        "einstein_radius": check_einstein_radius(config["einstein_radius"]),
        "subhalo_mass_function": check_mass_function(config["subhalo_mass_function"]),
    }
    dls = config["deeplensesim"]
    prov = provenance.collect(
        seed=int(config["subhalo_mass_function"]["seed"]),
        config=config,
        dataset_version=f"{dls['repo']}@{dls['commit']}",
        entry_point=__file__,
        packages=(*provenance.DEFAULT_PACKAGES, "astropy"),
    )
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    alive = sum(1 for x in results["links"] if x["status"] == 200)
    found = sum(1 for p in results["deeplensesim"]["patterns"].values() if p["found"])
    print(f"p2_source_check: {alive}/{len(results['links'])} links return 200; "
          f"{found}/{len(results['deeplensesim']['patterns'])} code patterns found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
