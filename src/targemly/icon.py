"""Targemly app icon, drawn with Pillow (no binary asset needed).

The same drawing is used for the main window, the system tray and —
via tools/make_icon.py — the multi-size ``targemly.ico`` embedded in
the Windows EXE. Drawing it in code keeps the repo free of binary
blobs and guarantees the icon always matches the brand palette.
"""
from __future__ import annotations

from pathlib import Path

# Brand palette (mirrors theme.py, kept literal so this module has no
# tkinter dependency and can run inside the icon build script).
_BG_TOP = (20, 29, 61)
_BG_BOTTOM = (9, 13, 30)
_CYAN = (34, 211, 238)
_PURPLE = (167, 139, 250)
_WHITE = (244, 247, 255)

ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
             (128, 128), (256, 256)]


def _lerp(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def make_icon_image(size: int = 256):
    """Return an RGBA Pillow image of the Targemly icon at ``size`` px.

    Design: deep-navy rounded square, a white speech bubble with a
    cyan->purple gradient bar and three dialogue dots — "game dialogue,
    translated". Legible from 16px tray size up to 256px.
    """
    from PIL import Image, ImageDraw

    s = max(16, int(size))
    # Supersample for smooth edges at small sizes.
    scale = 4 if s <= 64 else 2
    big = s * scale
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded-square background with vertical navy gradient.
    radius = int(big * 0.22)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, big - 1, big - 1], radius=radius, fill=255)
    gradient = Image.new("RGBA", (big, big))
    gdraw = ImageDraw.Draw(gradient)
    for y in range(big):
        gdraw.line([(0, y), (big, y)],
                   fill=_lerp(_BG_TOP, _BG_BOTTOM, y / max(1, big - 1))
                   + (255,))
    img.paste(gradient, (0, 0), mask)
    draw = ImageDraw.Draw(img)

    # Thin cyan rim.
    draw.rounded_rectangle([scale, scale, big - scale - 1, big - scale - 1],
                           radius=radius,
                           outline=_CYAN + (160,), width=max(2, scale))

    # Speech bubble.
    bx0, by0 = int(big * 0.18), int(big * 0.20)
    bx1, by1 = int(big * 0.82), int(big * 0.66)
    br = int(big * 0.13)
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=br,
                           fill=_WHITE + (255,))
    # Bubble tail (bottom-left).
    draw.polygon([(int(big * 0.30), by1 - 2),
                  (int(big * 0.30), int(big * 0.84)),
                  (int(big * 0.52), by1 - 2)], fill=_WHITE + (255,))

    # Gradient dialogue bar inside the bubble (cyan -> purple).
    bar_x0, bar_x1 = int(big * 0.30), int(big * 0.70)
    bar_y0, bar_y1 = int(big * 0.33), int(big * 0.42)
    steps = 24
    for i in range(steps):
        x0 = bar_x0 + (bar_x1 - bar_x0) * i / steps
        x1 = bar_x0 + (bar_x1 - bar_x0) * (i + 1) / steps + 1
        draw.rectangle([x0, bar_y0, x1, bar_y1],
                       fill=_lerp(_CYAN, _PURPLE, i / steps) + (255,))

    # Three dialogue dots.
    dot_r = max(2, int(big * 0.035))
    cy = int(big * 0.545)
    for cx in (0.38, 0.50, 0.62):
        x = int(big * cx)
        draw.ellipse([x - dot_r, cy - dot_r, x + dot_r, cy + dot_r],
                     fill=_BG_TOP + (255,))

    if scale != 1:
        img = img.resize((s, s), Image.LANCZOS)
    return img


def save_ico(path: str | Path) -> Path:
    """Write a multi-size Windows .ico (16..256 px) to ``path``."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    base = make_icon_image(256)
    base.save(path, format="ICO", sizes=ICO_SIZES)
    return path


def save_png(path: str | Path, size: int = 512) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    make_icon_image(size).save(path, format="PNG")
    return path


def asset_path(name: str) -> Path | None:
    """Locate a bundled asset (dev tree or PyInstaller bundle)."""
    import sys
    candidates = []
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        candidates.append(Path(bundle) / "assets" / name)
    candidates.append(Path(__file__).resolve().parents[2] / "assets" / name)
    candidates.append(Path.cwd() / "assets" / name)
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None
