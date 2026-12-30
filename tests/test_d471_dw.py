"""No devices, sessions, production tensor execution or model imports."""
from pathlib import Path
import json
import numpy as np
import pytest
import yaml

from lenser import d471_dw as d
from scripts import s3_d471_dw_pack as pack

CFG = yaml.safe_load((pack.ROOT/pack.CONFIG).read_text())


def test_cost_ledger_and_strict_boundary():
    assert pack.budget(CFG) == (12600,33300)
    with pytest.raises(ValueError):
        pack.budget(dict(CFG,reverse_passes=CFG["reverse_passes"]-1))
    ns,rem=divmod(4500*10**9*32,81920)
    assert rem==0
    assert d.screen(CFG, ns-1)=="BELOW_CEILING"
    assert d.screen(CFG, ns)=="REJECT_SCHEDULE"
    assert d.screen(CFG, ns+1)=="REJECT_SCHEDULE"
    with pytest.raises(ValueError):
        d.screen(CFG,0)


def test_private_capsule():
    meta=json.loads((pack.ROOT/pack.JOB/"kernel-metadata.json").read_text())
    assert pack.metadata(meta,CFG)["is_private"] is True
    assert all(Path(p).suffix not in {".pt",".fits",".npz"} for p in pack.FILES)
    assert not any("train" in p or "spatial" in p or "sealed" in p for p in pack.FILES)
    for key,val in (("is_private",False),("model_sources",["x"]),("docker_image","x"),
                    ("dataset_sources",["x"]),("kernel_sources",["x"])):
        with pytest.raises(ValueError):
            pack.metadata(dict(meta,**{key:val}),CFG)


def test_separate_bitwise_and_tolerance_rules():
    a=np.array([0.0,2**-148,0.25],dtype="<f4")
    b=a.copy()
    b[0]=-0.0
    assert d.compare(a,b,CFG)["outside"]==0
    with pytest.raises(ValueError):
        d.identical(a,b)
    b[1]=np.inf
    with pytest.raises(ValueError):
        d.compare(b,a,CFG)


def test_operand_rejections():
    cfg=dict(CFG,domain="unit-test-only",blocks={},shape=[32,1,1,56,56])
    name,x,g=next(d.inputs(cfg))
    cfg["sha256"]=d.commitments(cfg)
    assert d.validate_inputs(cfg,name,x,g)==tuple(cfg["shape"])
    x.flat[0]=0
    with pytest.raises(ValueError,match="identity"):
        d.validate_inputs(cfg,name,x,g)
    cfg["sha256"][name][0]=d.digest(x)
    with pytest.raises(ValueError,match="exact-product"):
        d.validate_inputs(cfg,name,x,g)


def test_disassembly_requires_both_functions_and_separate_rounding():
    ptx=".target sm_75\n.visible .entry leaves( mul.rn.f32 add.rn.f32 \n.visible .entry roots( add.f32"
    asm='.section .text.roots,"ax"\n FADD R0, R1, R2;\n.section .text.leaves,"ax"\n FMUL R0;\n FADD R0;'
    assert d.instructions(ptx,asm)["roots"]["sass_add"]==1
    for bad in ("FFMA","FADD.FTZ","FADD.RZ","ATOM","HFMA2","FMUL.SAT"):
        with pytest.raises(ValueError):
            d.instructions(ptx,asm+" "+bad+" R1;")
    for bad in (asm.replace(".roots",".other"),asm.replace("FMUL","NOP"),""):
        with pytest.raises(ValueError):
            d.instructions(ptx,bad)
    with pytest.raises(ValueError):
        d.instructions(ptx.replace("mul.rn","mul.rn.ftz"),asm)


def test_dense_recipe_and_distinct_names():
    assert CFG["domain"] != "unit-test-only"
    assert d.commitments(CFG)==CFG["sha256"]
    assert CFG["calls"]==32 and CFG["shape"]==[32,48,16,56,56]
    assert set(CFG["blocks"]) == {"edge","order","tie_even","tie_odd","tiny","upper","separate"}
    assert len(set(CFG["sha256"]["dense"]))==2
    for path in (pack.RUNNER,pack.JOB+"/launch.py","scripts/s3_d471_dw_supervise.py"):
        compile((pack.ROOT/path).read_text(),path,"exec")
