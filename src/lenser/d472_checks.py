"""Non-astronomical tests for the D-472 CPU registration. No file inputs."""
from fractions import Fraction
import hashlib
import json
import math

import numpy as np

from lenser import d472 as model
from lenser import d472_reference as oracle
from lenser.d472 import require, valid


def digest(a):
    raw = a if isinstance(a, bytes) else np.ascontiguousarray(a, dtype="<f8").tobytes()
    return hashlib.sha256(raw).hexdigest()


def compare(x, y, policy, label):
    a, b = valid(np.asarray(x)), valid(np.asarray(y))
    require(a.shape == b.shape and a.size, label+" shape")
    error = valid(abs(a-b))
    budget = valid(policy["atol"] + policy["rtol"]*abs(b))
    worst = float(valid(error/budget).max())
    require(worst <= 1, f"{label} tolerance {worst}")
    return worst


class FrozenBlocks:
    """Verify exact ordered fixture bytes at the boundary of every pass."""
    def __init__(self, blocks):
        self.rows = tuple(blocks)
        self.hashes = [(digest(x),digest(y)) for x,y in self.rows]
        for x,y in self.rows:
            x.setflags(write=False)
            y.setflags(write=False)

    def __iter__(self):
        require(len(self.rows)==len(self.hashes), "stream length")
        for (x,y),expected in zip(self.rows,self.hashes):
            require((digest(x),digest(y))==expected, "stream drift")
            yield x,y


def fixtures(spec, policy):
    """Domain-separated integer panels. No astrophysical renderer or source morphology."""
    panel = policy["panel"]
    n = spec["physics"]["observation"]["crop"]
    y,x = np.indices((n,n))
    hashes = {}

    def word(key):
        tag = f"{panel['namespace']}|{panel['seed']}|{key}"
        return hashlib.shake_256(tag.encode()).digest(n*n)

    def matrix(key):
        return np.frombuffer(word(key),dtype=np.uint8).reshape(n,n).astype(float)-127.5

    def add(k, a):
        h = digest(valid(a))
        require(h not in hashes.values() and k not in hashes, "duplicate fixture")
        hashes[k] = h
        return a

    blocks = []
    for b in range(panel["blocks"]):
        images, truth = [], []
        for i in range(panel["participants_per_block"]):
            key = f"fit/{b}/{i}"
            u,v = (int.from_bytes(word(key+"/offset")[j:j+4], "little")/2**32 for j in (0,4))
            r = .72+.78*u
            pos = [r*math.cos(2*math.pi*v),r*math.sin(2*math.pi*v)]
            truth.append(pos)
            # A shared plane wave, a polynomial remainder and distinct byte arrays.
            base = 56*np.sin((x*(1+i)+y*(b+1))/9)+((x*y+b*x)%71)-18
            images.append([add(key+f"/{j}",base+matrix(key+f"/{j}")*(1+j/5))
                           for j in (0,1)])
        blocks.append((np.stack(images),add(f"positions/{b}",np.asarray(truth))))
    blind = [add(f"blind/{i}",matrix(f"blind/{i}")+np.cos((x+y)/(1+i))*80)
             for i in range(panel["blind"])]
    # Analytic test functions with bright pixels for the frozen optical code.
    # No lens, source, deflection, injection or simulated noise law.
    u,v = (x-(n-1)/2)/n,(y-(n-1)/2)/n
    protected = []
    for j in range(panel["protected"]):
        k = f"operator/{j}"
        radius = np.hypot(u+.009, v-.012)
        ridge = np.exp(-((radius-.215-.018*j-.014*np.sin(17*u-9*v))/.047)**2)
        protected.append(add(k, (540+115*np.cos(21*u+13*v))*ridge + matrix(k)*.23))
    return FrozenBlocks(blocks), blind, protected, hashes


def small():
    """Weighted ridge example solved independently by exact two-by-two elimination."""
    q = Fraction
    x, y = (-2,1,4), (1,-1,-1)
    weights = (q(1,4),q(1,2),q(1,4))
    a = sum(weights)
    b = sum(i*w for i,w in zip(x,weights))
    c = sum(i*i*w for i,w in zip(x,weights))+q(1,8)
    h = sum(j*w for j,w in zip(y,weights))
    k = sum(i*j*w for i,j,w in zip(x,y,weights))
    exact = [(c*h-b*k)/(a*c-b*b),(a*k-b*h)/(a*c-b*b)]
    require(all(exact),"vacuous exact solve")
    X = np.array([[1,i] for i in x]+[[0,1]],dtype=float)
    M = np.column_stack((X,np.r_[y,0]))*np.sqrt(np.array((*weights,q(1,8)),float))[:,None]
    G = model.gram(M)
    R = valid(np.linalg.qr(M,mode="r"))
    return exact, (model.solve_spd(G[:2,:2],G[:2,2]),
                   valid(np.linalg.solve(R[:2,:2],R[:2,2])))


def swaps():
    """Scalar margin example with rational, independently enumerated contrasts."""
    # Column zero is the target. Other columns are possible outside sites.
    a = np.array([[2.,1.,-2.],[-1.,-3.,-4.]])
    s = np.array([[4.,3.,-1.],[3.,1.,2.]])
    variants = {}
    for mode in ("common","different"):
        for exchange in (False,True):
            totals = np.zeros(4)
            for i in (0,1):
                mask = np.array([False,True,mode=="different" and i==1])
                m, delta = model.contrast(a[i], s[i^exchange],0,mask)
                c = m-delta
                totals += np.array([(m*m).mean(),(c*c).mean(),(-2*m*c).mean(),
                                    ((1-delta)**2).mean()])/2
            variants[mode+("_swap" if exchange else "")] = totals.tolist()
    # Rows below use the differences directly, bypassing target extraction.
    for tag, smooth in (("",((1,5),(2,1))),("_swap",((2,1),(1,5)))):
        for mode,n in (("common",1),("different",2)):
            total = [Fraction(0)]*4
            for k,m in enumerate(((1,), (2,3)[:n])):
                for x,y in zip(m,smooth[k]):
                    for j,val in enumerate((x*x,y*y,-2*x*y,(1-x+y)**2)):
                        total[j] += Fraction(val,2*len(m))
            require(variants[mode+tag]==list(map(float,total)), "swap oracle")
    p,q = variants["common"], variants["common_swap"]
    require(p[:2]==q[:2] and p[2]!=q[2] and p[3]!=q[3]
            and variants["different"][1]!=variants["different_swap"][1], "swap")
    return variants


def controls(spec, alt, policy, sites, blocks, blind):
    lim = policy["checks"]
    obs = spec["physics"]["observation"]
    n, p = obs["crop"], obs["scale_arcsec"]
    y,x = np.indices((n,n),dtype=float)
    sky, scales = model.scale_info(spec,alt)
    # Independently convert surface brightness through the area of the pixel.
    sky_pixel = obs["sky_mag_arcsec2"]-5*math.log10(p)
    variance = obs["seconds"]*10**((obs["zp"]-sky_pixel)/2.5)+obs["read_e"]**2
    errs = {}

    def check(k, a, b):
        errs[k] = max(errs.get(k,0.),compare(a,b,lim,k))

    check("sky",sky**2,variance)
    check("half_max",np.exp(-.5*(obs["fwhm_arcsec"]/p/2/scales[0])**2),.5)
    poly = 2*x*x-3*x*y+5*y*y
    for scale in scales:
        for z,expected in zip(model.derivatives(poly,scale),
                              (scale*(4*x-3*y),scale*(10*y-3*x),
                               *(np.full_like(x,k*scale**2) for k in (4,10,-3)))):
            check("polynomial",z[1:-1,1:-1],expected[1:-1,1:-1])
        impulse = np.zeros_like(x)
        impulse[0,0] = 1
        blurred = model.smooth(impulse,scale)
        v = np.arange(1,math.ceil(6*scale)+1)
        norm = 1+2*np.exp(-v*v/(2*scale**2)).sum()
        check("corner",blurred[0,0],((1+math.exp(-.5/scale**2))/norm)**2)
        check("mass",blurred.sum(),1.)
    constant = model.features(np.full_like(x,-sky),spec,alt)
    check("constant",constant[...,::8],np.full_like(constant[...,::8],-math.asinh(1)))
    check("zero_detail",constant.reshape(n,n,-1,8)[...,1:],np.zeros((n,n,len(scales),7)))
    # Negative controls. A rejection is itself a required result here.
    damaged = x.copy()
    damaged[0,0] = np.inf
    vetoes = []
    for name, attempt in (
        ("nonfinite",lambda: model.features(damaged,spec,alt)),
        ("nan",lambda: model.peak(np.array([1.,np.nan]),0.)),
        ("constant",lambda: model.affine(np.ones(2),np.zeros(2))),
        ("duplicate",lambda: model.check_rank(np.ones((2,2)),np.ones(2),lim)),
        ("lost_bytes",lambda: model.Predictor.restore(b"[]",digest(b"{}"),2)),
        ("empty",lambda: model.geometry(np.zeros(2),np.zeros((1,2)),spec))):
        try:
            attempt()
        except ValueError:
            vetoes.append(name)
        else:
            raise ValueError("negative control accepted "+name)
    for image in (blind[0], impulse*sky):
        f = model.features(image,spec,alt)
        for k in range(4):
            for flip in (False,True):
                def move(a):
                    rotated = np.rot90(a,k)
                    return rotated[:,::-1] if flip else rotated
                check("symmetries",model.features(move(image),spec,alt),move(f))
        check("reference_channels",f,oracle.features(image,spec,alt))
    sx,sy = (x-(n-1)/2)*p,(y-(n-1)/2)*p
    def bilinear(u,v):
        return 2*u-3*v+5*u*v+1
    poly = bilinear(sx,sy)[...,None]
    for sample in (model.sample,oracle.sample):
        check("bilinear",sample(poly,sites,spec)[:,0],bilinear(*sites.T))
    # Reconstruct the polar ring orbit without calling the inherited generator.
    base = spec["baseline"]
    rings = base["radii_arcsec"]
    step = base["subdivision"]
    radii = [(x*(step-j)+y*j)/step for x,y in zip(rings,rings[1:]) for j in range(step)]+[rings[-1]]
    angles = base["angles"]*step
    ordered = [(i,j) for old in (True,False) for i in range(len(radii)) for j in range(angles)
               if (i%step==0 and j%step==0)==old]
    orbit = np.array([radii[i]*np.exp(2j*np.pi*j/angles) for i,j in ordered])
    check("full_grid",sites,np.column_stack((orbit.real,orbit.imag)))
    lo,hi = spec["physics"]["injection_radius_arcsec"]
    gap = max(abs(lo-radii[0]),abs(hi-radii[-1]),max(np.diff(radii))/2)
    radius = spec["learning"]["disk_radius_pixels"]*p
    require(gap**2+4*hi*radii[-1]*math.sin(math.pi/(2*angles))**2<radius**2, "coverage")
    tie = np.array([[.1,0.],[-.1,0.],[0.,.3],[.31,0.]])
    for geo in (model.geometry,oracle.geometry):
        # Exact binary pitch exercises closed pixel radius independent of annulus.
        binary = {"physics":{"observation":dict(obs,scale_arcsec=.0625)},
                  "learning":spec["learning"],"decision":spec["decision"]}
        disk,_,_ = geo(np.full(2,.03125),np.vstack((tie,[.7,0.])),binary)
        dx,dy = x-n//2,y-n//2
        require(np.array_equal(disk,dx*dx+dy*dy <= spec["learning"]["disk_radius_pixels"]**2),
                "closed boundary")
        _,idx,mask = geo(np.zeros(2),tie,spec)
        require(idx==0 and mask.tolist()==[False,False,False,True], "tie/closed")
    require(model.peak(np.array([1.,1.]),.5)==(True,None)
            and model.peak(np.array([0.,-1.]),0.)==(False,None)
            and model.peak(np.array([2.,1.]),2.)==(False,0), "peak policy")
    sizes = set()
    for images,truth in blocks:
        for xy in truth:
            disk,idx,mask = model.geometry(xy,sites,spec)
            ref,t,out = oracle.geometry(xy,sites,spec)
            require(idx==t and np.array_equal(mask,out) and np.array_equal(disk,ref),"geometry")
            sizes.add(int(mask.sum()))
    require(len(sizes)>1, "mask diversity")
    exact, guesses = small()
    for guess in guesses:
        require(abs(guess-np.array(exact,float)).max()<lim["analytic_limit"], "small exact")
    return dict(vetoes=vetoes,exact=list(map(str,exact)), solutions=[v.tolist() for v in guesses],
                scales=list(scales), sky=sky, masks=sorted(sizes), swaps=swaps(), errors=errs)


def compare_fits(a,b,lim):
    require(a["rank"]==b["rank"]==len(a["mean"]),"raw channel rank")
    require(min(b["raw_ratio"],b["standardized_ratio"])>lim["rank_rtol"], "QR rank ambiguity")
    checks = {k:compare(a[k],b[k],lim,k) for k in ("mean","std","raw_ratio")}
    rows = {}
    for arm in model.ARMS:
        u,v = a["arms"][arm],b["arms"][arm]
        errors = {k:compare(u[k],v[k],lim,arm+" "+k) for k in
                  ("theta","singular","objective","gradient","cross","probe_gradient","probe_objective")}
        # Check the analytic derivative in every coordinate at a nonstationary point.
        theta = u["theta"]
        m = a["matrices"][arm]
        probe = np.arange(1,len(theta)+1,dtype=float)/len(theta)
        step = lim["derivative_step"]
        diffs = [(model.evaluate(m,probe+delta)[0]-model.evaluate(m,probe-delta)[0])/(2*step)
                 for delta in np.eye(len(theta))*step]
        errors["difference"] = compare(diffs,v["probe_gradient"],lim,"directional")
        singular = v["singular"]
        cond = float(singular[0]/singular[-1])
        denom = 2*(singular[0]**2*np.linalg.norm(v["theta"])+1)
        require(1<=cond<lim["condition"] and np.linalg.norm(v["gradient"])/denom<lim["residual"],
                "independent condition/residual")
        rows[arm] = dict(objective=u["objective"],condition=u["condition"],qr_condition=cond,
                         stationarity=u["stationarity"],qr_residual=float(np.linalg.norm(v["gradient"])/denom),
                         errors=errors)
    for target,other in (("paired","swapped"),("swapped","paired")):
        x = b["arms"][target]["gradient"]
        y = b["arms"][other]["cross"]
        ratio = abs(x-y)/(2*lim["atol"]+lim["rtol"]*(abs(x)+abs(y)))
        require(valid(ratio).max()>lim["separation"], "unresolved pairing")
        rows[target]["separation"] = float(ratio.max())
    return dict(arms=rows, pooled=checks, raw_ratio=a["raw_ratio"],rank=a["rank"],
                qr_raw=b["raw_ratio"],qr_scaled=b["standardized_ratio"],
                counts=a["counts"], geometry=a["masks"])


def predictions(a,b,blind,sites,spec,alt,lim):
    fingerprints, models, errors = {}, [], []
    for arm in model.ARMS:
        estimator = model.Predictor(a["mean"], a["std"], a["arms"][arm]["theta"])
        blob = estimator.payload()
        loaded = model.Predictor.restore(blob,digest(blob),len(a["mean"]))
        models.append(digest(blob))
        for image in blind:
            score = estimator.predict(image,sites,spec,alt)
            restored = loaded.predict(image,sites,spec,alt)
            require(score.tobytes()==restored.tobytes(),"restore")
            x = oracle.sample(oracle.features(image,spec,alt),sites,spec)
            w = b["arms"][arm]["theta"]
            prediction = valid(w[0]+np.sum((x-b["mean"])/b["std"]*w[1:],axis=1))
            errors.append(compare(score,prediction,lim,"blind scores"))
            require(model.peak(score,0.)==model.peak(prediction,0.),"discrete")
            top,runner = np.sort(prediction)[-2:][::-1]
            require(abs(top)>lim["separation"]*(lim["atol"]+lim["rtol"]*abs(top))
                    and top-runner>lim["separation"]*(2*lim["atol"]+lim["rtol"]*(abs(top)+abs(runner))),
                    "ambiguous score")
            encoded = json.dumps(score.tolist(),allow_nan=False).encode()
            require(np.array_equal(np.array(json.loads(encoded)),score),"score serialization")
            fingerprints[arm+"/"+digest(image)] = digest(encoded)
    return dict(scores=fingerprints, weights=models, largest_ratio=max(errors))
