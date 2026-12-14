import pytest

from targemly.config import Config, load_config, save_config


def test_defaults_are_valid():
    cfg = Config().validate()
    assert cfg.target_language == "ar"
    assert cfg.hotkey_region == "ctrl+shift+t"


def test_invalid_opacity_rejected():
    with pytest.raises(ValueError):
        Config(overlay_opacity=2.0).validate()


def test_save_and_load_roundtrip(tmp_path):
    path = tmp_path / "config.json"
    save_config(Config(overlay_font_size=20), path)
    loaded = load_config(path)
    assert loaded.overlay_font_size == 20
    assert loaded.target_language == "ar"


def test_missing_file_gives_defaults(tmp_path):
    assert load_config(tmp_path / "nope.json").target_language == "ar"
