"""Matched HST-like development scenes. No gate or model receives this truth record."""
import hashlib
import json
from dataclasses import replace

import numpy as np
from astropy.cosmology import FlatLambdaCDM
from lenstronomy.Cosmo.lens_cosmo import LensCosmo
from lenstronomy.Util.param_util import ellipticity2phi_q

from lenser.sim import deeplense_like as dl


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def setup(cfg):
    base = replace(dl.PRESETS[cfg['base']], **cfg['changes'])
    s, record = dl.instrument_rung_settings(cfg['instrument'], base, source_magnitude=cfg['source_magnitude'])
    if (s.double_poisson or s.pyhalo_los_normalization or s.source_model != 'sersic'
            or s.einstein_radius_convention != 'angular_diameter'
            or s.substructure_model != 'deeplensesim_point_masses' or s.n_sub_poisson):
        raise ValueError('requires corrected single-plane, fixed population recipe')
    cosmology = FlatLambdaCDM(H0=s.H0, Om0=s.Om0, Ob0=s.Ob0)
    return dl.DeepLenseLikeSimulator(s), LensCosmo(s.z_lens, s.z_source, cosmo=cosmology), record


def angular(parts, family):
    if parts.lens_list[:4] != ['SIE', 'SHEAR', 'MULTIPOLE', 'MULTIPOLE']:
        raise ValueError('expected both angular modes')
    kw = parts.lens_kw[2:4]
    if family == 'MULTIPOLE':
        return kw
    if family != 'MULTIPOLE_ELL':
        raise ValueError(family)
    sie = parts.lens_kw[0]
    phi, q = ellipticity2phi_q(sie['e1'], sie['e2'])
    # In the elliptical family the uniform phase is an eccentric anomaly
    # relative to the major axis. It is not the sky position angle.
    return [dict(m=k['m'], a_m=k['a_m'], varphi_m=k['phi_m'], q=q,
                 phi_ref=phi, r_E=sie['theta_E']) for k in kw]


def draw_group(sim, cosmo, cfg, side, index):
    s = sim.s
    seed = dl.image_seed(cfg['seed'], side, 0, index)
    family = cfg['families'][side]
    parts = [sim.draw(label, seed) for label in ('no_sub', 'cdm', 'axion')]
    p = parts[0]
    if any(t.src_kw != p.src_kw or t.lens_kw[:4] != p.lens_kw[:4] or
           t.exp_time != p.exp_time or t.lens_redshifts is not None for t in parts):
        raise ValueError('unmatched scene')
    modes = angular(p, family)
    names = p.lens_list[:2] + [family]*2
    params = p.lens_kw[:2] + modes
    phi = np.linspace(0., 2*np.pi, 720, endpoint=False)
    theta = p.params['theta_E']
    kappa = sim._lens_model(names, None).kappa(theta*np.cos(phi), theta*np.sin(phi), params)
    if not np.all(np.isfinite(kappa) & (kappa > 0)):
        raise ValueError('invalid main-lens convergence on ring')

    def render(angular_on, extra, kw):
        n = 4 if angular_on else 2
        return sim.render(names[:n] + extra, params[:n] + kw, p.src_list, p.src_kw, p.exp_time)

    peak_image = render(False, [], [])
    y, x = np.unravel_index(peak_image.argmax(), peak_image.shape)
    a = cfg['injection']
    rs, alpha = cosmo.nfw_physical2angle(a['parent_M200c_msun'], a['concentration'])
    angle = np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(100,))).uniform(0., 2*np.pi)
    offset = a['peak_offset_arcsec']
    pos = (np.array([x, y]) - (s.num_pix-1)/2)*s.pix_scale
    halo = dict(Rs=rs, alpha_Rs=alpha, r_trunc=rs*a['truncation_over_Rs'],
                center_x=pos[0]+offset*np.cos(angle), center_y=pos[1]+offset*np.sin(angle))
    # Same standard-normal draws within group. Photon variance changes with flux.
    shot, sky = np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(101,))).standard_normal((2, *peak_image.shape))
    images, proximity = [], []
    for flag in (False, True):
        row = [render(flag, t.lens_list[4:], t.lens_kw[4:]) for t in parts]
        iy, ix = np.unravel_index(row[0].argmax(), row[0].shape)
        peak = (np.array([ix, iy]) - (s.num_pix-1)/2)*s.pix_scale
        proximity.append(float(np.linalg.norm(peak - [halo['center_x'], halo['center_y']])))
        mu = np.stack(row + [render(flag, ['TNFW'], [halo])])
        images.append(mu + np.sqrt(np.abs(mu))*shot + s.background_rms*p.exp_time*sky)
    images = np.stack(images)
    if not np.isfinite(images).all():
        raise ValueError('nonfinite scene')
    return images, dict(id=list(seed.spawn_key), source=digest(p.src_kw), macro=digest(params[:2]),
                        family=family, modes=modes, theta_E=theta, exp_time=p.exp_time,
                        a_over_theta=[m['a_m']/theta for m in modes], min_kappa_on_ring=kappa.min(),
                        images=[hashlib.sha256(im.tobytes()).hexdigest() for im in images.reshape(-1, *shot.shape)],
                        injection=dict(profile='TNFW', **a, z_l=s.z_lens, z_s=s.z_source, angular=halo,
                                       distance_to_peak_arcsec=proximity),
                        population=[dict(label=t.params['label'], profiles=t.lens_list[4:],
                                         parameters=t.lens_kw[4:]) for t in parts[1:]])
