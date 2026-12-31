"""Independent FP64 reference for the D-472 spatial contrast regressions.

The input stream must be repeatable. The three passes pool unlabelled pixel
statistics, factor weighted least-squares rows, then differentiate residuals
directly. No observation, feature map or design is retained across blocks.
"""

import math

import numpy as np
from scipy.linalg import solve_triangular
from scipy.ndimage import convolve1d


_CHANNELS = 24
_PARAMS = _CHANNELS + 1
_ARMS = ("disk", "rival", "swapped", "paired")
_OTHER = {"disk": "disk", "rival": "rival", "swapped": "paired", "paired": "swapped"}


def _finite(value):
    # In particular, compiled filters and linear algebra can bypass errstate.
    if not np.isfinite(value).all():
        raise ValueError("nonfinite D-472 reference input or intermediate")
    return value


def _array(value, ndim):
    if np.ma.isMaskedArray(value):
        raise ValueError("masked arrays cannot be silently converted to reference inputs")
    a = np.asarray(value)
    if a.ndim != ndim or not a.size or a.dtype.kind not in "fiu":
        raise ValueError("expected a nonempty real array with the specified dimensions")
    return _finite(a.astype(np.float64, copy=False))


def _positive(value):
    x = float(value)
    if not math.isfinite(x) or x <= 0:
        raise ValueError("expected a finite positive scale or weight")
    return x


def _sites(value):
    points = _array(value, 2)
    if points.shape[1] != 2:
        raise ValueError("sites must be (x, y) pairs in arcseconds")
    return points


def _channels(z, sigma):
    radius = math.ceil(6.0 * sigma)
    offsets = np.arange(-radius, radius + 1, dtype=np.float64)
    kernel = np.exp(-0.5 * (offsets / sigma) ** 2)
    kernel /= _positive(kernel.sum())
    across = _finite(convolve1d(z, kernel, axis=1, mode="reflect"))
    light = _finite(convolve1d(across, kernel, axis=0, mode="reflect"))

    # Symmetric padding repeats the end pixel, matching half-sample reflection.
    pad = np.pad(light, 1, mode="symmetric")
    left, right = pad[1:-1, :-2], pad[1:-1, 2:]
    up, down = pad[:-2, 1:-1], pad[2:, 1:-1]
    gx = (right - left) * (0.5 * sigma)
    gy = (down - up) * (0.5 * sigma)
    scale2 = _positive(sigma * sigma)
    xx = ((right - light) + (left - light)) * scale2
    yy = ((down - light) + (up - light)) * scale2
    xy = ((pad[2:, 2:] - pad[2:, :-2]) - (pad[:-2, 2:] - pad[:-2, :-2])) * (0.25 * scale2)
    trace = xx + yy
    # The traceless Hessian has diagonal entries d and -d and off-diagonal xy.
    d = (xx - yy) * 0.5
    residual = z - light
    return (light, np.abs(residual), residual**2, gx**2 + gy**2,
            trace, trace**2, 2.0 * (d**2 + xy**2),
            d * (gx**2 - gy**2) + 2.0 * xy * gx * gy)


@np.errstate(over="raise", invalid="raise", divide="raise")
def features(image, spec, alt):
    """Map one anonymous H by W electron array to H by W by 24 raw channels."""
    electrons = _array(image, 2)
    obs = spec["physics"]["observation"]
    pitch = _positive(obs["scale_arcsec"])
    seconds = _positive(obs["seconds"])
    exponent = 0.4 * (float(obs["zp"]) - float(obs["sky_mag_arcsec2"]))
    read = float(obs["read_e"])
    if not math.isfinite(exponent) or not math.isfinite(read) or read < 0:
        raise ValueError("invalid sky or read noise")
    variance = _positive(seconds * pitch**2 * 10.0**exponent + read**2)
    z = np.arcsinh(electrons / math.sqrt(variance))
    width = _positive(obs["fwhm_arcsec"]) / (pitch * math.sqrt(8.0 * math.log(2.0)))
    scales = _array(alt["scales_psf_sigma"], 1)
    if scales.shape != (3,) or alt["channels_per_scale"] != 8:
        raise ValueError("expected three sets of eight features")
    planes = []
    for factor in scales:
        planes.extend(_channels(z, _positive(width * factor)))
    return _finite(np.stack(planes, axis=-1))


@np.errstate(over="raise", invalid="raise", divide="raise")
def geometry(truth, sites, spec):
    """Return the closed pixel disk, first nearest site and strict outside mask."""
    origin = _array(truth, 1)
    if origin.shape != (2,):
        raise ValueError("expected a single continuous (x, y) position")
    grid = _sites(sites)
    obs = spec["physics"]["observation"]
    pitch = _positive(obs["scale_arcsec"])
    size = obs["crop"]
    axis = (np.arange(size, dtype=np.float64) - (size - 1) / 2.0) * pitch
    radius2 = _positive(pitch * _positive(spec["learning"]["disk_radius_pixels"])) ** 2
    tolerance2 = _positive(spec["decision"]["tolerance_arcsec"]) ** 2
    pixel2 = (axis[None, :] - origin[0]) ** 2 + (axis[:, None] - origin[1]) ** 2
    disk = pixel2 <= radius2
    distances2 = ((grid - origin) ** 2).sum(axis=1)
    nearest = int(np.argmin(distances2))
    outside = distances2 > tolerance2
    if not disk.any() or distances2[nearest] > radius2 or outside[nearest] or not outside.any():
        raise ValueError("empty disk, uncovered target or invalid outside set")
    return disk, nearest, outside


@np.errstate(over="raise", invalid="raise", divide="raise")
def sample(field, sites, spec):
    """Bilinearly sample H by W by C values at physical (column, row) sites."""
    values = _array(field, 3)
    height, width, _ = values.shape
    pitch = _positive(spec["physics"]["observation"]["scale_arcsec"])
    last = np.array([width - 1, height - 1])
    coords = _sites(sites) / pitch + last * 0.5
    if np.any(coords < 0.0) or np.any(coords > last):
        raise ValueError("site outside the pixel centres")
    lo = np.floor(coords).astype(np.intp)
    x0, y0 = lo.T
    x1, y1 = np.minimum(lo + 1, last).T
    dx, dy = (coords - lo).T[:, :, None]
    top = (1.0 - dx) * values[y0, x0] + dx * values[y0, x1]
    bottom = (1.0 - dx) * values[y1, x0] + dx * values[y1, x1]
    return _finite((1.0 - dy) * top + dy * bottom)


def _stream(blocks, sites, spec, alt):
    size = spec["physics"]["observation"]["crop"]
    for images, truth in blocks:
        images = _array(images, 4)
        truth = _array(truth, 2)
        if images.shape != (2, 2, size, size) or truth.shape != (2, 2):
            raise ValueError("expected two recipients with smooth and injected crops")
        masks = [geometry(position, sites, spec) for position in truth]
        fields = np.empty((*images.shape, _CHANNELS), dtype=np.float64)
        for recipient in range(2):
            for kind in range(2):
                fields[recipient, kind] = features(images[recipient, kind], spec, alt)
        yield fields, masks


def _compress(*pieces):
    """Retain only R. When present the response is the final column."""
    rows = _finite(np.vstack(pieces))
    return _finite(np.linalg.qr(rows, mode="r"))


def _spectrum(r, nrows):
    singular = _finite(np.linalg.svd(r, compute_uv=False))
    # Default dense SVD rank threshold, using the original design dimensions.
    tol = singular[0] * (max(nrows, r.shape[1]) * np.finfo(np.float64).eps)
    return singular, int(np.count_nonzero(singular > tol))


def _pool(stream):
    """Merge centred block scatters by QR, without forming a Gram matrix."""
    count = positive = injections = 0
    mean = np.zeros(_CHANNELS)
    r = np.empty((0, _CHANNELS))
    duplicates = [(i, j) for i in range(_CHANNELS) for j in range(i)]
    for fields, masks in stream:
        rows = fields.reshape(-1, _CHANNELS)
        duplicates = [(i, j) for i, j in duplicates if np.array_equal(rows[:, i], rows[:, j])]
        n = len(rows)
        total = count + n
        # Correct the first mean with the small residuals. Using a particular
        # pixel as the origin can lose precision when that pixel is an outlier.
        local = rows.mean(axis=0)
        local += (rows - local).mean(axis=0)
        delta = local - mean
        # This one row accounts for the displacement of both old and new means.
        correction = math.sqrt(count * n / total) * delta
        r = _compress(r, rows - local, correction[None, :])
        mean += delta * (n / total)
        count = total
        positive += sum(int(disk.sum()) for disk, _, _ in masks)
        injections += len(masks)
    if not 0 < positive < count:
        raise ValueError("both pixel classes are required")
    if duplicates:
        raise ValueError(f"duplicate raw feature channels {duplicates}")
    std = _finite(np.hypot.reduce(r, axis=0) / math.sqrt(count))
    if np.any(std <= 0):
        raise ValueError("constant feature channel")
    # Column scaling commutes with the orthogonal reduction. Expose both
    # ratios so the caller can enforce its rank cut independently of the
    # conventional numerical rank and without squaring the singular values.
    raw, rank = _spectrum(r, count)
    standardized, _ = _spectrum(_finite(r / std), count)
    summary = dict(mean=_finite(mean), std=std, rank=rank,
                   raw_ratio=float(_finite(raw[-1] / raw[0])),
                   standardized_ratio=float(_finite(standardized[-1] / standardized[0])))
    return summary, (count - positive, positive, injections)


def _standardized(stream, mean, std, counts):
    negatives = positives = injections = 0
    for fields, masks in stream:
        fields -= mean
        fields /= std
        disk = np.zeros(fields.shape[:-1], dtype=bool)
        for i, (positive, _, _) in enumerate(masks):
            disk[i, 1] = positive
        hits = int(disk.sum())
        positives += hits
        negatives += disk.size - hits
        injections += len(masks)
        yield _finite(fields), disk, masks
    if (negatives, positives, injections) != counts:
        raise ValueError("block stream is exhausted or changed between passes")


def _contrast_rows(difference, margin, weight):
    # Neither a constant intercept nor a centring offset survives a contrast.
    rows = np.empty((len(difference), _PARAMS + 1))
    rows[:, 0] = 0.0
    rows[:, 1:-1] = difference
    rows[:, -1] = margin
    return rows * math.sqrt(weight)


def _fit(stream, sites, spec, alt, counts):
    negatives, positives, injections = counts
    margin = _positive(spec["learning"]["margin"])
    coefficient = _positive(spec["learning"]["coefficient"])
    factors = {arm: np.empty((0, _PARAMS + 1)) for arm in _ARMS}
    nrows = {arm: negatives + positives + _CHANNELS for arm in _ARMS}

    for fields, disk, masks in stream:
        # Pixel order is recipient, twin, row, column. All arms share this QR.
        pixels = np.empty((disk.size, _PARAMS + 1))
        pixels[:, 0] = 1.0
        pixels[:, 1:-1] = fields.reshape(-1, _CHANNELS)
        pixels[:, -1] = np.where(disk.ravel(), 1.0, -1.0)
        denominators = np.where(disk.ravel(), positives, negatives)
        pixels *= np.sqrt(0.5 / denominators)[:, None]
        common = _compress(pixels)
        maps = [[sample(field, sites, spec) for field in twins] for twins in fields]
        terms = {arm: [] for arm in _ARMS}
        for i, (_, t, outside) in enumerate(masks):
            injected = maps[i][1]
            a = injected[t] - injected[outside]
            weight = coefficient / (injections * len(a))
            terms["rival"].append(_contrast_rows(a, margin, weight))
            half = _contrast_rows(a, margin, weight / 2.0)
            for arm, donor in (("swapped", 1 - i), ("paired", i)):
                smooth = maps[donor][0]
                c = smooth[t] - smooth[outside]
                terms[arm].extend((half, _contrast_rows(a - c, margin, weight / 2.0)))
        for arm in _ARMS:
            factors[arm] = _compress(factors[arm], common, *terms[arm])
            nrows[arm] += sum(len(rows) for rows in terms[arm])

    # In standardized coordinates only the 24 slopes incur the ridge penalty.
    ridge = np.eye(_PARAMS, _PARAMS + 1)[1:] * math.sqrt(_positive(alt["ridge"]))
    arms = {}
    for arm in _ARMS:
        r = _compress(factors[arm], ridge)
        design = r[:_PARAMS, :_PARAMS]
        singular, rank = _spectrum(design, nrows[arm])
        if rank != _PARAMS:
            raise ValueError(f"rank deficient weighted design for {arm}")
        theta = _finite(solve_triangular(design, r[:_PARAMS, -1], lower=False))
        arms[arm] = {"theta": theta, "singular": singular}
    return arms


def _direct(stream, sites, spec, alt, counts, arms):
    """Evaluate each loss at all four fits and the probe using pixel scores."""
    negatives, positives, injections = counts
    probe = np.arange(1, _PARAMS + 1, dtype=np.float64) / _PARAMS
    points = np.column_stack([arms[name]["theta"] for name in _ARMS] + [probe])
    ridge = _positive(alt["ridge"])
    margin = _positive(spec["learning"]["margin"])
    coefficient = _positive(spec["learning"]["coefficient"])
    base = ridge * np.sum(points[1:] ** 2, axis=0)
    derivative = np.zeros_like(points)
    derivative[1:] = 2.0 * ridge * points[1:]
    # Accumulate the three unweighted contrast means before mixing them.
    penalties = {name: np.zeros_like(base) for name in _ARMS[1:]}
    gradients = {name: np.zeros_like(points) for name in _ARMS[1:]}

    for fields, disk, masks in stream:
        x = fields.reshape(-1, _CHANNELS)
        # Keep every direct contraction independent of BLAS dispatch.
        scores = _finite(np.einsum("pi,ik->pk", x, points[1:], optimize=False))
        scores = _finite(scores + points[0])
        positive = disk.ravel()
        for keep, target, count in ((positive, 1.0, positives), (~positive, -1.0, negatives)):
            residual = scores[keep] - target
            base += np.sum(residual**2, axis=0) / (2 * count)
            derivative[0] += residual.sum(axis=0) / count
            product = _finite(np.einsum("pi,pk->ik", x[keep], residual, optimize=False))
            derivative[1:] += product / count

        # Interpolate actual score maps alongside their pixel derivatives.
        # This path never uses a QR row, triangular residual or normal equation.
        values = scores.reshape(*disk.shape, points.shape[1])
        table = np.empty((2, 2, len(sites), _CHANNELS + points.shape[1]))
        for i in range(2):
            for kind in range(2):
                joint = np.concatenate((fields[i, kind], values[i, kind]), axis=2)
                table[i, kind] = sample(joint, sites, spec)
        for i, (_, t, outside) in enumerate(masks):
            change = table[i, 1, t] - table[i, 1, outside]
            for term in penalties:
                contrast = change
                if term != "rival":
                    donor = i if term == "paired" else 1 - i
                    control = table[donor, 0]
                    contrast = change - (control[t] - control[outside])
                slope = contrast[:, :_CHANNELS]
                residual = contrast[:, _CHANNELS:] - margin
                penalties[term] += np.mean(residual**2, axis=0) / injections
                product = _finite(np.einsum("ji,jk->ik", slope, residual, optimize=False))
                gradients[term][1:] += 2.0 * product / (len(residual) * injections)

    for index, arm in enumerate(_ARMS):
        objective = base.copy()
        gradient = derivative.copy()
        if arm == "rival":
            objective += coefficient * penalties["rival"]
            gradient += coefficient * gradients["rival"]
        elif arm in ("paired", "swapped"):
            objective += 0.5 * coefficient * (penalties["rival"] + penalties[arm])
            gradient += 0.5 * coefficient * (gradients["rival"] + gradients[arm])
        _finite(objective)
        _finite(gradient)
        other = _ARMS.index(_OTHER[arm])
        arms[arm].update(
            objective=float(objective[index]),
            gradient=gradient[:, index].copy(),
            cross=gradient[:, other].copy(),
            probe_objective=float(objective[-1]),
            probe_gradient=gradient[:, -1].copy(),
        )


@np.errstate(over="raise", invalid="raise", divide="raise")
def solve(blocks, sites, spec, alt):
    """Fit the four arms on a repeatable sequence of (images, truth) blocks.

    Images are indexed by recipient and then smooth (0) or injected (1).
    Coefficients and gradients use standardized features, intercept first.
    Each cross gradient differentiates that arm at its counterpart's fit.
    The two rank diagnostics are smallest/largest singular value ratios of
    the centred pixel features before and after division by population std.
    """
    grid = _sites(sites)
    if grid.shape != (280, 2):
        raise ValueError("the fine grid must have 280 sites")
    summary, counts = _pool(_stream(blocks, grid, spec, alt))

    def standardized_blocks():
        stream = _stream(blocks, grid, spec, alt)
        return _standardized(stream, summary["mean"], summary["std"], counts)

    arms = _fit(standardized_blocks(), grid, spec, alt, counts)
    _direct(standardized_blocks(), grid, spec, alt, counts, arms)
    return {**summary, "arms": arms}
