"""The two P3 baseline architectures (decision D-030).

- "resnet18": torchvision ResNet-18, trained from scratch, first convolution changed to 1 input channel,
  3 outputs. A standard DeepLense baseline (e.g. the upstream domain-adaptation project's ResNet-18).
- "resnet18_pt": the same network started from torchvision's ImageNet weights (IMAGENET1K_V1). The first
  convolution's RGB filters are summed into one channel (as timm does for the ViT), the 1000-class head is
  replaced by 3 outputs. It makes the CNN and the transformer comparable (both pretrained).
- "vit_tiny": timm `vit_tiny_patch16_224` (about 5.7 M parameters), ImageNet-pretrained by default, with
  1 input channel (timm sums the pretrained RGB filters) and 3 outputs. Images are resized to 224 x 224
  inside the model, so both models take the same 150 x 150 input. Pretraining is used because vision
  transformers trained from scratch on a few tens of thousands of images do poorly, and upstream DeepLense
  transformer projects also start from pretrained timm models.

Inputs: (B, 1, H, W) float tensors, standardised by the training set's mean and std (see lenser.train).
"""

from __future__ import annotations

import hashlib

MODEL_NAMES = ("resnet18", "resnet18_pt", "vit_tiny")


def uses_pretrained(name: str, pretrained: bool) -> bool:
    """Whether build_model(name, pretrained=pretrained) starts from downloaded weights."""
    return bool(pretrained) and name in ("resnet18_pt", "vit_tiny")


def build_model(name: str, num_classes: int = 3, pretrained: bool = True):
    import torch.nn as nn
    import torch.nn.functional as F

    if name == "resnet18":
        import torchvision

        m = torchvision.models.resnet18(weights=None, num_classes=num_classes)
        m.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        return m
    if name == "resnet18_pt":
        import torchvision

        weights = torchvision.models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.resnet18(weights=weights)
        rgb = m.conv1.weight.detach()
        m.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        if pretrained:
            m.conv1.weight.data.copy_(rgb.sum(dim=1, keepdim=True))
        m.fc = nn.Linear(m.fc.in_features, num_classes)
        return m
    if name == "vit_tiny":
        import timm

        class ResizedViT(nn.Module):
            def __init__(self):
                super().__init__()
                self.vit = timm.create_model("vit_tiny_patch16_224", pretrained=pretrained,
                                             num_classes=num_classes, in_chans=1)

            def forward(self, x):
                if x.shape[-1] != 224 or x.shape[-2] != 224:
                    x = F.interpolate(x, size=(224, 224), mode="bilinear", align_corners=False)
                return self.vit(x)

        return ResizedViT()
    raise ValueError(f"unknown model {name!r}; choose from {MODEL_NAMES}")


def state_sha256(model) -> str:
    """Fingerprint of all weights (order of keys fixed), e.g. to record the starting weights."""
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def n_parameters(model) -> int:
    return int(sum(p.numel() for p in model.parameters()))
