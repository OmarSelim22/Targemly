"""Targemly app v1.0: hotkeys + tray + continuous auto-translate.

Pipeline: capture -> OCR (preprocessed) -> translate (disk cache, retries)
-> overlay + history. All worker threads talk to the UI thread through an
event queue, so the overlay never freezes over a game.
"""
from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk

from .capture import Region, capture_region
from .config import (DEFAULT_CACHE_PATH, DEFAULT_HISTORY_PATH, Config,
                     load_config, save_config)
from .history import HistoryStore
from .ocr import OcrUnavailable, extract_text
from .overlay import Overlay, RegionSelector
from .settings_gui import HistoryWindow, SettingsWindow
from .translate import TranslationUnavailable, Translator
from .tray import TrayIcon
from .watcher import AutoWatcher


class TargemlyApp:
    def __init__(self, cfg: Config | None = None):
        self.cfg = cfg or load_config()
        self.translator = self._make_translator()
        self.history = HistoryStore(DEFAULT_HISTORY_PATH,
                                    self.cfg.history_limit)
        self.root = tk.Tk()
        self.root.withdraw()  # only the overlay is visible
        self.overlay = Overlay(self.root, self.cfg, on_moved=self._on_moved)
        self._events: queue.Queue = queue.Queue()
        self._watcher: AutoWatcher | None = None
        self._watch_region: Region | None = self._region_from_config()
        self._tray = TrayIcon(
            on_toggle_overlay=lambda: self._put("toggle"),
            on_toggle_auto=lambda: self._put("auto"),
            on_settings=lambda: self._put("settings"),
            on_history=lambda: self._put("history"),
            on_quit=lambda: self._put("quit"),
        )

    # -- helpers ------------------------------------------------------------
    def _make_translator(self) -> Translator:
        return Translator(self.cfg.source_language, self.cfg.target_language,
                          self.cfg.cache_size,
                          cache_path=DEFAULT_CACHE_PATH,
                          retries=self.cfg.translate_retries)

    def _region_from_config(self) -> Region | None:
        r = self.cfg.watch_region
        if not r:
            return None
        return Region(r["left"], r["top"], r["width"], r["height"])

    def _put(self, kind: str, translated: str = "", original: str = ""):
        self._events.put((kind, translated, original))

    def _on_moved(self, x: int, y: int):
        self.cfg.overlay_x, self.cfg.overlay_y = x, y
        try:
            save_config(self.cfg)
        except (OSError, ValueError):
            pass

    def _ocr(self, image) -> str:
        return extract_text(image, self.cfg.ocr_languages,
                            self.cfg.tesseract_cmd,
                            preprocess=self.cfg.ocr_preprocess,
                            threshold=self.cfg.ocr_threshold,
                            upscale_below=self.cfg.ocr_upscale_below)

    def _record(self, original: str, translated: str):
        self.history.add(original, translated, self.cfg.source_language,
                         self.cfg.target_language)

    # -- one-shot pipeline (worker thread) -----------------------------------
    def _translate_region(self, region: Region | None):
        try:
            text = self._ocr(capture_region(region))
            if not text:
                self._put("show",
                          "ملقيتش نص في المنطقة دي. جرّب تحدد الحوار نفسه.")
                return
            translated = self.translator.translate(text)
            self._record(text, translated)
            self._put("show", translated, text)
        except (OcrUnavailable, TranslationUnavailable) as exc:
            self._put("show", str(exc))
        except Exception as exc:  # never crash silently over a game
            self._put("show", f"حصلت مشكلة: {exc}")

    def _start_once(self, region: Region | None):
        threading.Thread(target=self._translate_region, args=(region,),
                         daemon=True).start()

    # -- continuous auto-translate ---------------------------------------------
    @property
    def auto_running(self) -> bool:
        return self._watcher is not None and self._watcher.running

    def toggle_auto(self):
        if self.auto_running:
            self._watcher.stop()
            self.overlay.set_status("")
            self.overlay.show("الترجمة التلقائية وقفت.")
            return
        if self._watch_region is None:
            self.overlay.hide()
            RegionSelector(
                self.root, self._on_watch_region_picked,
                prompt="حدد منطقة الحوار اللي هتترجم تلقائيًا — Esc للإلغاء")
            return
        self._start_watcher()

    def _on_watch_region_picked(self, region: Region | None):
        if region is None:
            self.overlay.show("اتلغت الترجمة التلقائية.")
            return
        self._watch_region = region
        self.cfg.watch_region = {"left": region.left, "top": region.top,
                                 "width": region.width,
                                 "height": region.height}
        try:
            save_config(self.cfg)
        except (OSError, ValueError):
            pass
        self._start_watcher()

    def _start_watcher(self):
        region = self._watch_region
        self._watcher = AutoWatcher(
            capture_fn=lambda: capture_region(region),
            ocr_fn=self._ocr,
            translate_fn=self.translator.translate,
            on_translation=lambda original, translated: (
                self._record(original, translated),
                self._put("show", translated, original)),
            on_error=lambda msg: self._put("show", msg),
            interval_ms=self.cfg.watch_interval_ms,
            debounce_ms=self.cfg.watch_debounce_ms,
            min_chars=self.cfg.watch_min_chars,
        )
        self._watcher.start()
        self.overlay.set_status("● ترجمة تلقائية شغالة")
        self.overlay.show(
            "الترجمة التلقائية اشتغلت! أي حوار جديد في المنطقة هيتترجم لوحده. "
            f"للإيقاف: {self.cfg.hotkey_auto}")

    def repick_watch_region(self):
        was_running = self.auto_running
        if was_running:
            self._watcher.stop()
        self._watch_region = None
        self.cfg.watch_region = None
        self.toggle_auto()

    # -- UI-thread actions -------------------------------------------------------
    def select_region(self):
        self.overlay.hide()
        RegionSelector(self.root,
                       lambda region: region and self._start_once(region))

    def open_settings(self):
        SettingsWindow(self.root, self.cfg, self._apply_settings)

    def _apply_settings(self, cfg: Config):
        self.cfg = cfg
        try:
            save_config(cfg)
        except (OSError, ValueError) as exc:
            self.overlay.show(f"معرفتش أحفظ الإعدادات: {exc}")
            return
        self.translator = self._make_translator()
        self.history.limit = cfg.history_limit
        self.overlay.apply_config(cfg)
        self._register_hotkeys()  # hotkeys may have changed
        if self.auto_running:      # restart watcher with new timings/langs
            self._watcher.stop()
            self._start_watcher()
        self.overlay.show("اتحفظت الإعدادات واتطبقت.")

    def open_history(self):
        HistoryWindow(self.root, self.history)

    def _poll_events(self):
        try:
            while True:
                kind, translated, original = self._events.get_nowait()
                if kind == "show":
                    self.overlay.show(translated, original)
                elif kind == "region":
                    self.select_region()
                elif kind == "fullscreen":
                    self._start_once(None)
                elif kind == "auto":
                    self.toggle_auto()
                elif kind == "toggle":
                    self.overlay.toggle()
                elif kind == "settings":
                    self.open_settings()
                elif kind == "history":
                    self.open_history()
                elif kind == "quit":
                    self._shutdown()
                    return
        except queue.Empty:
            pass
        self.root.after(80, self._poll_events)

    def _shutdown(self):
        if self._watcher:
            self._watcher.stop()
        self._tray.stop()
        self.root.destroy()

    # -- hotkeys -------------------------------------------------------------------
    def _register_hotkeys(self):
        try:
            import keyboard
        except ImportError:
            print("keyboard library missing: pip install keyboard",
                  file=sys.stderr)
            self._put("region")
            return
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        mapping = [
            (self.cfg.hotkey_region, "region"),
            (self.cfg.hotkey_fullscreen, "fullscreen"),
            (self.cfg.hotkey_auto, "auto"),
            (self.cfg.hotkey_toggle_overlay, "toggle"),
            (self.cfg.hotkey_settings, "settings"),
            (self.cfg.hotkey_history, "history"),
            (self.cfg.hotkey_quit, "quit"),
        ]
        for hotkey, kind in mapping:
            try:
                keyboard.add_hotkey(
                    hotkey, lambda k=kind: self._put(k))
            except Exception as exc:
                print(f"bad hotkey {hotkey!r}: {exc}", file=sys.stderr)

    def run(self):
        self._register_hotkeys()
        tray_ok = self._tray.start()
        tray_note = " أيقونة ترجملي موجودة جنب الساعة." if tray_ok else ""
        self.overlay.show(
            f"ترجملي جاهز! {self.cfg.hotkey_region} لتحديد حوار، "
            f"{self.cfg.hotkey_auto} للترجمة التلقائية المستمرة، "
            f"{self.cfg.hotkey_settings} للإعدادات.{tray_note}",
            "Targemly is ready.")
        self.root.after(80, self._poll_events)
        self.root.mainloop()


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if "--version" in argv:
        from . import __version__
        print(f"Targemly {__version__}")
        return 0
    TargemlyApp().run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
