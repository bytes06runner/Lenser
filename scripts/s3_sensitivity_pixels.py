"""Replay saved simulation hashes without using the producer's observation or placement code."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_position_repeat as P

R, S = P.R, P.R.S


def verify_scene(row, observations=None):
    sim, cfg, model = S.sim, S.cfg, S.model
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    t = sim.draw('no_sub',seed)
    stamp = t.src_kw[0]['image']
    source = [dict(t.src_kw[0],image=dict(shape=stamp.shape,dtype=str(stamp.dtype),
              sha256=hashlib.sha256(stamp.tobytes()).hexdigest()))]
    if (t.params['source_galaxy']!=row['galaxy'] or t.params['source_rotation']!=row['rotation']
            or t.exp_time!=row['exp_time'] or S.A.simulator.digest(source)!=row['source']
            or S.A.simulator.digest(t.lens_kw[:2])!=row['macro']):
        raise ValueError('changed physical scene')
    lens = t.lens_kw[:2]+S.A.simulator.angular(t,'MULTIPOLE_ELL')
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    base = sim.render(names,lens,t.src_list,t.src_kw,t.exp_time)
    sky = sim.s.background_rms*t.exp_time
    def stream(k):
        return np.random.default_rng(np.random.SeedSequence(cfg['seed'],spawn_key=(*row['id'],k)))
    lights = [base]
    if 'positions' in row:
        rng = stream(cfg['position_stream'])
        phase = rng.uniform(0,2*np.pi)
        radius = np.sqrt(rng.uniform(*np.square(cfg['annulus_arcsec'])))
        c,tau = rng.uniform(*cfg['concentration']),rng.uniform(*cfg['truncation'])
        np.testing.assert_allclose(c,row['concentration'])
        angle = phase + np.linspace(0,2*np.pi,cfg['angle_samples'],endpoint=False)
        xy = radius*np.stack([np.cos(angle),np.sin(angle)])
        gx,gy = [gaussian_filter(base,cfg['gradient_sigma_pixels'],order=o) for o in [(0,1),(1,0)]]
        grad = map_coordinates(np.hypot(gx,gy), xy[::-1]/sim.s.pix_scale+(len(base)-1)/2,order=1)
        np.testing.assert_allclose(xy[:,[0,grad.argmax(),0]].T,row['positions'],atol=1.e-12)
        np.testing.assert_allclose([grad[0],grad.max()],row['gradients'],atol=1.e-9)
        rcut = tau*S.S.cosmo.nfw_physical2angle(cfg['masses'][0],c)[0]
        for j,((x,y),ci) in enumerate(zip(row['positions'],[c,c,max(cfg['concentration'])],strict=True)):
            rs, alpha = S.S.cosmo.nfw_physical2angle(cfg['masses'][0],ci)
            params = dict(Rs=rs,alpha_Rs=alpha,r_trunc=rcut)
            if params!=row['angular'][j]:
                raise ValueError('changed halo')
            mu = sim.render(names+['TNFW'],lens+[dict(params,center_x=x,center_y=y)],t.src_list,t.src_kw,t.exp_time)
            size = np.sqrt(np.sum((mu-base)**2/(np.abs(base)+sky**2)))
            np.testing.assert_allclose(size,row['strength'][j],rtol=1.e-12)
            lights.append(mu)
    failures = []
    for k, (light, digest, fit) in enumerate(zip(lights,row['images'],row['fits'],strict=True)):
        gen = stream(cfg['noise_stream']+k)
        image = light+np.sqrt(np.abs(light))*gen.normal(size=light.shape)+sky*gen.normal(size=light.shape)
        if hashlib.sha256(image.tobytes()).hexdigest()!=digest:
            raise ValueError('image hash mismatch')
        if observations is not None:
            observations.append((light,image))
        if fit['failed']:
            joint = model.joint.measure(image)
            statuses = list(joint['start_status'])+list(joint['source_fit']['status'])
            if min(statuses)>0 and not (fit['initial']['status'] or fit['continued']['status']):
                raise ValueError('unreproduced solver flag')
            failures.append((row['galaxy'],k,statuses,fit['initial']['status'],fit['continued']['status']))
    return failures


if __name__=='__main__':
    for path in (R.PATH,S.SECOND,P.PATH):
        cfg,run,_ = R.replay(path)
        chosen,omitted = S.select(cfg)
        rows = run['rows']
        if (omitted!=run['omitted'] or chosen!=[(r['id'][-1],r['galaxy']) for r in rows]
                or any(r['id'][:2]!=[1,0] for r in rows)):
            raise ValueError('unexpected galaxy order')
        with ProcessPoolExecutor(3,initializer=S.setup,initargs=(cfg,)) as pool:
            failed = [failure for group in pool.map(verify_scene,rows) for failure in group]
        print(path.name, len(rows), 'galaxies,', sum(len(r['images']) for r in rows),
              'image hashes reproduced, incomplete fits',failed,flush=True)
