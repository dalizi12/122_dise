# 122_dise - Fill Transparent Background

该插件提供一个 ComfyUI 自定义节点：输入带透明通道（RGBA）的图像，自动识别透明区域，并用指定背景色进行填充合成，输出无透明通道的 RGB 图像。

## 功能

- 支持输入 `IMAGE` 张量为 `RGBA/RGB/灰度`（推荐 RGBA）。
- 自动读取 Alpha 透明度并与背景色进行合成填充。
- 背景色支持：十六进制（`#RRGGBB`/`#RGB`/`#RRGGBBAA`）、RGB 元组（`255,0,0` / `(255,0,0)` / `rgb(255,0,0)`）、颜色名称（`white`/`black`/`red` 等）。
- 预设背景色下拉选项 + `bg_color` 自定义输入。
- 通过 `feather_radius` 对 Alpha 做柔化，减少边缘锯齿与硬边。
- 输入校验与错误提示：形状、通道、参数范围、颜色解析失败等。

## 安装

将整个 `122_dise` 文件夹放到 ComfyUI 的 `custom_nodes` 目录下，重启 ComfyUI。

本节点不额外引入第三方依赖（使用 ComfyUI 自带的 `torch/numpy/Pillow`）。

## 节点

### 122_dise Fill Transparent Background

**输入**

- `image`：`IMAGE`，形状 `[B,H,W,C]`，推荐 `C=4`（RGBA）。
- `mask`（可选）：`MASK`，形状 `[B,H,W]`。当输入 `image` 不含 Alpha（如普通 `Load Image` 的 RGB 输出）时，可用该遮罩表示透明区域（会按 `alpha = 1 - mask` 合成）。
- `bg_preset`：背景色预设：`custom/white/black/gray/red/green/blue`。
- `bg_color`：自定义背景色字符串（当 `bg_preset=custom` 时使用）。
- `alpha_threshold`：透明阈值（0~1）。当 alpha 小于等于该阈值时会被视为完全透明。
- `feather_radius`：羽化半径（>=0）。对 alpha 做高斯模糊以平滑边缘。
- `alpha_erode`：边缘收缩像素（0~16）。用于去除导出 PNG 时产生的彩边/晕边，可配合 `feather_radius` 使用。
- `snap_opaque`：不透明吸附阈值（0~1）。当原始 alpha >= 该值时强制视为完全不透明，用于避免整图被轻微透明度影响而整体偏色。

**输出**

- `image_rgb`：`IMAGE`，形状 `[B,H,W,3]`，范围 `0~1`，已合成背景、无透明通道。

## 使用建议

- 如果输入图像边缘出现浅色/深色边缘，可适当增加 `feather_radius`（例如 `1.0 ~ 3.0`）。
- 如果存在非常轻微的半透明噪点，可提高 `alpha_threshold`（例如 `0.01 ~ 0.05`）以强制清理。

## 示例

典型工作流：

`Load Image (RGBA)` → `122_dise Fill Transparent Background` → `Save Image`
