"""D-179. Local evidence maps from a frozen feature pyramid, development only."""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


@torch.no_grad()
def encode(model, image, cond):
    """Last two early post-FiLM maps and the unchanged single-image decision."""
    if model.training:
        raise ValueError('encoder must be frozen in eval mode')
    features = []
    def capture(_, inputs):
        features.append(inputs[0])
    hooks = [layer.register_forward_pre_hook(capture) for layer in (model.net.layer2, model.net.layer3)]
    try:
        z = model(image, cond)
    finally:
        for h in hooks:
            h.remove()
    low, high = features
    return torch.cat([F.adaptive_avg_pool2d(low, high.shape[-2:]), high], 1), z


def change_target(expected, sigma, shape):
    """Soft target from the changed, blurred pixels, never from measured image noise.

    Input shape [lens, class, h, w]. The strength gate removes supervision
    continuously as the visible perturbation goes to zero. This is a proxy
    for change in image space, not a halo mask or a significance measure.
    """
    if expected.ndim != 4 or expected.shape[1] != 3 or (sigma <= 0).any():
        raise ValueError('invalid templates or scale')
    base = expected[:, :1]
    dif = (expected - base) / torch.sqrt(base.abs() + sigma.reshape(-1, 1, 1, 1).square())
    energy = F.adaptive_avg_pool2d(dif.square(), shape).flatten(2)
    total = energy.sum(-1, keepdim=True)
    return energy / (total + 1.)


class SpatialHead(nn.Module):
    """One local CDM and one vortex evidence field. Smooth is the reference."""
    def __init__(self, channels=192):
        super().__init__()
        self.readout = nn.Sequential(
            nn.Conv2d(channels, 48, 1), nn.GroupNorm(6, 48), nn.SiLU(),
            nn.Conv2d(48, 48, 3, padding=1), nn.GroupNorm(6, 48), nn.SiLU(),
            nn.Conv2d(48, 2, 1))
        nn.init.zeros_(self.readout[-1].weight)
        nn.init.zeros_(self.readout[-1].bias)

    def forward(self, x, z):
        maps = self.readout(x.float()).flatten(2)
        delta = torch.logsumexp(maps, dim=-1) - np.log(maps.shape[-1])
        return z + F.pad(delta, (1, 0)), maps


def auxiliary(maps, y, target):
    """Weighted location cross entropy. Smooth views and invisible changes have zero weight."""
    loc = maps[torch.arange(len(y), device=y.device), (y-1).clamp_min(0)]
    return -(target * F.log_softmax(loc, dim=-1)).sum(-1).mean()


def relocate(target, side, seed):
    """Control for the amount of auxiliary supervision using random cyclic shifts."""
    if target.shape[-1] != side**2:
        raise ValueError('expected square maps')
    rng = torch.Generator(device=target.device).manual_seed(seed)
    offsets = torch.randint(1, side**2, (len(target), 1), generator=rng, device=target.device)
    pos = torch.arange(side**2, device=target.device)
    idx = ((pos//side + offsets//side) % side)*side + (pos%side + offsets%side) % side
    return target.gather(1, idx)


def fit(features, logits, target, seed, epochs=8, batch_size=96, weight=.25):
    """Use the same initialization, optimizer and batch sequence for the three arms."""
    device = features.device
    torch.manual_seed(seed)
    start = SpatialHead(features.shape[1]).to(device)
    arms = {}
    history = {}
    n = len(features)
    if n % 3 or target.shape != (n, features.shape[-1]**2) or logits.shape != (n, 3):
        raise ValueError('unmatched triplets')
    labels = torch.arange(n, device=device) % 3
    rolled = relocate(target, features.shape[-1], seed+1)
    for arm, aux in [('unassisted', None), ('relocated', rolled), ('aligned', target)]:
        net = SpatialHead(features.shape[1]).to(device)
        net.load_state_dict(start.state_dict())
        opt = torch.optim.AdamW(net.parameters(), lr=.002, weight_decay=.01)
        schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
        gen = torch.Generator(device=device).manual_seed(seed+2)
        history[arm] = []
        for _ in range(epochs):
            total = torch.zeros(2, device=device)
            for ix in torch.randperm(n, device=device, generator=gen).split(batch_size):
                pred, maps = net(features[ix], logits[ix])
                ce = F.cross_entropy(pred, labels[ix])
                extra = auxiliary(maps, labels[ix], aux[ix]) if aux is not None else ce.new_zeros(())
                opt.zero_grad(set_to_none=True)
                (ce + weight*extra).backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(), 2., error_if_nonfinite=True)
                opt.step()
                total += len(ix)*torch.stack([ce.detach(), extra.detach()])
            history[arm].append((total/n).tolist())
            schedule.step()
        arms[arm] = net.eval()
    return arms, history
