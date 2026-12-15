"""DPI awareness + gamer palette contrast (no display needed)."""
from targemly import theme
from targemly.dpi import (clamp_window_size, enable_dpi_awareness,
                          scale_factor_for_dpi, tk_scaling_for_dpi)


class _FakeShcore:
    def __init__(self, result=0):
        self.result = result
        self.calls = []

    def SetProcessDpiAwareness(self, level):
        self.calls.append(level)
        return self.result


class _FakeUser32:
    def __init__(self, result=1):
        self.result = result
        self.calls = 0

    def SetProcessDPIAware(self):
        self.calls += 1
        return self.result


class _FakeWindll:
    def __init__(self, shcore_result=0, user32_result=1):
        self.shcore = _FakeShcore(shcore_result)
        self.user32 = _FakeUser32(user32_result)


def test_dpi_awareness_noop_off_windows():
    fake = _FakeWindll()
    assert enable_dpi_awareness(platform="linux", windll=fake) is False
    assert fake.shcore.calls == []


def test_dpi_awareness_per_monitor_on_windows():
    fake = _FakeWindll()
    assert enable_dpi_awareness(platform="win32", windll=fake) is True
    assert fake.shcore.calls == [2]  # per-monitor aware
    assert fake.user32.calls == 0   # no fallback needed


def test_dpi_awareness_falls_back_to_user32():
    fake = _FakeWindll(shcore_result=1)  # failure HRESULT-ish
    assert enable_dpi_awareness(platform="win32", windll=fake) is True
    assert fake.user32.calls == 1


def test_scale_factor_for_common_dpis():
    assert scale_factor_for_dpi(96) == 1.0     # 100%
    assert scale_factor_for_dpi(120) == 1.25   # 125%
    assert scale_factor_for_dpi(144) == 1.5    # 150%
    assert scale_factor_for_dpi(192) == 2.0    # 200%
    assert scale_factor_for_dpi(0) == 1.0
    assert scale_factor_for_dpi(9999) == 3.0   # clamped


def test_tk_scaling_for_dpi():
    assert tk_scaling_for_dpi(96) == 96 / 72
    assert tk_scaling_for_dpi(144) == 2.0
    assert tk_scaling_for_dpi(0) == 96 / 72


def test_clamp_window_size_fits_screen():
    assert clamp_window_size(600, 800, 1920, 1080) == (600, 800)
    w, h = clamp_window_size(900, 1200, 1280, 720)
    assert w <= 1280 - 48 and h <= 720 - 48
    # Maximized/short screens: never larger than the screen itself.
    w, h = clamp_window_size(600, 800, 800, 600)
    assert w <= 800 and h <= 600


def _luminance(hex_color: str) -> float:
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
           for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _contrast(a: str, b: str) -> float:
    la, lb = _luminance(a), _luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def test_palette_text_contrast_is_readable():
    assert _contrast(theme.FG, theme.BG) > 7
    assert _contrast(theme.MUTED, theme.BG) > 4.5
    assert _contrast(theme.MUTED, theme.SURFACE) > 4.5
    assert _contrast(theme.FG, theme.SURFACE_2) > 7
    assert _contrast(theme.TEAL, theme.SURFACE) > 4.5


def test_accent_button_contrast_and_calmness():
    # White bold text on the violet primary button stays readable…
    assert _contrast(theme.ACCENT_FG, theme.ACCENT) > 4.5
    assert _contrast(theme.ACCENT_FG, theme.ACCENT_HOVER) > 3.5
    # …and the accent itself is a mid-tone, not a glowing slab:
    # far dimmer than the old bright cyan (#22d3ee).
    assert _luminance(theme.ACCENT) < _luminance("#22d3ee") / 2
