#!/usr/bin/env python3
"""
make_example.py — render a "this is what success looks like" reference image
for a watercolor foundation exercise.

The coach calls this each week when writing a lesson brief, so every lesson
folder gets an example.png showing the target result.

Usage:
    python3 make_example.py <type> <output_path> [--hue H] [--hue2 H2] [--title "..."]

Types:
    flat_wash        three even rectangles: light / medium / dark of one hue
    graded_wash      smooth dark -> light vertical gradient
    variegated_wash  two hues blending wet-in-wet across one field
    value_scale      five steps from light to dark of one hue
    color_wheel      twelve-hue wheel (for mixing / temperature lessons)
    edge_study       one shape showing a hard edge vs a soft edge

--hue / --hue2 are 0-360 degrees on the color wheel (default 210 = blue, 30 = orange).

These are intentionally clean digital targets. They show the *result* to aim
for (evenness, smoothness, value range), not the brushwork — your job is to get
there with paint.

Requires: pillow, numpy
"""
import sys
import argparse
import colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1000, 700
MARGIN = 70


def hue_rgb(hue_deg, sat=0.65, val=0.85):
    r, g, b = colorsys.hsv_to_rgb((hue_deg % 360) / 360.0, sat, val)
    return np.array([r, g, b]) * 255.0


def paper(w=W, h=H):
    """Warm off-white paper with faint fibre texture."""
    base = np.ones((h, w, 3)) * np.array([252, 250, 244])
    noise = np.random.normal(0, 3.2, (h, w, 1))
    return base + noise


def grain(arr, amount=4.0):
    """Add subtle granulation so a flat area doesn't look like dead vector fill."""
    n = np.random.normal(0, amount, (arr.shape[0], arr.shape[1], 1))
    return arr + n


def finish(arr, path, title=None):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    if title:
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        except Exception:
            font = ImageFont.load_default()
        draw.text((MARGIN, 24), title, fill=(70, 70, 70), font=font)
    img.save(path)
    print(f"wrote {path}")


def card(arr, x0, y0, x1, y1, color, soft_edge=False):
    """Paint a rectangle of `color` (rgb array) with watercolour-ish edges."""
    h, w = arr.shape[:2]
    mask = np.zeros((h, w))
    mask[y0:y1, x0:x1] = 1.0
    if soft_edge:
        m = Image.fromarray((mask * 255).astype(np.uint8))
        m = m.filter(ImageFilter.GaussianBlur(18))
        mask = np.asarray(m) / 255.0
    else:
        m = Image.fromarray((mask * 255).astype(np.uint8))
        m = m.filter(ImageFilter.GaussianBlur(1.5))  # tiny softening, not vector-hard
        mask = np.asarray(m) / 255.0
    layer = np.ones_like(arr) * color
    layer = grain(layer, 3.0)
    mask = mask[:, :, None]
    return arr * (1 - mask) + layer * mask


def flat_wash(hue, **k):
    arr = paper()
    top, bot = 150, 560
    width = (W - 2 * MARGIN - 2 * 40) // 3
    vals = [0.92, 0.78, 0.55]  # light, medium, dark (value, lower = darker)
    sats = [0.45, 0.6, 0.72]
    x = MARGIN
    for v, s in zip(vals, sats):
        color = hue_rgb(hue, sat=s, val=v)
        arr = card(arr, x, top, x + width, bot, color)
        x += width + 40
    return arr, "Flat wash — even fields: light / medium / dark"


def graded_wash(hue, **k):
    arr = paper()
    top, bot = 150, 560
    x0, x1 = MARGIN, W - MARGIN
    grad = np.zeros((H, W, 3))
    for y in range(top, bot):
        t = (y - top) / (bot - top)          # 0 at top -> 1 at bottom
        val = 0.55 + 0.40 * t                # dark at top, light at bottom
        sat = 0.72 - 0.30 * t
        grad[y, x0:x1] = hue_rgb(hue, sat=sat, val=val)
    mask = np.zeros((H, W))
    mask[top:bot, x0:x1] = 1.0
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(2))
    mask = (np.asarray(m) / 255.0)[:, :, None]
    grad = grain(grad, 2.5)
    arr = arr * (1 - mask) + grad * mask
    return arr, "Graded wash — smooth dark to light, no banding"


def variegated_wash(hue, hue2, **k):
    arr = paper()
    top, bot = 150, 560
    x0, x1 = MARGIN, W - MARGIN
    grad = np.zeros((H, W, 3))
    c1, c2 = hue_rgb(hue, 0.7, 0.8), hue_rgb(hue2, 0.7, 0.85)
    for x in range(x0, x1):
        t = (x - x0) / (x1 - x0)
        grad[top:bot, x] = c1 * (1 - t) + c2 * t
    mask = np.zeros((H, W))
    mask[top:bot, x0:x1] = 1.0
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(2))
    mask = (np.asarray(m) / 255.0)[:, :, None]
    grad = grain(grad, 3.0)
    # blur horizontally a touch to read as wet-in-wet bleed
    g = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(6))
    grad = np.asarray(g).astype(float)
    arr = arr * (1 - mask) + grad * mask
    return arr, "Variegated wash — two colours blending, no hard line, no mud"


def value_scale(hue, **k):
    arr = paper()
    top, bot = 200, 480
    n = 5
    width = (W - 2 * MARGIN - (n - 1) * 25) // n
    x = MARGIN
    for i in range(n):
        t = i / (n - 1)
        val = 0.95 - 0.65 * t
        sat = 0.4 + 0.35 * t
        arr = card(arr, x, top, x + width, bot, hue_rgb(hue, sat, val))
        x += width + 25
    return arr, "Value scale — five even steps, light to dark"


def color_wheel(hue, **k):
    arr = paper()
    cx, cy, R, r = W // 2, H // 2 + 10, 230, 90
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)
    for i in range(12):
        a0 = i * 30 - 90
        col = tuple(int(c) for c in hue_rgb(i * 30, 0.7, 0.85))
        draw.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a0 + 30, fill=col)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 fill=(252, 250, 244))
    arr = np.asarray(img).astype(float)
    arr = grain(arr, 2.0)
    return arr, "Colour wheel — twelve clean hues"


def edge_study(hue, **k):
    arr = paper()
    color = hue_rgb(hue, 0.7, 0.7)
    # left circle: hard edge
    arr = disc(arr, 300, 360, 120, color, soft=False)
    # right circle: soft edge
    arr = disc(arr, 700, 360, 120, color, soft=True)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except Exception:
        font = ImageFont.load_default()
    draw.text((250, 510), "hard edge", fill=(80, 80, 80), font=font)
    draw.text((648, 510), "soft edge", fill=(80, 80, 80), font=font)
    return np.asarray(img).astype(float), "Edge study — hard vs soft, on purpose"


def disc(arr, cx, cy, rad, color, soft=False):
    h, w = arr.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    mask = ((xx - cx) ** 2 + (yy - cy) ** 2 <= rad ** 2).astype(float)
    m = Image.fromarray((mask * 255).astype(np.uint8))
    m = m.filter(ImageFilter.GaussianBlur(28 if soft else 1.5))
    mask = (np.asarray(m) / 255.0)[:, :, None]
    layer = grain(np.ones_like(arr) * color, 3.0)
    return arr * (1 - mask) + layer * mask


BUILDERS = {
    "flat_wash": flat_wash,
    "graded_wash": graded_wash,
    "variegated_wash": variegated_wash,
    "value_scale": value_scale,
    "color_wheel": color_wheel,
    "edge_study": edge_study,
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("type", choices=list(BUILDERS.keys()))
    p.add_argument("output")
    p.add_argument("--hue", type=float, default=210)
    p.add_argument("--hue2", type=float, default=30)
    p.add_argument("--title", default=None)
    a = p.parse_args()
    np.random.seed(7)
    arr, default_title = BUILDERS[a.type](hue=a.hue, hue2=a.hue2)
    finish(arr, a.output, a.title or default_title)


if __name__ == "__main__":
    main()
