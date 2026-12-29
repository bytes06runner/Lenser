"""Separate static D-267 provenance check. Never run inside a pilot runner."""
import hashlib
import json

import yaml

from scripts import s3_d471_design as plan


def test_existing_guarded_contract():
    spec = yaml.safe_load(plan.PLAN.read_text())
    b = spec['baseline']
    record = 'results/p6/s3_arc_scale_v1_01.json'
    assert b['config_record'] == record
    path = plan.PLAN.parents[1]/record
    with path.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == b['config_record_sha256']
    # Decode only the leading provenance object. No historical map enters the design.
    decoder = json.JSONDecoder()
    with path.open(encoding='utf-8') as stream:
        header = stream.read(16384).split('"provenance":', 1)[1].lstrip()
    p, _ = decoder.raw_decode(header)
    assert not p['git_dirty'] and p['git_commit'] == b['commit']
    inherited = p['config']
    cfg = inherited['config']
    assert set(b['source_fit']) == {
        'nodes', 'spacing', 'smooth_width', 'initial_steps', 'refine_steps'
    }
    assert set(b['solver']) == {
        'amplitude_bound', 'components', 'ftol', 'max_strength', 'min_peak',
        'position_bound', 'scale_arcsec', 'shortlist', 'tol'
    }
    for key, value in (b['source_fit'] | b['solver']).items():
        assert value == cfg[key]
    assert b['max_nfev'] == cfg['max_nfev']
    assert b['mass_fraction'] == inherited['fraction']
    assert b['subdivision'] == inherited['settings']['subdivide']
    assert cfg['scan'] == dict(**b['scan_extras'], radii=b['radii_arcsec'], angles=b['angles'],
                               mass=b['parent_msun'], concentration=b['concentration'],
                               truncation=b['truncation_rs'])
    assert spec['physics']['M200c_before_truncation_msun'] == b['parent_msun']*b['mass_fraction']
    assert cfg['localization'] == spec['decision']['tolerance_arcsec']
