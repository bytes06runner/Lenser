"""Independent single-thread CPU FP64 formulas for the D-471 U-Net primitives.

The caller sets the CPU thread limit. Each adjoint maps the supplied output
derivative back to its inputs at the given activations and weights.
"""

import torch

_MATRIX_ELEMENTS = 1 << 18  # 2 MiB of doubles


def _check(t, rank):
    if (not isinstance(t, torch.Tensor) or t.device.type != "cpu" or t.dtype != torch.float64
            or t.ndim != rank or not all(t.shape) or not torch.isfinite(t).all()):
        raise ValueError(f"expected a finite nonempty rank-{rank} CPU double tensor")


def _shape(kind, xs, w=None, b=None):
    if len(xs) != (2 if kind == "cat" else 1):
        raise ValueError("wrong input count")
    for x in xs:
        _check(x, 4)
    n, c, height, width = xs[0].shape
    if kind == "conv":
        _check(w, 4)
        out, channels, kh, kw = w.shape
        if channels != c or kh != kw or kh not in (1, 3):
            raise ValueError("expected matching 1x1 or 3x3 weights")
        if b is not None:
            _check(b, 1)
            if b.shape != (out,):
                raise ValueError("wrong bias size")
        return n, out, height, width
    if w is not None or b is not None:
        raise ValueError("only conv takes parameters")
    if kind == "cat":
        batch, skip, h, width_skip = xs[1].shape
        if (batch, h, width_skip) != (n, height, width):
            raise ValueError("incompatible skip")
        return n, c + skip, height, width
    if kind == "pool":
        if min(height, width) < 2:
            raise ValueError("empty pooling output")
        return n, c, height // 2, width // 2
    if kind == "up":
        return n, c, 2 * height, 2 * width
    if kind == "relu":
        return n, c, height, width
    raise ValueError(f"unknown primitive {kind!r}")


def _overlap(size, offset):
    # Cross-correlation reads input at output + offset. Skip the padded zeros.
    lo, hi = max(0, -offset), min(size, size - offset)
    return slice(lo + offset, hi + offset), slice(lo, hi)


def _shifts(x, w):
    """One kernel position at a time, without a full matrix of image patches."""
    n, c, height, width = x.shape
    k = w.size(2)
    # Bound both input and output row matrices, with a minimum of one image.
    step = max(1, _MATRIX_ELEMENTS // (height * width * max(c, w.size(0))))
    for i in range(k):
        sy, ty = _overlap(height, i - k // 2)
        for j in range(k):
            sx, tx = _overlap(width, j - k // 2)
            if sy.start == sy.stop or sx.start == sx.stop:
                continue
            kernel = w[:, :, i, j].contiguous()
            for start in range(0, n, step):
                batch = slice(start, start + step)
                src = (batch, slice(None), sy, sx)
                dst = (batch, slice(None), ty, tx)
                yield i, j, kernel, src, dst


def _rows(x):
    return x.movedim(1, -1).reshape(-1, x.size(1))


def _add_rows(block, rows):
    pixels = block.movedim(1, -1)
    pixels.add_(rows.reshape_as(pixels))


def _pool(x):
    """Scan in row-major order. A tied value keeps the earlier absolute index."""
    h, w = x.shape[-2:]
    rows = torch.arange(0, h - 1, 2, device=x.device)
    cols = torch.arange(0, w - 1, 2, device=x.device)
    base = rows[:, None] * w + cols
    best = x[..., :h-1:2, :w-1:2]
    index = base
    for i, j in ((0, 1), (1, 0), (1, 1)):
        candidate = x[..., i:h-1+i:2, j:w-1+j:2]
        take = candidate > best
        best = torch.where(take, candidate, best)
        index = torch.where(take, base + i*w + j, index)
    return best, index


@torch.no_grad()
def switches(kind, x):
    """Return the active ReLU mask or flattened within-plane pool winners."""
    _shape(kind, (x,))
    if kind == "relu":
        return x > 0
    if kind == "pool":
        return _pool(x)[1]
    raise ValueError("only relu and pool have switches")


def _up(x, axis):
    # Half-pixel centres give two interior points at 1/4 and 3/4 of each gap.
    x = x.movedim(axis, -1)
    y = x.new_empty((*x.shape[:-1], 2*x.size(-1)))
    y[..., 0] = x[..., 0]
    y[..., -1] = x[..., -1]
    left, right = x[..., :-1], x[..., 1:]
    y[..., 1:-1:2] = .75*left + .25*right
    y[..., 2::2] = .25*left + .75*right
    return y.movedim(-1, axis)


def _up_adjoint(dy, axis):
    dy = dy.movedim(axis, -1)
    dx = dy.new_zeros((*dy.shape[:-1], dy.size(-1)//2))
    # The two clamped endpoints coincide for a singleton input axis.
    dx[..., 0].add_(dy[..., 0])
    dx[..., -1].add_(dy[..., -1])
    left, right = dy[..., 1:-1:2], dy[..., 2::2]
    dx[..., :-1].add_(left, alpha=.75).add_(right, alpha=.25)
    dx[..., 1:].add_(left, alpha=.25).add_(right, alpha=.75)
    return dx.movedim(-1, axis)


@torch.no_grad()
def forward(kind, xs, w=None, b=None):
    """Evaluate one NCHW primitive. The optional convolution bias defaults to zero."""
    shape = _shape(kind, xs, w, b)
    x = xs[0]
    if kind == "conv":
        y = x.new_zeros(shape)
        for _, _, kernel, src, dst in _shifts(x, w):
            _add_rows(y[dst], _rows(x[src]) @ kernel.T)
        if b is not None:
            y.add_(b[None, :, None, None])
        return y
    if kind == "relu":
        return torch.where(x > 0, x, 0.)
    if kind == "pool":
        return _pool(x)[0]
    if kind == "up":
        return _up(_up(x, -2), -1)
    return torch.cat(xs, dim=1)


@torch.no_grad()
def backward(kind, xs, dy, w=None):
    """Return (input derivatives, weight derivative, bias derivative).

    For conv, passing absolute inputs, incoming derivative and weights yields
    the sums of absolute products for each reduction, including the bias sum.
    """
    shape = _shape(kind, xs, w)
    _check(dy, 4)
    if dy.shape != shape:
        raise ValueError("wrong output derivative shape")
    x = xs[0]
    if kind == "conv":
        dx, dw = x.new_zeros(x.shape), w.new_zeros(w.shape)
        for i, j, kernel, src, dst in _shifts(x, w):
            g = _rows(dy[dst])
            _add_rows(dx[src], g @ kernel)
            dw[:, :, i, j].add_(g.T @ _rows(x[src]))
        return (dx,), dw, dy.sum(dim=(0, 2, 3))
    if kind == "cat":
        c = x.size(1)
        return (dy[:, :c].clone(), dy[:, c:].clone()), None, None
    if kind == "relu":
        dx = torch.where(x > 0, dy, 0.)
    elif kind == "pool":
        # The windows are disjoint, so each destination is written at most once.
        index = _pool(x)[1]
        dx = x.new_zeros(x.shape)
        dx.flatten(2).scatter_(2, index.flatten(2), dy.flatten(2))
    else:
        dx = _up_adjoint(_up_adjoint(dy, -1), -2)
    return (dx,), None, None
