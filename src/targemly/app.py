"""Targemly app: global hotkeys -> capture -> OCR -> translate -> overlay."""
from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk

from .capture import Region, capture_region
from .config import Config, load_config
from .ocr import OcrUnavailable, extract_text
from .overlay import Overlay, RegionSelector
from .translate import TranslationUnavailable, Translator


class TargemlyApp:
    def __init__(self, cfg: Config | None = None):
        self.cfg = cfg or load_config()
        self.translator = Translator(self.cfg.source_language,
                                     self.cfg.target_language,
                                     self.cfg.cache_size)
        self.root = tk.Tk()
        self.root.withdraw()  # only the overlay is visible
        self.overlay = Overlay(self.root, self.cfg)
        self._events: queue.Queue = queue.Queue()

    # -- pipeline (runs off the UI thread) -------------------------------
    def _translate_region(self, region: Region | None):
        try:
            image = capture_region(region)
            text = extract_text(image, self.cfg.ocr_languages,
                                self.cfg.tesseract_cmd)
            if not text:
                self._events.put(("show", "ملقيتش نص في المنطقة دي. جرّب تحدد الحوار نفسه.", ""))
                return
            translated = self.translator.translate(text)
            self._events.put(("show", translated, text))
        except (OcrUnavailable, TranslationUnavailable) as exc:
            self._events.put(("show", str(exc), ""))
        except Exception as exc:  # never crash silently over a game
            self._events.put(("show", f"حصلت مشكلة: {exc}", ""))

    def _start(self, region: Region | None):
        threading.Thread(target=self._translate_region, args=(region,),
                         daemon=True).start()

    # -- UI-thread actions -------------------------------------------------
    def select_region(self):
        self.overlay.hide()
        RegionSelector(self.root, lambda region: region and self._start(region))

    def translate_fullscreen(self):
        self._start(None)

    def _poll_events(self):
        try:
            while True:
                kind, translated, original = self._events.get_nowait()
                if kind == "show":
                    self.overlay.show(translated, original)
                elif kind == "region":
                    self.select_region()
                elif kind == "fullscreen":
                    self.translate_fullscreen()
                elif kind == "toggle":
                    self.overlay.toggle()
                elif kind == "quit":
                    self.root.destroy()
                    return
        except queue.Empty:
            pass
        self.root.after(80, self._poll_events)

    # -- hotkeys -----------------------------------------------------------
    def _register_hotkeys(self):
        try:
            import keyboard
        except ImportError:
            print("keyboard library missing: pip install keyboard",
                  file=sys.stderr)
            # Still usable: translate once at startup so the user sees it works.
            self._events.put(("region", "", ""))
            return
        keyboard.add_hotkey(self.cfg.hotkey_region,
                            lambda: self._events.put(("region", "", "")))
        keyboard.add_hotkey(self.cfg.hotkey_fullscreen,
                            lambda: self._events.put(("fullscreen", "", "")))
        keyboard.add_hotkey(self.cfg.hotkey_toggle_overlay,
                            lambda: self._events.put(("toggle", "", "")))
        keyboard.add_hotkey(self.cfg.hotkey_quit,
                            lambda: self._events.put(("quit", "", "")))

    def run(self):
        self._register_hotkeys()
        self.overlay.show(
            "ترجملي جاهز! دوس Ctrl+Shift+T وحدد الحوار، أو Ctrl+Shift+Y للشاشة كلها.",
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
