"""Small environment and negative-path checks. Never launch the one-shot child here."""
from pathlib import Path
import sys
import pytest
from scripts import s3_d475_env as env


def test_layout(tmp_path,monkeypatch):
    monkeypatch.setenv("ASTROPY_CONFIG_DIR","/untrusted")
    monkeypatch.setenv("ASTROPY_CACHE_DIR","/untrusted")
    tmp_path=tmp_path.resolve()
    tmp_path.chmod(0o700)
    assert env.provision(tmp_path)==len(env.SLOTS)*(1+len(env.DIRS)+len(env.EXTRA))
    seen=set()
    for slot in env.SLOTS:
        root=tmp_path/slot
        e=env.environment(root)
        assert not any(k.startswith("ASTROPY") for k in e)
        for key in env.DIRS:
            p=Path(e[key])
            assert p.parent==root and p.is_dir() and p not in seen
            seen.add(p)
        if slot!="C":
            child=env.child(tmp_path,slot,"token",100)
            assert all(child[k]==v for k,v in e.items())
            assert env.command(tmp_path,slot)[:5]==[sys.executable,"-I","-B","-W","error"]
    with pytest.raises(FileExistsError):
        env.provision(tmp_path)


@pytest.mark.parametrize("sabotage",["missing","link","broad"])
def test_refuse_unsafe_directories(tmp_path,sabotage):
    tmp_path=tmp_path.resolve()
    tmp_path.chmod(0o700)
    env.provision(tmp_path)
    p=tmp_path/"L/config/astropy"
    p.rmdir()
    if sabotage=="link":
        p.symlink_to(tmp_path/"R/config/astropy")
    if sabotage=="broad":
        p.mkdir()
        p.chmod(0o755)
    with pytest.raises((FileNotFoundError,ValueError)):
        env.environment(tmp_path/"L")
