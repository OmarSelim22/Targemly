"""Windows DPI awareness so Targemly renders sharp, not blurry.

Without this, Windows bitmap-stretches the Tk window on scaled
displays (125%/150%/200% — most gaming laptops), which is exactly
the "480p quality" blur gamers complained about. Must run BEFORE
the first Tk window is created.
"""
from __future__ import annotations

import sys

# PROCESS_PER_MONITOR_DPI_AWARE
_PER_MONITOR_DPI_AWARE = 2


def enable_dpi_awareness(platform: str | None = None, windll=None) -> bool:
    """Tell Windows we handle DPI ourselves. Returns True if applied.

    Safe no-op on non-Windows and on old Windows versions.
    """
    platform = sys.platform if platform is None else platform
    if not platform.startswith("win"):
        return False
    try:
        if windll is None:
            import ctypes
            windll = ctypes.windll
        # Windows 8.1+: per-monitor awareness (best for multi-screen
        # gaming setups where each monitor may scale differently).
        try:
            result = windll.shcore.SetProcessDpiAwareness(
                _PER_MONITOR_DPI_AWARE)
            if result == 0:  # S_OK
                return True
        except Exception:
            pass
        # Windows Vista–8 fallback: system DPI aware.
        return bool(windll.user32.SetProcessDPIAware())
    except Exception:
        return False


def scale_factor_for_dpi(dpi: float) -> float:
    """Pixel scale vs the 96-DPI baseline, clamped to a sane range."""
    if not dpi or dpi <= 0:
        return 1.0
    return max(1.0, min(3.0, dpi / 96.0))


def tk_scaling_for_dpi(dpi: float) -> float:
    """Tk 'tk scaling' value (pixels per point) for a display DPI."""
    if not dpi or dpi <= 0:
        return 96.0 / 72.0
    return max(1.0, min(4.0, dpi / 72.0))


def apply_tk_scaling(root) -> float:
    """Set Tk font scaling from the real display DPI.

    Returns the pixel scale factor (1.0 at 96 DPI, 1.5 at 144 DPI…)
    so callers can scale window geometry/padding, which Tk treats
    as raw pixels even when fonts scale.
    """
    try:
        dpi = float(root.winfo_fpixels("1i"))
    except Exception:
        return 1.0
    try:
        root.tk.call("tk", "scaling", tk_scaling_for_dpi(dpi))
    except Exception:
        pass
    return scale_factor_for_dpi(dpi)


def clamp_window_size(desired_w: int, desired_h: int,
                      screen_w: int, screen_h: int,
                      margin: int = 48) -> tuple[int, int]:
    """Fit a desired window size inside the screen (with margin)."""
    w = min(desired_w, max(320, screen_w - margin))
    h = min(desired_h, max(320, screen_h - margin))
    return int(w), int(h)
