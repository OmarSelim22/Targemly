"""Icon generation + GUI helper logic (no display needed)."""
from targemly.icon import ICO_SIZES, make_icon_image, save_ico, save_png
from targemly.main_gui import (FIRST_RUN_STEPS, auto_button_label,
                               status_line)
from targemly.overlay import control_at
from targemly.setup_check import SetupStatus, check_setup


def test_icon_image_sizes_and_mode():
    for size in (16, 32, 64, 256):
        img = make_icon_image(size)
        assert img.size == (size, size)
        assert img.mode == "RGBA"


def test_save_ico_multi_size(tmp_path):
    path = save_ico(tmp_path / "targemly.ico")
    assert path.exists() and path.stat().st_size > 1000
    from PIL import Image
    with Image.open(path) as ico:
        assert ico.format == "ICO"
        assert sorted(ico.info["sizes"]) == sorted(ICO_SIZES)


def test_save_png(tmp_path):
    path = save_png(tmp_path / "icon.png", 128)
    from PIL import Image
    with Image.open(path) as png:
        assert png.size == (128, 128)


def test_overlay_controls_hit_test():
    assert control_at(30, 40) == "close"      # ✕ top-left
    assert control_at(75, 40) == "minimize"   # — next to it
    assert control_at(400, 100) is None       # card body = drag
    assert control_at(0, 0) is None


def test_auto_button_label():
    assert "بدء" in auto_button_label(False)
    assert "إيقاف" in auto_button_label(True)


def test_status_line_states():
    assert "التثبيت" in status_line(False, False, setup_ready=False)
    assert "شغالة" in status_line(True, True, setup_ready=True)
    assert "حدّد منطقة" in status_line(False, False, setup_ready=True)


def test_first_run_guide_is_simple_arabic_steps():
    assert len(FIRST_RUN_STEPS) == 3
    assert "Borderless" in FIRST_RUN_STEPS[0][1]


def test_setup_status_messages():
    missing = SetupStatus(None)
    assert not missing.ready
    assert "ضغطة" in missing.detail_ar or "الزرار" in missing.detail_ar
    bundled = SetupStatus("tesseract.exe", bundled=True)
    assert bundled.ready and "مدمج" in bundled.detail_ar


def test_check_setup_returns_status():
    status = check_setup()
    assert isinstance(status, SetupStatus)
    assert status.ready == (status.tesseract_path is not None)
