"""Targemly configuration: defaults, JSON load/save, validation."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_CONFIG_PATH = Path.home() / ".targemly" / "config.json"


@dataclass
class Config:
    # Hotkeys (keyboard library syntax)
    hotkey_region: str = "ctrl+shift+t"      # select a region, translate it
    hotkey_fullscreen: str = "ctrl+shift+y"  # translate the whole screen
    hotkey_toggle_overlay: str = "ctrl+shift+h"
    hotkey_quit: str = "ctrl+shift+q"
    # Translation
    source_language: str = "auto"
    target_language: str = "ar"
    # OCR
    ocr_languages: str = "eng"
    tesseract_cmd: str = ""  # empty = auto-detect (PATH / common Windows paths)
    # Overlay look
    overlay_opacity: float = 0.92
    overlay_font_size: int = 16
    overlay_bg: str = "#0b1020"
    overlay_fg: str = "#ffffff"
    overlay_accent: str = "#22d3ee"
    # Behaviour
    auto_hide_seconds: int = 0  # 0 = stay until dismissed
    cache_size: int = 500
    extra: dict = field(default_factory=dict)

    def validate(self) -> "Config":
        if not 0.1 <= self.overlay_opacity <= 1.0:
            raise ValueError("overlay_opacity must be between 0.1 and 1.0")
        if not 8 <= self.overlay_font_size <= 72:
            raise ValueError("overlay_font_size must be between 8 and 72")
        if self.cache_size < 0:
            raise ValueError("cache_size cannot be negative")
        if not self.target_language.strip():
            raise ValueError("target_language cannot be empty")
        return self


def load_config(path: Path | None = None) -> Config:
    path = path or DEFAULT_CONFIG_PATH
    if not path.exists():
        return Config().validate()
    data = json.loads(path.read_text(encoding="utf-8"))
    known = {f for f in Config.__dataclass_fields__}
    cfg = Config(**{k: v for k, v in data.items() if k in known})
    cfg.extra = {k: v for k, v in data.items() if k not in known}
    return cfg.validate()


def save_config(cfg: Config, path: Path | None = None) -> Path:
    path = path or DEFAULT_CONFIG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    data = asdict(cfg)
    extra = data.pop("extra", {})
    data.update(extra)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
