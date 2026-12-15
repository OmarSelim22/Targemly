"""Rounded interactive widgets: pure helpers + icon coverage."""
import re
from pathlib import Path

from targemly.main_gui import auto_button_icon, auto_button_label
from targemly.widgets import ICONS, ease_out, lerp_color, rounded_points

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
