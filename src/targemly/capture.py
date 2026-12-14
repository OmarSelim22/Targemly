"""Screen capture: full screen or a user-selected region (Windows-first)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    left: int
    top: int
    width: int
    height: int

    def validate(self) -> "Region":
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Region must have positive width and height")
        return self

    @property
    def bbox(self) -> tuple[int, int, int, int]:
        return (self.left, self.top, self.left + self.width, self.top + self.height)


def capture_region(region: Region | None = None):
    """Return a PIL Image of the region (or the full primary screen).

    Uses mss when available (fast, multi-monitor aware), falls back to
    PIL.ImageGrab (built into Pillow on Windows/macOS).
    """
    if region is not None:
        region.validate()
    try:
        import mss
        from PIL import Image

        with mss.mss() as sct:
            if region is None:
                monitor = sct.monitors[1]  # primary
            else:
                monitor = {
                    "left": region.left,
                    "top": region.top,
                    "width": region.width,
                    "height": region.height,
                }
            shot = sct.grab(monitor)
            return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
    except ImportError:
        from PIL import ImageGrab

        bbox = region.bbox if region is not None else None
        return ImageGrab.grab(bbox=bbox).convert("RGB")
