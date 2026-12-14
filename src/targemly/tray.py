"""System tray icon (pystray) with graceful fallback.

If pystray/Pillow tray support is unavailable, start() returns False and
the app simply runs without a tray icon — hotkeys still work.
"""
from __future__ import annotations

import threading


def _make_icon_image():
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (64, 64), (11, 16, 32, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([4, 4, 60, 60], radius=12,
                           outline=(34, 211, 238, 255), width=4)
    # Speech-bubble-ish "ت" substitute: simple bars suggesting text lines.
    draw.rectangle([16, 20, 48, 26], fill=(34, 211, 238, 255))
    draw.rectangle([22, 32, 48, 38], fill=(255, 255, 255, 255))
    draw.rectangle([28, 44, 48, 50], fill=(255, 255, 255, 255))
    return img


class TrayIcon:
    """Menu: toggle overlay / auto-translate / settings / history / quit.

    All callbacks are invoked from the tray thread; the app routes them
    through its event queue onto the UI thread.
    """

    def __init__(self, on_toggle_overlay, on_toggle_auto, on_settings,
                 on_history, on_quit):
        self._callbacks = {
            "toggle": on_toggle_overlay,
            "auto": on_toggle_auto,
            "settings": on_settings,
            "history": on_history,
            "quit": on_quit,
        }
        self._icon = None
        self._thread: threading.Thread | None = None

    def start(self) -> bool:
        try:
            import pystray
        except ImportError:
            return False
        try:
            menu = pystray.Menu(
                pystray.MenuItem("إظهار/إخفاء الترجمة",
                                 lambda *_a: self._callbacks["toggle"]()),
                pystray.MenuItem("تشغيل/إيقاف الترجمة التلقائية",
                                 lambda *_a: self._callbacks["auto"]()),
                pystray.MenuItem("الإعدادات",
                                 lambda *_a: self._callbacks["settings"]()),
                pystray.MenuItem("سجل الترجمات",
                                 lambda *_a: self._callbacks["history"]()),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("خروج",
                                 lambda *_a: self._callbacks["quit"]()),
            )
            self._icon = pystray.Icon("targemly", _make_icon_image(),
                                      "ترجملي — Targemly", menu)
        except Exception:
            return False
        self._thread = threading.Thread(target=self._icon.run, daemon=True,
                                        name="targemly-tray")
        self._thread.start()
        return True

    def stop(self):
        if self._icon is not None:
            try:
                self._icon.stop()
            except Exception:
                pass
            self._icon = None
