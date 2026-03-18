from __future__ import annotations

import re

import numpy as np
import torch
from PIL import Image, ImageColor


def tensor2pil_list(tensor: torch.Tensor) -> list[Image.Image]:
    if not isinstance(tensor, torch.Tensor):
        raise TypeError("image必须是torch.Tensor")
    if tensor.ndim != 4:
        raise ValueError("image张量必须为[B,H,W,C]")
    if tensor.shape[-1] not in (1, 3, 4):
        raise ValueError("image通道数必须为1/3/4")

    out: list[Image.Image] = []
    for i in range(tensor.shape[0]):
        img = tensor[i].detach().cpu().clamp(0, 1).numpy()
        img = (img * 255.0).round().astype(np.uint8)
        if img.shape[-1] == 1:
            out.append(Image.fromarray(img[:, :, 0], mode="L"))
        elif img.shape[-1] == 3:
            out.append(Image.fromarray(img, mode="RGB"))
        else:
            out.append(Image.fromarray(img, mode="RGBA"))
    return out


def pil2tensor(images: Image.Image | list[Image.Image]) -> torch.Tensor:
    def single(img: Image.Image) -> torch.Tensor:
        arr = np.array(img).astype(np.float32) / 255.0
        return torch.from_numpy(arr).unsqueeze(0)

    if isinstance(images, Image.Image):
        return single(images)
    return torch.cat([single(im) for im in images], dim=0)


_RGB_FUNC_RE = re.compile(r"^rgb\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)$", re.IGNORECASE)


def parse_rgb_color(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str):
        raise TypeError("bg_color必须是字符串")
    raw = value.strip().replace("，", ",")
    if not raw:
        raise ValueError("bg_color不能为空")

    m = _RGB_FUNC_RE.match(raw)
    if m:
        parts = [m.group(1), m.group(2), m.group(3)]
        rgb = [int(float(p)) for p in parts]
        if any(v < 0 or v > 255 for v in rgb):
            raise ValueError("RGB数值必须在0-255")
        return (rgb[0], rgb[1], rgb[2])

    if raw.startswith("(") and raw.endswith(")"):
        raw = raw[1:-1].strip()
    if "," in raw:
        parts = [p.strip() for p in raw.split(",")]
        if len(parts) == 3:
            rgb = [int(float(p)) for p in parts]
            if any(v < 0 or v > 255 for v in rgb):
                raise ValueError("RGB数值必须在0-255")
            return (rgb[0], rgb[1], rgb[2])

    try:
        rgb = ImageColor.getrgb(raw)
    except Exception as e:
        raise ValueError(f"无法解析颜色：{value}") from e
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]))

