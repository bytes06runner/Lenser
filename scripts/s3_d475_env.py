"""One private, checked launch environment per process. Standard library until verified."""
from hashlib import sha256
import importlib.metadata as metadata
import os
from pathlib import Path
import sys

THREADS=("OMP_NUM_THREADS","NUMBA_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS",
         "MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS")
DIRS={"HOME":"home","XDG_CONFIG_HOME":"config","XDG_CACHE_HOME":"cache",
      "NUMBA_CACHE_DIR":"jit","TMPDIR":"tmp"}
EXTRA=("config/astropy","cache/astropy","config/lenstronomy")
SLOTS=("C","S","L","R")


def require(flag,why):
    if not flag:
        raise ValueError(why)


def inspect_dir(p):
    require(p.is_absolute() and p.resolve(strict=True)==p and p.is_dir()
            and p.stat().st_uid==os.getuid() and (p.stat().st_mode&0o077)==0,"private directory")
    marker=p/".check-write"
    with marker.open("xb") as f:
        f.write(b"ok")
        f.flush()
        os.fsync(f.fileno())
    require(marker.read_bytes()==b"ok","private write")
    marker.unlink()
    return p.stat().st_dev,p.stat().st_ino


def provision(base):
    seen=set()
    inspect_dir(base)
    for name in SLOTS:
        root=base/name
        for suffix in ("",*DIRS.values(),*EXTRA):
            dest=root/suffix
            dest.mkdir(mode=0o700,exist_ok=False)
            ident=inspect_dir(dest)
            require(ident not in seen,"directory alias")
            seen.add(ident)
    return len(seen)


def environment(root):
    require(root.name in SLOTS,"unknown slot")
    for suffix in ("",*DIRS.values(),*EXTRA):
        inspect_dir(root/suffix)
    return dict(PATH=os.defpath,LC_ALL="C",NUMBA_DISABLE_CUDA="1",CUDA_VISIBLE_DEVICES="",
                **{key:str(root/val) for key,val in DIRS.items()},
                **{key:"1" for key in THREADS})


def activate(root):
    # Use the same allowlist for the parent. Inherited library overrides never cross it.
    env=environment(root)
    os.environ.clear()
    os.environ.update(env)
    import tempfile
    tempfile.tempdir=None


def validate(root,tree,pins):
    import tempfile
    import warnings
    require("astropy" not in sys.modules and "lenstronomy" not in sys.modules,"premature import")
    env=environment(root)
    require(all(os.environ.get(k)==v for k,v in env.items()) and
            not any(k.startswith(("ASTROPY_","MPLCONFIG","PYTHONPATH")) for k in os.environ) and
            Path(tempfile.gettempdir())==root/"tmp" and Path.home()==root/"home"
            and sys.flags.isolated and sys.dont_write_bytecode and "error" in sys.warnoptions,"isolation")
    warnings.simplefilter("error")
    for name,record in pins.items():
        lib=metadata.distribution(name)
        require(lib.version==record["version"],"dependency version "+name)
        for path,digest in record["notices"].items():
            require(sha256(lib.locate_file(path).read_bytes()).hexdigest()==digest,"licence "+name)
    from astropy.cosmology import FlatLambdaCDM
    from astropy.config.paths import get_config_dir_path,get_cache_dir_path
    from lenstronomy.Conf import config_loader
    from lenstronomy.Cosmo.lens_cosmo import LensCosmo
    from lenstronomy.LensModel.Profiles.tnfw import TNFW
    from lenstronomy.LensModel.Profiles.shear import Shear
    from lenstronomy.LensModel.Profiles.epl import EPL
    from lenser import d471_safety
    import numba
    from threadpoolctl import threadpool_info
    import ctypes
    blas=ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
    require(blas.BLASSetThreading(1)==0 and blas.BLASGetThreading()==1 and
            all(lib["num_threads"]==1 for lib in threadpool_info()),"threads")
    require(get_config_dir_path()==root/"config/astropy" and get_cache_dir_path()==root/"cache/astropy"
            and Path(config_loader.user_config_file)==root/"config/lenstronomy/config.yaml"
            and config_loader.conf_file==config_loader.default_config_file and
            numba.config.CACHE_DIR==str(root/"jit") and numba.config.NUMBA_NUM_THREADS==1,"external configuration")
    for modname in ("astropy","lenstronomy","numpy","numba","scipy","sklearn"):
        origin=Path(sys.modules[modname].__file__).resolve()
        require(origin.is_relative_to(Path(sys.prefix).resolve()),"external library "+modname)
    for name,mod in tuple(sys.modules.items()):
        if name=="lenser" or name.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent==tree/"src/lenser","module projection")
        require(name.split(".")[0].lower() not in {"jampy","mgefit"},"unapproved import")
    warnings.simplefilter("error")
    return dict(slot=root.name,verified=True,pins=len(pins),private_paths=list(DIRS.values())+list(EXTRA),
                config="config/astropy",cache="cache/astropy",jit="jit",default_lens=True,threads=1)


def child(base,slot,secret,end):
    require(slot in SLOTS[1:],"not a worker")
    return dict(**environment(base/slot),D475_PARENT=str(os.getpid()),D475_KEY=secret,D475_END_NS=str(end))


def command(base,slot):
    return [sys.executable,"-I","-B","-W","error",str(base/"projection/scripts/s3_d475_worker.py"),"--worker",slot]


def bootstrap(base):
    """Called before any non-standard imports, from the checkout root."""
    require(not (Path.cwd()/".numba_config.yaml").exists() and
            not {"astropy","lenstronomy","numba"} & sys.modules.keys(),"early configuration")
    os.umask(0o077)
    base.mkdir(mode=0o700,parents=True,exist_ok=False)
    count=provision(base)
    activate(base/"C")
    return count
