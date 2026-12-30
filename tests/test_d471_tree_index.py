"""Independent dW index review. Only text, integer intervals and tiny CPU toys."""

from itertools import product
from pathlib import Path
import re
import struct


def test_reviewed_index_and_barrier_contract():
    # Tie the paper model below to the reviewed source. Never load or execute it.
    source = (Path(__file__).resolve().parents[1] / "src/lenser/d471_tree.cu").read_text()
    code = "".join(re.sub(r"//[^\n]*|/\*.*?\*/", "", source, flags=re.S).split())
    clauses = (
        "unsigned t = threadIdx.x;",
        "for (unsigned n=count/2; n; n>>=1) { __syncthreads();",
        "if (t<n) v=__fadd_rn(tree[2*t],tree[2*t+1]); __syncthreads();",
        "if (t<n) tree[t]=v; } __syncthreads(); return tree[0];",
        "__shared__ float tree[256]; int k=blockIdx.y;",
        "int di=(k/3)%3-1, dj=k%3-1;",
        "int i=I==1 ? 0 : (k/9)%48, o=I==1 ? 0 : k/432;",
        "int start=blockIdx.x*tile+threadIdx.x*4;",
        "for (int j=0; j<4; ++j) { int u=start+j;",
        "float a=0.f, b=0.f; if (u<length) {",
        "int n=W==4 ? 0 : u/3136; int h=W==4 ? u/4 : (u/56)%56, w=W==4 ? u%4 : u%56;",
        "int r=h+di, c=w+dj; b=g[((n*O+o)*H+h)*W+w];",
        "if (r>=0 && r<H && c>=0 && c<W) a=x[((n*I+i)*H+r)*W+c];",
        "p[j]=__fmul_rn(a,b);",
        "tree[threadIdx.x]=__fadd_rn(__fadd_rn(p[0],p[1]),__fadd_rn(p[2],p[3]));",
        "float sum=add_pairs(tree,tile/4);",
        "if (threadIdx.x==0) partial[k*gridDim.x+blockIdx.x]=sum;",
        "__shared__ float tree[128]; tree[threadIdx.x]=partial[blockIdx.x*blockDim.x+threadIdx.x];",
        "float sum=add_pairs(tree,blockDim.x);",
        "if (threadIdx.x==0) result[blockIdx.x]=sum;",
    )
    for clause in clauses:
        _, found, code = code.partition("".join(clause.split()))
        assert found, f"Recheck the mapping at {clause}"


# Unequal channels, rectangular spatial axes, a batch boundary inside a quartet
# and two tail leaves. Enumerating tuples defines an independent layout oracle.
N, I, O, H, W = 2, 3, 2, 3, 5


def _layout(*sizes):
    return {coord: idx for idx, coord in enumerate(product(*map(range, sizes)))}


X = _layout(N, I, H, W)
G = _layout(N, O, H, W)
K = _layout(O, I, 3, 3)
SITES = _layout(N, H, W)
PADDED = 1 << (len(SITES) - 1).bit_length()


def _addresses(k, u):
    """Reviewed flattened index expressions, with None for a literal zero."""
    if u >= N * H * W:
        return None, None
    i, o = (k // 9) % I, k // 9 // I
    n, h, w = u // (H * W), (u // W) % H, u % W
    r, c = h + (k // 3) % 3 - 1, w + k % 3 - 1
    x = ((n * I + i) * H + r) * W + c if 0 <= r < H and 0 <= c < W else None
    return x, ((n * O + o) * H + h) * W + w


def test_every_toy_address_including_spatial_and_tree_padding():
    for (o, i, row, col), k in K.items():
        for (n, h, w), u in SITES.items():
            expected_x = X.get((n, i, h + row - 1, w + col - 1))
            assert _addresses(k, u) == (expected_x, G[n, o, h, w])
        for u in range(len(SITES), PADDED):
            assert _addresses(k, u) == (None, None)


def _toy_dw(x, g):
    # Exact integer contraction of the toy incidence matrix.
    dw = []
    for k in range(len(K)):
        addresses = (_addresses(k, u) for u in range(PADDED))
        dw.append(sum(x[a] * g[b] for a, b in addresses if a is not None))
    return dw


def test_impulses_distinguish_orientation_channels_wrap_and_batch():
    def hits(site, receiver):
        x, g = [0] * len(X), [0] * len(G)
        x[X[site]], g[G[receiver]] = -5, 13
        return {k: value for k, value in enumerate(_toy_dw(x, g)) if value}

    for row, col in product(range(3), repeat=2):
        assert hits((1, 2, row, col + 1), (1, 0, 1, 2)) == {K[0, 2, row, col]: -65}
    assert hits((0, 1, 0, 4), (0, 1, 1, 0)) == {}  # flat neighbours across a row
    assert hits((1, 0, 0, 0), (0, 0, 0, 0)) == {}
    assert hits((0, 0, 0, 0), (0, 1, 0, 0)) == {K[1, 0, 1, 1]: -65}


def test_integer_bilinearity_and_adjoint_by_input_scatter():
    x = [j % 19 - 9 for j in range(len(X))]
    g = [j % 23 - 11 for j in range(len(G))]
    weights = [j % 29 - 14 for j in range(len(K))]
    dw = _toy_dw(x, g)
    # Start from input pixels and scatter towards output sites, reversing the shift.
    y, dx = [0] * len(G), [0] * len(X)
    for (n, i, r, c), a in X.items():
        for o, row, col in product(range(O), range(3), range(3)):
            b = G.get((n, o, r + 1 - row, c + 1 - col))
            if b is not None:
                weight = weights[K[o, i, row, col]]
                y[b] += x[a] * weight
                dx[a] += g[b] * weight

    def dot(a, b):
        return sum(u * v for u, v in zip(a, b, strict=True))

    assert dot(weights, dw) == dot(g, y) == dot(x, dx) != 0
    for contract, values in ((lambda z: _toy_dw(z, g), x), (lambda z: _toy_dw(x, z), g)):
        other = values[::-1]
        mixed = [2 * a - 3 * b for a, b in zip(values, other, strict=True)]
        assert contract(mixed) == [2 * a - 3 * b for a, b in zip(dw, contract(other), strict=True)]


def _compaction_pairs(nodes):
    """Bottom up, reading one shared level before writing the next."""
    while len(nodes) > 1:
        parents = []
        for t in range(len(nodes) // 2):
            left, right = nodes[2 * t], nodes[2 * t + 1]
            yield left, right
            parents.append((left[0], right[1]))
        nodes = parents


def _bisect_pairs(lo, hi, width):
    """Top down, split the required leaf interval without any thread indices."""
    if hi - lo == width:
        return
    mid = (lo + hi) // 2
    yield (lo, mid), (mid, hi)
    yield from _bisect_pairs(lo, mid, width)
    yield from _bisect_pairs(mid, hi, width)


def test_tile_and_root_pairs_by_integer_intervals():
    # Shape arithmetic only. No dense tensor or summand array.
    length, tile = 32 * 56 * 56, 1024
    padded = 1 << (length - 1).bit_length()
    count = padded // tile
    assert divmod(length, tile) == (98, 0)
    assert count == 128
    for block in (0, 97, 98, count - 1):
        base = block * tile
        nodes = [(base + 4 * t, base + 4 * t + 4) for t in range(256)]
        assert sorted(_compaction_pairs(nodes)) == sorted(_bisect_pairs(base, base + tile, 4))

    rows = (0, 1, 16 * 48 * 9 - 1)
    partial = {k * count + b: (k, (b * tile, (b + 1) * tile))
               for k in rows for b in range(count)}
    expected = sorted(_bisect_pairs(0, padded, tile))
    root_threads = 128
    for k in rows:
        reads = [partial[k * root_threads + t] for t in range(root_threads)]
        assert all(row == k for row, _ in reads)
        roots = [interval for _, interval in reads]
        assert sorted(_compaction_pairs(roots)) == expected

    # Exchange full subtrees. All leaves and lower pairings survive, but a
    # high-level join changes even if exact arithmetic gives the same sum.
    swapped = roots[32:64] + roots[:32] + roots[64:]
    assert sorted(swapped) == sorted(roots)
    assert sorted(_compaction_pairs(swapped)) != expected


def _f32(x):
    return struct.unpack(">f", struct.pack(">f", x))[0]


def test_discriminating_scalar_witnesses():
    # All pre-rounding operations below are exact in binary64. No input recipe.
    big, small = 32.0, 3 * 2.0**-22
    a, b, c, d = big, small, -big, small
    adjacent = _f32(_f32(a + b) + _f32(c + d))
    serial = _f32(_f32(_f32(a + b) + c) + d)
    half_stride = _f32(_f32(a + c) + _f32(b + d))
    assert (adjacent, serial, half_stride) == (0, small, 2 * small)

    ulp = 2.0**-20
    assert _f32(14 + ulp / 2) == 14
    assert _f32(14 + ulp + ulp / 2) == 14 + 2 * ulp
    exact_product = (1 + 2.0**-13) * (1 - 2.0**-13)
    assert _f32(_f32(exact_product) - 1) == 0
    assert _f32(exact_product - 1) == -(2.0**-26)  # fused

    normal, unit = 2.0**-126, 2.0**-149
    assert _f32(normal * (3 * 2.0**-24)) == 2 * unit  # flushing would give zero
    assert _f32(_f32(unit) + _f32(unit)) == 2 * unit
    negative_zero = _f32(-normal * 2.0**-24)
    assert struct.pack(">f", negative_zero) == bytes.fromhex("80000000")
    assert struct.pack(">f", negative_zero + 0.0) == bytes(4)  # extra zero parent
