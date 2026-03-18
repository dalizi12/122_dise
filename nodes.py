from __future__ import annotations

import numpy as np
import torch
from PIL import Image, ImageFilter

from .utils import parse_rgb_color, pil2tensor, tensor2pil_list


_PRESET_TO_COLOR: dict[str, str] = {
    "custom": "#ffffff",
    "white": "white",
    "black": "black",
    "gray": "gray",
    "red": "red",
    "green": "green",
    "blue": "blue",
}


class DiseFillTransparentBackground:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "bg_preset": (list(_PRESET_TO_COLOR.keys()), {"default": "custom"}),
                "bg_color": ("STRING", {"default": "#ffffff"}),
                "alpha_threshold": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01}),
                "feather_radius": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 32.0, "step": 0.1}),
            },
            "optional": {
                "mask": ("MASK",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image_rgb",)
    FUNCTION = "fill"
    CATEGORY = "122_ "

    def fill(
        self,
        image: torch.Tensor,
        bg_preset: str,
        bg_color: str,
        alpha_threshold: float,
        feather_radius: float,
        mask: torch.Tensor | None = None,
    ):
        if not isinstance(image, torch.Tensor):
            raise TypeError("image必须是torch.Tensor")
        if image.ndim != 4:
            raise ValueError("image张量必须为[B,H,W,C]")
        if image.shape[-1] not in (1, 3, 4):
            raise ValueError("image通道数必须为1/3/4")

        has_alpha_channel = image.shape[-1] == 4
        if (not has_alpha_channel) and mask is None:
            raise ValueError("输入image不包含Alpha且未连接mask。请连接【加载图像】的【遮罩】到本节点mask，或使用能输出RGBA的节点作为输入。")

        if mask is not None:
            if not isinstance(mask, torch.Tensor):
                raise TypeError("mask必须是torch.Tensor")
            if mask.ndim != 3:
                raise ValueError("mask张量必须为[B,H,W]")
            if mask.shape[0] not in (1, image.shape[0]):
                raise ValueError("mask的batch必须为1或与image一致")
        if not isinstance(alpha_threshold, (float, int)):
            raise TypeError("alpha_threshold必须是数字")
        if not (0.0 <= float(alpha_threshold) <= 1.0):
            raise ValueError("alpha_threshold必须在0-1")
        if not isinstance(feather_radius, (float, int)):
            raise TypeError("feather_radius必须是数字")
        if float(feather_radius) < 0:
            raise ValueError("feather_radius必须>=0")

        preset = _PRESET_TO_COLOR.get(str(bg_preset), None)
        if preset is None:
            raise ValueError(f"未知bg_preset: {bg_preset}")
        color_text = bg_color if bg_preset == "custom" else preset
        r, g, b = parse_rgb_color(color_text)

        pil_images = tensor2pil_list(image)
        out: list[Image.Image] = []
        thr_u8 = int(round(float(alpha_threshold) * 255.0))
        blur_radius = float(feather_radius)

        mask_np: np.ndarray | None = None
        if mask is not None:
            mask_np = mask.detach().cpu().to(dtype=torch.float32).clamp(0, 1).numpy()

        for i, pil_img in enumerate(pil_images):
            if pil_img.mode == "RGBA":
                rgba = pil_img
            elif pil_img.mode == "RGB":
                rgba = pil_img.convert("RGBA")
            elif pil_img.mode == "L":
                rgba = pil_img.convert("RGBA")
            else:
                rgba = pil_img.convert("RGBA")

            alpha = None
            if pil_img.mode == "RGBA":
                alpha = rgba.getchannel("A")
            elif mask_np is not None:
                m = mask_np[0] if mask_np.shape[0] == 1 else mask_np[i]
                if m.shape[0] != rgba.size[1] or m.shape[1] != rgba.size[0]:
                    raise ValueError("mask的H/W必须与image一致")
                a = (1.0 - m) * 255.0
                alpha = Image.fromarray(a.round().astype(np.uint8), mode="L")
            else:
                alpha = rgba.getchannel("A")
            if thr_u8 > 0:
                alpha_np = np.array(alpha, dtype=np.uint8)
                alpha_np = np.where(alpha_np <= thr_u8, 0, alpha_np).astype(np.uint8)
                alpha = Image.fromarray(alpha_np, mode="L")

            if blur_radius > 0:
                alpha = alpha.filter(ImageFilter.GaussianBlur(radius=blur_radius))

            rgba2 = rgba.copy()
            rgba2.putalpha(alpha)
            bg = Image.new("RGBA", rgba2.size, (r, g, b, 255))
            comp = Image.alpha_composite(bg, rgba2).convert("RGB")
            out.append(comp)

        out_tensor = pil2tensor(out).to(dtype=torch.float32).clamp(0, 1)
        if out_tensor.ndim != 4 or out_tensor.shape[-1] != 3:
            raise RuntimeError("输出RGB张量格式异常")
        return (out_tensor,)


NODE_CLASS_MAPPINGS = {
    "122_dise_fill_transparent_bg": DiseFillTransparentBackground,
}


NODE_DISPLAY_NAME_MAPPINGS = {
    "122_dise_fill_transparent_bg": "122_dise Fill Transparent Background",
}

