"""Targemly configuration: defaults, JSON load/save, validation."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

APP_DIR = Path.home() / ".targemly"
DEFAULT_CONFIG_PATH = APP_DIR / "config.json"
DEFAULT_CACHE_PATH = APP_DIR / "translation_cache.json"
DEFAULT_HISTORY_PATH = APP_DIR / "history.json"

SOURCE_LANGUAGES = [
    ("auto", "اكتشاف تلقائي", "Auto-detect"),
    ("en", "إنجليزي", "English"),
    ("ja", "ياباني", "Japanese"),
    ("ko", "كوري", "Korean"),
    ("zh-CN", "صيني", "Chinese (Simplified)"),
    ("fr", "فرنساوي", "French"),
    ("de", "ألماني", "German"),
    ("es", "إسباني", "Spanish"),
    ("ru", "روسي", "Russian"),
    ("tr", "تركي", "Turkish"),
]
TARGET_LANGUAGES = [
    ("ar", "عربي", "Arabic"),
    ("en", "إنجليزي", "English"),
    ("fr", "فرنساوي", "French"),
    ("tr", "تركي", "Turkish"),
]
OCR_LANGUAGES = [
    ("eng", "English (eng)"),
    ("eng+jpn", "English + Japanese (eng+jpn)"),
    ("eng+kor", "English + Korean (eng+kor)"),
    ("eng+chi_sim", "English + Chinese (eng+chi_sim)"),
    ("eng+fra", "English + French (eng+fra)"),
    ("eng+deu", "English + German (eng+deu)"),
    ("eng+spa", "English + Spanish (eng+spa)"),
    ("eng+rus", "English + Russian (eng+rus)"),
    ("eng+tur", "English + Turkish (eng+tur)"),
    ("ara", "Arabic (ara)"),
]

HOTKEY_FIELDS = (
    "hotkey_region", "hotkey_fullscreen", "hotkey_auto",
    "hotkey_toggle_overlay", "hotkey_settings", "hotkey_history",
    "hotkey_quit",
)


@dataclass
class Config:
    hotkey_region: str = "ctrl+shift+t"
    hotkey_fullscreen: str = "ctrl+shift+y"
    hotkey_auto: str = "ctrl+shift+a"
    hotkey_toggle_overlay: str = "ctrl+shift+h"
    hotkey_settings: str = "ctrl+shift+s"
    hotkey_history: str = "ctrl+shift+g"
    hotkey_quit: str = "ctrl+shift+q"
    source_language: str = "auto"
    target_language: str = "ar"
    translate_retries: int = 3
    ocr_languages: str = "eng"
    tesseract_cmd: str = ""
    ocr_preprocess: bool = True
    ocr_threshold: int = 160
    ocr_upscale_below: int = 1400
    overlay_opacity: float = 0.92
    overlay_font_size: int = 16
    overlay_bg: str = "#0b1020"
    overlay_fg: str = "#ffffff"
    overlay_accent: str = "#22d3ee"
    overlay_x: int = -1
    overlay_y: int = -1
    show_original: bool = True
    watch_interval_ms: int = 700
    watch_debounce_ms: int = 450
    watch_min_chars: int = 3
    watch_region: dict | None = None
    auto_hide_seconds: int = 0
    cache_size: int = 2000
    history_limit: int = 500
    first_run_done: bool = False
    minimize_to_tray: bool = True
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
        if not 0 <= self.ocr_threshold <= 255:
            raise ValueError("ocr_threshold must be between 0 and 255")
        if not 100 <= self.watch_interval_ms <= 10000:
            raise ValueError("watch_interval_ms must be between 100 and 10000")
        if not 0 <= self.watch_debounce_ms <= 5000:
            raise ValueError("watch_debounce_ms must be between 0 and 5000")
        if self.watch_min_chars < 1:
            raise ValueError("watch_min_chars must be at least 1")
        if not 0 <= self.translate_retries <= 10:
            raise ValueError("translate_retries must be between 0 and 10")
        if self.history_limit < 0:
            raise ValueError("history_limit cannot be negative")
        for name in HOTKEY_FIELDS:
            if not str(getattr(self, name)).strip():
                raise ValueError(f"{name} cannot be empty")
        if self.watch_region is not None:
            r = self.watch_region
            if not isinstance(r, dict) or not all(
                    isinstance(r.get(k), int) for k in
                    ("left", "top", "width", "height")):
                raise ValueError("watch_region must have int left/top/width/height")
            if r["width"] <= 0 or r["height"] <= 0:
                raise ValueError("watch_region width/height must be positive")
        return self


def load_config(path: Path | None = None) -> Config:
    path = path or DEFAULT_CONFIG_PATH
    if not path.exists():
        return Config().validate()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return Config().validate()
    if not isinstance(data, dict):
        return Config().validate()
    known = {f for f in Config.__dataclass_fields__}
    cfg = Config(**{k: v for k, v in data.items() if k in known})
    cfg.extra = {k: v for k, v in data.items() if k not in known}
    try:
        return cfg.validate()
    except (ValueError, TypeError):
        return Config().validate()


def save_config(cfg: Config, path: Path | None = None) -> Path:
    cfg.validate()
    path = path or DEFAULT_CONFIG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    data = asdict(cfg)
    extra = data.pop("extra", {})
    data.update(extra)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return path
