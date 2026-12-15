"""Rounded interactive widgets: pure helpers + icon coverage."""
import re
from pathlib import Path

from targemly.main_gui import auto_button_icon, auto_button_label
from targemly.widgets import (ICONS, corner_inset, ease_out,
                              gradient_bands, lerp_color, parent_bg,
                              rounded_points)

SRC = Path(__file__).resolve().parents[1] / "src" / "targemly"


def test_lerp_color_endpoints_and_clamp():
    assert lerp_color("#000000", "#ffffff", 0) == "#000000"
    assert lerp_color("#000000", "#ffffff", 1) == "#ffffff"
    assert lerp_color("#000000", "#ffffff", 0.5) == "#808080"
    assert lerp_color("#000000", "#ffffff", 5) == "#ffffff"
    assert lerp_color("#000000", "#ffffff", -1) == "#000000"


def test_ease_out_monotonic_and_clamped():
    vals = [ease_out(t / 10) for t in range(11)]
    assert vals == sorted(vals)
    assert ease_out(0) == 0 and ease_out(1) == 1
    assert ease_out(-2) == 0 and ease_out(9) == 1
    # Ease-out starts fast: halfway in time is >halfway in motion.
    assert ease_out(0.5) > 0.5


def test_rounded_points_stay_inside_box():
    pts = rounded_points(0, 0, 200, 60, 16)
    xs, ys = pts[0::2], pts[1::2]
    assert min(xs) >= 0 and max(xs) <= 200
    assert min(ys) >= 0 and max(ys) <= 60
    # Radius clamps to half the smaller side.
    pts = rounded_points(0, 0, 40, 20, 999)
    assert max(pts[1::2]) <= 20


def test_every_ui_icon_is_drawable():
    used = set()
    for name in ("main_gui.py",):
        text = (SRC / name).read_text(encoding="utf-8")
        used |= set(re.findall(r'icon="(\w+)"', text))
        used |= set(re.findall(r'\(".*?", "(\w+)", "\w+"\)', text))
    used |= {auto_button_icon(False), auto_button_icon(True)}
    assert used, "expected the main window to use drawn icons"
    assert used <= ICONS, f"undrawable icons: {used - ICONS}"


def test_no_emoji_glyphs_in_ui_strings():
    # Emoji/symbol glyphs rendered as missing-glyph boxes on the
    # user's Windows; UI text must not rely on them anymore.
    for path in SRC.glob("*.py"):
        for line in path.read_text(encoding="utf-8").splitlines():
            code = line.split("#", 1)[0]
            bad = [c for c in code
                   if 0x2500 <= ord(c) <= 0x2BFF or ord(c) >= 0x1F000]
            assert not bad, f"{path.name}: {line.strip()}"


def test_auto_button_label_has_no_glyph_icon():
    assert auto_button_label(False) == "بدء الترجمة التلقائية"
    assert auto_button_label(True) == "إيقاف الترجمة التلقائية"
    assert auto_button_icon(False) == "play"
    assert auto_button_icon(True) == "stop"


def test_corner_inset_follows_the_arc():
    # Straight sides: no inset. Very top/bottom rows: full radius.
    assert corner_inset(30, 0, 60, 16) == 0
    assert corner_inset(0, 0, 60, 16) == 16
    assert corner_inset(60, 0, 60, 16) == 16
    # Monotonic as y approaches the top edge.
    vals = [corner_inset(y, 0, 60, 16) for y in range(16, -1, -1)]
    assert vals == sorted(vals)


def test_gradient_bands_never_paint_outside_rounded_shape():
    # Regression: gradient rect + bg squares over the corners left
    # black squares on Windows. Bands must stay inside the arc.
    bands = gradient_bands(2, 2, 402, 62, 16)
    assert bands
    for bx0, by0, bx1, by1, _t in bands:
        assert bx0 >= 2 and bx1 <= 402
        # Band edge must clear the corner arc at both its rows.
        assert bx0 - 2 >= corner_inset(by0, 2, 62, 16) - 1e-9
        assert bx0 - 2 >= corner_inset(min(by1, 62), 2, 62, 16) - 1e-9
    # Top band is narrower than a middle band (arc curves away),
    # and middle bands span the full width.
    widths = [bx1 - bx0 for bx0, _y0, bx1, _y1, _t in bands]
    assert widths[0] < max(widths) == 400
    assert widths[-1] < max(widths)


def test_parent_bg_matches_widget_behind_canvas():
    class Fake:
        def __init__(self, bg):
            self._bg = bg

        def cget(self, _key):
            return self._bg

    class NoBg:
        def cget(self, _key):
            raise Exception("unknown option")

    assert parent_bg(Fake("#171c2c")) == "#171c2c"   # card body
    assert parent_bg(Fake("")) == "#10131d"          # ttk frame -> page
    assert parent_bg(NoBg()) == "#10131d"


def test_no_corner_square_painting_left_in_ui():
    # The black-square bug pattern must not come back anywhere.
    for name in ("widgets.py", "overlay.py", "main_gui.py"):
        text = (SRC / name).read_text(encoding="utf-8")
        assert "cx0 + r, cy0 + r" not in text
        assert "x0 + _RADIUS, y0 + _RADIUS" not in text
