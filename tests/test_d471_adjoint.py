"""Tiny independent derivative checks on fresh arrays, with no model or data."""
from math import prod

import pytest
import torch
from torch.nn import functional as F

from lenser import d471_adjoint as adj


def _check(kind, xs, y, dy, w=None, b=None):
    """Only the test oracle uses native layers and automatic differentiation."""
    yy = adj.forward(kind, xs, w, b)
    dx, dw, db = adj.backward(kind, xs, dy, w)
    assert isinstance(dx, tuple) and len(dx) == len(xs)
    if w is None:
        assert dw is None and db is None
        params, grads = (), ()
    else:
        params, grads = (w, b), (dw, db)
    expected = torch.autograd.grad(y, xs + params, dy)
    for actual, target in zip((yy,) + dx + grads, (y,) + expected, strict=True):
        assert actual.dtype == torch.double and not actual.requires_grad
        torch.testing.assert_close(actual, target, rtol=1.e-13, atol=1.e-13)


@pytest.mark.parametrize("k,h,width", [(1, 3, 4), (3, 4, 5), (3, 1, 2)])
def test_conv_shifts_and_absolute_reductions(k, h, width):
    # Non-contiguous inputs, asymmetrical kernels and signed output derivatives.
    def values(shape):
        return ((torch.arange(prod(shape), dtype=torch.double)*5 % 19 - 9)/8).reshape(shape)

    x = values((2, 2, width, h)).transpose(2, 3)
    w = values((3, 2, k, k)).transpose(2, 3)
    b = torch.tensor([.75, -.25, .5], dtype=torch.double)
    dy = values((2, 3, width, h)).transpose(2, 3)
    for a, kernel, bias, g in ((x, w, b, dy), (x.abs(), w.abs(), b.abs(), dy.abs())):
        a.requires_grad_()
        kernel.requires_grad_()
        bias.requires_grad_()
        y = F.conv2d(a, kernel, bias, padding=k//2)
        _check("conv", (a,), y, g, kernel, bias)
    bare = adj.forward("conv", (x,), w)
    torch.testing.assert_close(bare, F.conv2d(x, w, padding=k//2))


def test_conv_accumulates_over_a_short_final_chunk(monkeypatch):
    # Two images fit in the first chunk. The last image must also contribute.
    monkeypatch.setattr(adj, "_MATRIX_ELEMENTS", 2*2*3*4)
    x = (torch.arange(36, dtype=torch.double).reshape(3, 1, 3, 4)/9).requires_grad_()
    w = (torch.arange(18, dtype=torch.double).reshape(2, 1, 3, 3)/5 - 1).requires_grad_()
    b = torch.tensor([.2, -.1], dtype=torch.double, requires_grad=True)
    y = F.conv2d(x, w, b, padding=1)
    dy = torch.arange(72, dtype=torch.double).reshape_as(y)/11 - 2
    _check("conv", (x,), y, dy, w, b)


def test_cancelling_products_leave_nonzero_bounds():
    x = torch.tensor([[[[2., 2.]]]], dtype=torch.double)
    w = torch.tensor([[[[3.]]], [[[-3.]]]], dtype=torch.double)
    dy = torch.tensor([[[[1., -1.]], [[1., -1.]]]], dtype=torch.double)
    (dx,), dw, db = adj.backward("conv", (x,), dy, w)
    assert all(torch.count_nonzero(v) == 0 for v in (dx, dw, db))
    (dx,), dw, db = adj.backward("conv", (x.abs(),), dy.abs(), w.abs())
    assert (dx == 6).all() and (dw == 4).all() and (db == 2).all()


def test_pool_first_ties_absolute_indices_and_dropped_edges():
    plane = torch.tensor([[2, 2, -4, -2, 80],
                          [2, 1, -2, -2, 81],
                          [0, 1, 3, 4, 82],
                          [5, 5, 2, 6, 83],
                          [90, 91, 92, 93, 94]], dtype=torch.double)
    x = torch.stack((plane, -plane, plane.T, -plane.T)).reshape(2, 2, 5, 5).requires_grad_()
    y, index = F.max_pool2d(x, 2, stride=2, return_indices=True)
    chosen = adj.switches("pool", x)
    assert chosen.dtype == torch.int64 and torch.equal(chosen, index)
    assert chosen[0, 0].tolist() == [[0, 3], [15, 18]]
    dy = torch.arange(-8, 8, dtype=torch.double).reshape_as(y)
    _check("pool", (x,), y, dy)


def test_relu_zero_is_inactive():
    x = torch.tensor([[[[-2., -0., 0., 3.]]]], dtype=torch.double, requires_grad=True)
    mask = adj.switches("relu", x)
    assert mask.dtype == torch.bool and mask.flatten().tolist() == [False, False, False, True]
    _check("relu", (x,), F.relu(x), torch.tensor([[[[1., -2., 3., -4.]]]], dtype=torch.double))


@pytest.mark.parametrize("h,width", [(2, 3), (1, 4), (3, 1), (1, 1)])
def test_up_half_pixel_edges_and_adjoint(h, width):
    x = (torch.arange(4*h*width, dtype=torch.double).reshape(2, 2, h, width)/7 - 1).requires_grad_()
    y = F.interpolate(x, scale_factor=2, mode="bilinear", align_corners=False)
    dy = (torch.arange(y.numel(), dtype=torch.double).reshape_as(y) % 11 - 5)/3
    _check("up", (x,), y, dy)


def test_cat_preserves_upsampled_then_skip_order():
    up = torch.arange(12, dtype=torch.double).reshape(1, 2, 2, 3).requires_grad_()
    skip = torch.full((1, 1, 2, 3), -3., dtype=torch.double, requires_grad=True)
    y = torch.cat((up, skip), dim=1)
    dy = torch.arange(18, dtype=torch.double).reshape(1, 3, 2, 3) - 7
    _check("cat", (up, skip), y, dy)


def test_reject_wrong_precision_geometry_and_nonfinite_values():
    x = torch.ones(1, 1, 2, 2, dtype=torch.double)
    with pytest.raises(ValueError):
        adj.forward("relu", (x.float(),))
    with pytest.raises(ValueError):
        adj.forward("conv", (x,), w=x)
    with pytest.raises(ValueError):
        adj.forward("cat", (x, x[..., :1]))
    with pytest.raises(ValueError):
        adj.backward("up", (x,), x)
    with pytest.raises(ValueError):
        adj.backward("relu", (x,), x * float("inf"))
    with pytest.raises(ValueError):
        adj.switches("pool", x * float("nan"))
