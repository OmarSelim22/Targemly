"""Transparent always-on-top overlay + region selector (tkinter).

Windows-first: uses the -transparentcolor trick so only the translation
card is visible over the game. Falls back to a semi-opaque window where
transparentcolor is unsupported. Position is remembered via config.
"""
from __future__ import annotations

import tkinter as tk

from .capture import Region
from .config import Config

_TRANSPARENT = "#010203"  # colour keyed out on Windows


class Overlay:
    """A draggable, RTL-friendly translation card floating over the game."""

    def __init__(self, root: tk.Tk, cfg: Config, on_moved=None):
        self.cfg = cfg
        self.on_moved = on_moved  # called with (x, y) after a drag ends
        self.win = tk.Toplevel(root)
        self.win.title("ترجملي — Targemly")
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self._transparent_ok = False
        try:
            self.win.attributes("-transparentcolor", _TRANSPARENT)
            self.win.configure(bg=_TRANSPARENT)
            self._transparent_ok = True
        except tk.TclError:
            self.win.attributes("-alpha", cfg.overlay_opacity)

        card_bg = cfg.overlay_bg
        self.card = tk.Frame(self.win, bg=card_bg, padx=18, pady=14,
                             highlightthickness=2,
                             highlightbackground=cfg.overlay_accent)
        self.card.pack()
        self.title = tk.Label(self.card, text="ترجملي", bg=card_bg,
                              fg=cfg.overlay_accent,
                              font=("Segoe UI", 11, "bold"))
        self.title.pack(anchor="e")
        self.status = tk.Label(self.card, text="", bg=card_bg,
                               fg=cfg.overlay_accent, font=("Segoe UI", 9))
        self.body = tk.Label(self.card, text="", bg=card_bg, fg=cfg.overlay_fg,
                             font=("Segoe UI", cfg.overlay_font_size),
                             wraplength=680, justify="right")
        self.body.pack(anchor="e")
        self.original = tk.Label(self.card, text="", bg=card_bg, fg="#94a3b8",
                                 font=("Segoe UI", 10), wraplength=680,
                                 justify="left")
        self.original.pack(anchor="w", pady=(8, 0))

        self._drag_offset = (0, 0)
        for widget in (self.card, self.title, self.body, self.original):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._drag)
            widget.bind("<ButtonRelease-1>", self._end_drag)
            widget.bind("<Button-3>", lambda _e: self.hide())

        if cfg.overlay_x >= 0 and cfg.overlay_y >= 0:
            self.win.geometry(f"+{cfg.overlay_x}+{cfg.overlay_y}")
        else:
            screen_w = self.win.winfo_screenwidth()
            screen_h = self.win.winfo_screenheight()
            self.win.geometry(f"+{screen_w // 2 - 340}+{screen_h - 280}")
        self._hide_job = None
        self.win.withdraw()

    # -- live settings ------------------------------------------------------
    def apply_config(self, cfg: Config):
        self.cfg = cfg
        for widget in (self.card, self.title, self.status, self.body,
                       self.original):
            widget.configure(bg=cfg.overlay_bg)
        self.card.configure(highlightbackground=cfg.overlay_accent)
        self.title.configure(fg=cfg.overlay_accent)
        self.status.configure(fg=cfg.overlay_accent)
        self.body.configure(fg=cfg.overlay_fg,
                            font=("Segoe UI", cfg.overlay_font_size))
        if not self._transparent_ok:
            try:
                self.win.attributes("-alpha", cfg.overlay_opacity)
            except tk.TclError:
                pass
        if cfg.overlay_x >= 0 and cfg.overlay_y >= 0:
            self.win.geometry(f"+{cfg.overlay_x}+{cfg.overlay_y}")

    def set_status(self, text: str):
        if text:
            self.status.configure(text=text)
            self.status.pack(anchor="e", before=self.body)
        else:
            self.status.pack_forget()

    # -- dragging -------------------------------------------------------------
    def _start_drag(self, event):
        self._drag_offset = (event.x_root - self.win.winfo_x(),
                             event.y_root - self.win.winfo_y())

    def _drag(self, event):
        x = event.x_root - self._drag_offset[0]
        y = event.y_root - self._drag_offset[1]
        self.win.geometry(f"+{x}+{y}")

    def _end_drag(self, _event):
        if self.on_moved:
            self.on_moved(self.win.winfo_x(), self.win.winfo_y())

    # -- visibility -------------------------------------------------------------
    def show(self, translated: str, original: str = ""):
        self.body.configure(text=translated)
        self.original.configure(
            text=original if self.cfg.show_original else "")
        self.win.deiconify()
        self.win.lift()
        if self._hide_job:
            self.win.after_cancel(self._hide_job)
            self._hide_job = None
        if self.cfg.auto_hide_seconds > 0:
            self._hide_job = self.win.after(
                self.cfg.auto_hide_seconds * 1000, self.hide)

    def hide(self):
        self.win.withdraw()

    @property
    def visible(self) -> bool:
        return self.win.state() != "withdrawn"

    def toggle(self):
        if self.visible:
            self.hide()
        else:
            self.win.deiconify()
            self.win.lift()


class RegionSelector:
    """Full-screen dim layer: drag to pick the area to translate/watch."""

    def __init__(self, root: tk.Tk, on_done, prompt: str | None = None):
        self.on_done = on_done
        self.win = tk.Toplevel(root)
        self.win.attributes("-fullscreen", True)
        self.win.attributes("-topmost", True)
        self.win.attributes("-alpha", 0.35)
        self.win.configure(bg="black", cursor="crosshair")
        self.canvas = tk.Canvas(self.win, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_text(
            self.win.winfo_screenwidth() // 2, 40,
            text=prompt or "اسحب لتحديد المنطقة اللي عايز تترجمها — Esc للإلغاء",
            fill="white", font=("Segoe UI", 16, "bold"))
        self._start = None
        self._rect = None
        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<B1-Motion>", self._move)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.win.bind("<Escape>", lambda _e: self._finish(None))
        self.win.focus_force()

    def _press(self, event):
        self._start = (event.x_root, event.y_root)
        self._rect = self.canvas.create_rectangle(
            event.x, event.y, event.x, event.y, outline="#22d3ee", width=2)

    def _move(self, event):
        if self._rect and self._start:
            x0 = self._start[0] - self.win.winfo_rootx()
            y0 = self._start[1] - self.win.winfo_rooty()
            self.canvas.coords(self._rect, x0, y0, event.x, event.y)

    def _release(self, event):
        if not self._start:
            return self._finish(None)
        x0, y0 = self._start
        left, top = min(x0, event.x_root), min(y0, event.y_root)
        width, height = abs(event.x_root - x0), abs(event.y_root - y0)
        if width < 8 or height < 8:
            return self._finish(None)
        self._finish(Region(left, top, width, height))

    def _finish(self, region):
        self.win.destroy()
        self.on_done(region)
