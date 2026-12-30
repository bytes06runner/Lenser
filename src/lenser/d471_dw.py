"""Data-free D-471 cost protocol. This module does not import any model."""
from hashlib import sha256, shake_256
import math
import re

import numpy as np


def require(condition, why):
    if not condition:
        raise ValueError(why)


def digest(x):
    return sha256(x.tobytes(order="C")).hexdigest()


def dense(shape, domain):
    # A bounded signed integer field. The byte mapping is fixed, not sampled from a dataset.
    b = np.frombuffer(shake_256(domain.encode("ascii")).digest(math.prod(shape)), np.uint8)
    a = (1 + (b & 127) % 7).astype(np.float32)
    a[b >= 128] *= -1
    return (a / np.float32(64)).reshape(shape)


def inputs(cfg):
    n, i, o, h, w = cfg["shape"]
    for name, block in cfg["blocks"].items():
        shape = tuple(block["shape"])
        x, g = (np.zeros(shape, "<f4") for _ in range(2))
        for position, a, b in block["pairs"]:
            x.flat[position], g.flat[position] = float.fromhex(a), float.fromhex(b)
        yield name, x, g
    key = cfg["domain"]
    yield "dense", dense((n,i,h,w), key+"/x"), dense((n,o,h,w), key+"/g")


def commitments(cfg):
    return {name: [digest(x), digest(g)] for name,x,g in inputs(cfg)}


def validate_inputs(cfg, name, x, g):
    require([digest(x), digest(g)] == cfg["sha256"][name], "operand identity")
    n,i,h,w = x.shape
    o = g.shape[1]
    require((n,i,o,h,w) in {(1,1,1,4,4), (32,1,1,56,56), (32,48,16,56,56)}, "kernel shape")
    require(g.shape == (n,o,h,w) and x.dtype == g.dtype == np.dtype("<f4")
            and x.flags.c_contiguous and g.flags.c_contiguous, "layout")
    for a in (x,g):
        require(np.isfinite(a).all() and np.abs(a).max() <= 2, "nonfinite or outside proof")
        if name == "dense":
            z = np.abs(a)*64
            require(z.min() >= 1 and z.max() <= 7 and np.array_equal(z, np.floor(z)),
                    "exact-product range")
            require(len({digest(a[:,j]) for j in range(a.shape[1])}) == a.shape[1],
                    "duplicated channel")
    require(16 <= n*h*w <= 131072 and n*h*w*49 < 2**24, "tree length")
    return (n,i,o,h,w)


def compare(actual, ref, cfg):
    require(actual.shape == ref.shape and np.isfinite(actual).all()
            and np.isfinite(ref).all(), "comparison domain")
    diff = np.abs(actual.astype(np.float64) - ref.astype(np.float64))
    tol = cfg["atol"] + cfg["rtol"]*np.abs(ref.astype(np.float64))
    return dict(max_abs=float(diff.max()), outside=int((diff > tol).sum()),
                unequal=int(np.count_nonzero(diff)), max_ratio=float((diff/tol).max()))


def identical(a, b):
    require(a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes(),
            "bitwise disagreement")


def instructions(ptx, sass):
    """Audit only the two functions in our standalone compute unit."""
    require(".target sm_75" in ptx, "PTX architecture")
    funcs = re.split(r"\.entry\s+(leaves|roots)\s*\(", ptx)
    sections = re.split(r"\.section\s+\.text\.(leaves|roots)\s*,", sass)
    require(len(funcs) == len(sections) == 5, "incomplete disassembly")
    counts = {}
    for name in ("leaves","roots"):
        code = dict(zip(funcs[1::2], funcs[2::2], strict=True))[name]
        actual = dict(zip(sections[1::2], sections[2::2], strict=True))[name]
        require(not re.search(r"(?i)\b(ftz|fma|mad\.[^;]*f32|atom|red\.)", code)
                and not re.search(r"\b(FFMA|HFMA|HMMA|IMMA|DFMA|FTZ|ATOM|RED|HADD|HMUL|F2F|F2IP|F2I|I2F)", actual),
                "unapproved arithmetic")
        record = {op: len(re.findall(rx, src)) for op,rx,src in (
            ("ptx_mul",r"\bmul(?:\.rn)?\.f32\b",code), ("ptx_add",r"\badd(?:\.rn)?\.f32\b",code),
            ("sass_mul",r"\bFMUL\b",actual), ("sass_add",r"\bFADD\b",actual))}
        require(record["ptx_add"] and record["sass_add"] and
                (record["ptx_mul"] > 0) == (record["sass_mul"] > 0) == (name == "leaves"),
                "missing or unexpected arithmetic")
        require(not re.search(r"\bF(?:ADD|MUL)\.(?:RM|RP|RZ|SAT)",actual), "rounding mode")
        counts[name] = record
    return counts


def screen(cfg, ns):
    require(type(ns) is int and ns > 0, "invalid wall clock")
    # Compare integer nanoseconds before formatting any rates.
    return ("REJECT_SCHEDULE" if ns*cfg["reverse_passes"] >=
            cfg["training_wall_s"]*10**9*cfg["calls"] else "BELOW_CEILING")
