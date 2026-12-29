"""D-471 spatial control and fixed algebra checks. No scenes or fitted weights."""

from contextlib import contextmanager
from math import exp, log1p, pi, sin, sqrt
from typing import NamedTuple

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

FIXTURE_SEED = 471293


def _block(inputs, width):
    return nn.Sequential(
        nn.Conv2d(inputs, width, 3, padding=1, dtype=torch.float32), nn.ReLU(),
        nn.Conv2d(width, width, 3, padding=1, dtype=torch.float32), nn.ReLU(),
    )


class UNet(nn.Module):
    """One channel in electrons, one signed logit per pixel."""

    def __init__(self, channels, observation):
        super().__init__()
        o = observation
        sky = o['seconds'] * o['scale_arcsec']**2 * 10**(0.4 * (o['zp'] - o['sky_mag_arcsec2']))
        self.sigma = sqrt(sky + o['read_e']**2)
        self.encoder = nn.ModuleList(_block(i, w) for i, w in zip([1, *channels], channels))
        self.decoder = nn.ModuleList(
            _block(i + w, w) for i, w in zip(channels[:0:-1], channels[-2::-1])
        )
        self.head = nn.Conv2d(channels[0], 1, 1, dtype=torch.float32)

    def forward(self, counts):
        x = torch.asinh(counts / self.sigma)
        skips = []
        for level in self.encoder:
            if skips:
                x = F.max_pool2d(x, 2)
            x = level(x)
            skips.append(x)
        skips.pop()
        for level, skip in zip(self.decoder, reversed(skips)):
            x = F.interpolate(x, scale_factor=2, mode='bilinear', align_corners=False)
            x = level(torch.cat((x, skip), dim=1))
        return self.head(x)[:, 0]


def sample_logits(pixels, grid, scale):
    """Bilinear sampling of [batch, row, column] at (x, y) in arcseconds."""
    h, w = pixels.shape[-2:]
    x, y = grid.double().unbind(1)
    x, y = x / scale + (w - 1) / 2, y / scale + (h - 1) / 2
    if not ((x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)).all():
        raise ValueError('grid outside pixel centres')
    col, row = x.long().clamp_max(w - 2), y.long().clamp_max(h - 2)
    dx, dy = (x - col).to(pixels.dtype), (y - row).to(pixels.dtype)
    top = torch.lerp(pixels[:, row, col], pixels[:, row, col + 1], dx)
    bottom = torch.lerp(pixels[:, row + 1, col], pixels[:, row + 1, col + 1], dx)
    return torch.lerp(top, bottom, dy)


def pixel_disk(truth, size, scale, radius):
    """Closed disk on raw detector pixel centres around each continuous (x, y)."""
    axis = torch.arange(size, device=truth.device, dtype=torch.float64)
    axis = (axis - (size - 1) / 2) * scale
    dx, dy = (axis - truth.double()[:, :, None]).unbind(1)
    return dy[:, :, None].square() + dx[:, None, :].square() <= radius**2


def _disk_loss(injected, smooth, positive):
    """Pool all raw pixels across the batch. Every smooth pixel is negative."""
    pos = F.softplus(-injected).masked_fill(~positive, 0).sum() / positive.sum()
    neg = F.softplus(injected).masked_fill(positive, 0).sum() + F.softplus(smooth).sum()
    return (pos + neg / (smooth.numel() + (~positive).sum())) / 2


def _grid_masks(grid, truth, radius, tolerance):
    d2 = (grid.double() - truth.double()[:, None, :]).square().sum(-1)
    nearest, target = d2.min(1)
    outside = d2 > tolerance**2
    if not torch.isfinite(d2).all() or (nearest > radius**2).any():
        raise ValueError('invalid geometry or nearest site outside disk')
    if not outside.any(1).all():
        raise ValueError('empty outside set')
    return outside, target


class Losses(NamedTuple):
    disk: torch.Tensor
    auxiliary: dict[str, torch.Tensor]
    indices: dict[str, torch.Tensor]

    def total(self, arm):
        return self.disk if arm == 'disk' else self.disk + self.auxiliary[arm]


def spatial_losses(injected, smooth, grid, truth, spec):
    """All arms from [batch, row, column] logits. Adjacent rows form one block."""
    obs, learn = spec['physics']['observation'], spec['learning']
    n, scale = obs['crop'], obs['scale_arcsec']
    radius = scale * learn['disk_radius_pixels']
    if (injected.ndim != 3 or injected.shape[1:] != (n, n) or smooth.shape != injected.shape
            or not len(injected) or len(injected) % 2 or truth.shape != (len(injected), 2)):
        raise ValueError('expected complete blocks of raw crop logits and (x, y) truth')
    if not torch.isfinite(injected).all() or not torch.isfinite(smooth).all():
        raise ValueError('nonfinite logit')

    positive = pixel_disk(truth, n, scale, radius)
    if not positive.flatten(1).any(1).all():
        raise ValueError('empty pixel disk')
    disk = _disk_loss(injected, smooth, positive)

    # Only the auxiliary terms use sampled logits.
    outside, target = _grid_masks(grid, truth, radius, spec['decision']['tolerance_arcsec'])
    z = sample_logits(injected, grid, scale)
    s = sample_logits(smooth.detach(), grid, scale)
    aux, indices = _auxiliary(z, s, outside, target, learn['margin'], learn['coefficient'])
    return Losses(disk, aux, indices)


def _auxiliary(z, s, outside, target, margin, coefficient):
    # Swap donors before applying the recipient mask. Argmax takes the first tie.
    with torch.no_grad():
        swapped = s.reshape(-1, 2, s.size(1)).flip(1).reshape_as(s)
        indices = {name: scores.masked_fill(~outside, -torch.inf).argmax(1)
                   for name, scores in [('rival', z), ('paired', s), ('swapped', swapped)]}

    # A masked reduction routes each derivative to just one site without scatter-add.
    sites = torch.arange(z.size(1), device=z.device)

    def selected(index):
        return torch.where(sites == index[:, None], z, 0.).sum(1)

    anchor = selected(target)
    penalty = {k: coefficient * F.softplus(margin + selected(j) - anchor).mean()
               for k, j in indices.items()}
    for arm in ('paired', 'swapped'):
        penalty[arm] = (penalty['rival'] + penalty[arm]) / 2
    return penalty, indices


def peaks(scores):
    """Keep the maximum for alarms. Only unique positive leaders locate."""
    if scores.ndim != 2 or not scores.numel() or not torch.isfinite(scores).all():
        raise ValueError("missing or nonfinite spatial scores")
    values, indices = scores.max(1)
    unique = (scores == values[:, None]).sum(1) == 1
    return values, torch.where(unique & (values > 0), indices, -1)


def _close(actual, reference):
    a = actual.detach().cpu().numpy()
    return bool(np.isfinite(a).all() and np.allclose(a, reference, atol=1e-8, rtol=1e-6))


def _check_algebra(learn, radius, tolerance, device, checks):
    def double(values):
        return torch.tensor(values, device=device, dtype=torch.float64)

    # Exact tolerance boundary, an equidistant target and tied rivals.
    xy = double([[0, 0], [.16, 0], [0, .30], [.5, 0], [.875, .125], [.875, -.125],
                 [.875, .15], [.625, 0]])
    outside, target = _grid_masks(xy, double([[0, 0], [.875, 0]]), radius, tolerance)
    targets = [0, 4]
    checks['outside_masks'] = outside.tolist() == [
        [False]*3 + [True]*5, [True]*4 + [False]*4]
    checks['nearest_tie'] = target.tolist() == targets

    injected = [[0, 1, 9, 2, -2, 2, -1, 0], [2, -1, 0, 3, 1, -2, 9, 8]]
    smooth = [[5, 4, 3, 1, 5, 5, 2, 0], [1, 5, 5, 5, 0, 3, -1, 1]]
    # Two fixed feature channels and a shared linear head. Differentiate only
    # this FP64 algebra, never CUDA pooling, upsampling or image interpolation.
    raw = double(injected + smooth)
    features = torch.stack((raw.relu(), (-raw).relu()), -1)
    weights = double([1, -1]).requires_grad_()
    z, s = (features * weights).sum(-1).chunk(2)
    margin, coefficient = learn['margin'], learn['coefficient']
    aux, indices = _auxiliary(z, s, outside, target, margin, coefficient)
    expected = {'rival': [3, 3], 'paired': [4, 1], 'swapped': [3, 0]}
    checks['recipient_and_ties'] = {k: v.tolist() for k, v in indices.items()} == expected

    # Independent scalar values and analytic head derivatives at those indices.
    gradients = {}
    for arm, nominations in expected.items():
        total, derivative = 0., np.zeros(2)
        for i, row in enumerate(injected):
            t = row[targets[i]]
            for j in (expected['rival'][i], nominations[i]):
                v = row[j]
                a = margin + v - t
                total += coefficient / 4 * log1p(exp(a))
                delta = np.array([max(v, 0) - max(t, 0), max(-v, 0) - max(-t, 0)])
                derivative += coefficient / 4 * delta / (1 + exp(-a))
        checks[f'{arm}_loss_fp64'] = _close(aux[arm], total)
        gradients[arm], = torch.autograd.grad(aux[arm], weights, retain_graph=True)
        checks[f'{arm}_gradient_fp64'] = _close(gradients[arm], derivative)
    diff = (gradients['paired'] - gradients['swapped']).square().sum()
    checks['distinct_gradients'] = bool(torch.isfinite(diff) & (diff > 0))

    maxima, winners = peaks(double([[0, -1], [2, 2], [-2, -1], [-1, 1]]))
    checks['positive_unique'] = (maxima.tolist() == [0, 2, -1, 1]
                                 and winners.tolist() == [-1, -1, -1, 1])


def _check_grid(spec, grid, radius, tolerance, device, checks):
    """Verify complete rings before applying the nearest-site coverage bound."""
    if (not isinstance(grid, np.ndarray) or grid.shape != (280, 2)
            or not np.issubdtype(grid.dtype, np.floating) or not np.isfinite(grid).all()):
        raise ValueError('expected 280 finite (x, y) positions')
    b = spec['baseline']
    step = b['subdivision']
    coarse = b['radii_arcsec']
    radii = np.interp(np.arange((len(coarse)-1)*step + 1) / step, np.arange(len(coarse)), coarse)
    n = b['angles'] * step
    angles = 2 * pi * np.arange(n) / n
    rings = radii[:, None, None] * np.stack((np.cos(angles), np.sin(angles)), axis=1)
    # Check membership and uniqueness while retaining the caller's index order.
    distances = np.linalg.norm(grid[:, None] - rings.reshape(-1, 2), axis=2)
    checks['fine_grid'] = bool(distances.shape == (280, 280)
                               and (distances.min(0) < 1e-8).all())
    lo, hi = spec['physics']['injection_radius_arcsec']
    gap = max(radii[0] - lo, hi - radii[-1], np.diff(radii).max() / 2)
    checks['coverage_bound'] = bool(gap**2 + 4*radii[-1]*hi*sin(pi/(2*n))**2 < radius**2)

    if not checks['fine_grid'] or not checks['coverage_bound']:
        raise ValueError('incomplete fine grid or insufficient disk coverage')
    sites = torch.tensor(grid.copy(), device=device, dtype=torch.float64)
    truth = np.array([[.7, -.03], [1.54, .04]])
    centres = torch.tensor(truth, device=device)
    outside, target = _grid_masks(sites, centres, radius, tolerance)
    dx, dy = (grid - truth[:, None, :]).transpose(2, 0, 1)
    d = np.hypot(dx, dy)
    checks['angular_wrap'] = (np.array_equal(outside.cpu(), d > tolerance)
                              and np.array_equal(target.cpu(), d.argmin(1)))

    _check_disk(spec, sites, centres, radius, checks)
    return sites


def _check_disk(spec, sites, centres, radius, checks):
    """Independent CPU double reference over both complete detector planes."""
    obs = spec['physics']['observation']
    device, truth = sites.device, centres.cpu().numpy()
    size, scale = obs['crop'], obs['scale_arcsec']
    row, col = np.indices((size, size)) - (size - 1) / 2
    positive = np.array([np.hypot(col*scale - x, row*scale - y) <= radius for x, y in truth])
    mask = pixel_disk(centres, size, scale, radius)
    checks['pixel_disks'] = np.array_equal(mask.cpu(), positive)
    injected, smooth = np.zeros((2, 2, size, size), dtype=np.float64)
    injected[0, 27, 36], injected[1, 28, 47] = 3, -2
    injected[0, 0, 0], smooth[1, 28, 47] = 9, 5
    negatives = np.concatenate((injected[~positive], smooth.ravel()))
    reference = (np.logaddexp(0, -injected[positive]).mean()
                 + np.logaddexp(0, negatives).mean()) / 2
    losses = spatial_losses(torch.tensor(injected, device=device), torch.tensor(smooth, device=device),
                            sites, centres, spec)
    checks['disk_cpu_fp64'] = _close(losses.disk, reference)


def _fixture_model(spec, device):
    # Only the default CPU Conv2d initializer consumes randomness. Restore its
    # state and copy the untrained FP32 parameters byte-for-byte to the device.
    with torch.random.fork_rng(devices=[]), torch.device('cpu'):
        torch.random.default_generator.manual_seed(FIXTURE_SEED)
        model = UNet(spec['learning']['channels'], spec['physics']['observation'])
    return model.eval().to(device)


@torch.inference_mode()
def _check_inference(spec, grid, checks):
    obs = spec['physics']['observation']
    n, scale = obs['crop'], obs['scale_arcsec']
    device = grid.device
    # A bilinear polynomial is reproduced exactly at off-centre physical sites.
    axis = (torch.arange(n, dtype=torch.float64, device=device) - (n - 1)/2) * scale
    x, y = axis[None, :], axis[:, None]
    sampled = sample_logits((2 + x - 3*y + x*y)[None], grid, scale)
    x, y = grid.cpu().numpy().T
    checks['resampling_fp64'] = _close(sampled[0], 2 + x - 3*y + x*y)

    model = _fixture_model(spec, device)
    a = torch.zeros((1, 1, n, n), dtype=torch.float32, device=device)
    b = torch.zeros_like(a)
    a[0, 0, 26, 36], a[0, 0, 27, 37] = -64, 128
    b[0, 0, 43, 26] = 256

    # Replay the FP32 sampling independently with CPU double linear weights.
    raw = model(a)
    single = sample_logits(raw, grid, scale)
    centres = (np.arange(n) - (n - 1)/2) * scale
    wx = np.maximum(0, 1 - np.abs(x[:, None] - centres)/scale)
    wy = np.maximum(0, 1 - np.abs(y[:, None] - centres)/scale)
    reference = np.einsum('kr,rc,kc->k', wy, raw[0].cpu().numpy(), wx)
    checks['resampling_fp32'] = _close(single[0], reference)

    def infer(crop):
        return sample_logits(model(crop), grid, scale)

    first, second = infer(a), infer(b)
    checks['untrained_fp32'] = (first.dtype == torch.float32 and first.shape == (1, 280)
                                and bool(torch.isfinite(first).all() & torch.isfinite(second).all())
                                and not torch.equal(first, second))

    def identical(left, right):
        return torch.equal(left.view(torch.int32), right.view(torch.int32))

    checks['repeat_single'] = identical(first, single)
    reverse = infer(b), infer(a)
    checks['permuted'] = identical(second, reverse[0]) and identical(first, reverse[1])


@contextmanager
def _deterministic(device):
    enabled = torch.are_deterministic_algorithms_enabled()
    warn = torch.is_deterministic_algorithms_warn_only_enabled()
    settings = []
    if device == 'cuda':
        cudnn, matmul = torch.backends.cudnn, torch.backends.cuda.matmul
        settings = [(cudnn, 'benchmark', False), (cudnn, 'deterministic', True)]
        if hasattr(cudnn, 'conv'):
            settings += [(backend, 'fp32_precision', 'ieee') for backend in (cudnn.conv, matmul)]
        else:
            settings += [(backend, 'allow_tf32', False) for backend in (cudnn, matmul)]
    saved = [(obj, key, getattr(obj, key)) for obj, key, _ in settings]
    try:
        torch.use_deterministic_algorithms(True)
        for obj, key, value in settings:
            setattr(obj, key, value)
        with torch.autocast(device, enabled=False):
            yield
    finally:
        torch.use_deterministic_algorithms(enabled, warn_only=warn)
        for obj, key, value in saved:
            setattr(obj, key, value)


def check_spatial(spec: dict, grid: np.ndarray, device: str = 'cpu') -> dict:
    """Check fixed algebra and untrained single-crop inference. Never fall back to CPU."""
    checks, violations = {}, []
    try:
        if device not in ('cpu', 'cuda') or (device == 'cuda' and not torch.cuda.is_available()):
            raise ValueError('unsupported or unavailable device')
        learn, sources = spec['learning'], spec['sources']
        if FIXTURE_SEED in (sources['training_seed'], sources['order_seed'], sources['master']):
            raise ValueError('fixture seed collision')
        obs = spec['physics']['observation']
        if obs['crop'] != 56 or learn['channels'] != [16, 32, 64, 128]:
            raise ValueError('unexpected D-471 crop or U-Net widths')
        radius = learn['disk_radius_pixels'] * obs['scale_arcsec']
        tolerance = spec['decision']['tolerance_arcsec']
        with _deterministic(device), torch.inference_mode(False), torch.enable_grad():
            sites = _check_grid(spec, grid, radius, tolerance, device, checks)
            _check_algebra(learn, radius, tolerance, device, checks)
            _check_inference(spec, sites, checks)
    except (KeyError, ValueError, IndexError, TypeError, RuntimeError, ArithmeticError) as exc:
        violations.append(f'{type(exc).__name__}: {exc}')
    violations.extend(name for name, passed in checks.items() if not passed)
    return {'passed': not violations, 'violations': violations, 'checks': checks,
            'device': device, 'fixture_seed': FIXTURE_SEED}
