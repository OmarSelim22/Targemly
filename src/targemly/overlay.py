"""Transparent always-on-top overlay + region selector (tkinter).

Design: a rounded, gradient dark card with a soft shadow, a cyan->purple
accent bar, a "ترجملي" badge, large clear Arabic text and a gentle
fade-in. Windows-first via the -transparentcolor trick so only the card
floats over the game; falls back to a semi-opaque window elsewhere.
"""
from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

from . import theme
from .capture import Region
from .widgets import draw_icon, ease_out, lerp_color
from .config import Config

_TRANSPARENT = "#010203"
_WIDTH = 760
_PAD = 26
_RADIUS = 28

# Clear window controls on the card itself (top-left): close button closes the
# overlay, — hides/minimizes it. Big enough to hit mid-game.
_CLOSE_BOX = (18, 22, 52, 56)
_MIN_BOX = (60, 22, 94, 56)


def control_at(x: int, y: int) -> str | None:
    """Which overlay control is at canvas point (x, y)? Pure/testable."""
    for name, (x0, y0, x1, y1) in (("close", _CLOSE_BOX),
                                   ("minimize", _MIN_BOX)):
        if x0 <= x <= x1 and y0 <= y <= y1:
            return name
    return None


_lerp_color = lerp_color


def _wrap(text: str, font: tkfont.Font, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if font.measure(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


class Overlay:
    """Draggable rounded gradient translation card floating over the game."""

    def __init__(self, root: tk.Tk, cfg: Config, on_moved=None,
                 on_close=None):
        self.cfg = cfg
        self.on_moved = on_moved
        self.on_close = on_close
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
            self.win.configure(bg=theme.BG)
        self.canvas = tk.Canvas(self.win, width=_WIDTH, height=180,
                                bg=_TRANSPARENT if self._transparent_ok
                                else theme.BG, highlightthickness=0)
        self.canvas.pack()
        self._status = ""
        self._translated = ""
        self._original = ""
        self._fade_job = None
        self._hover_control = None
        self._pulse_phase = 0.0
        self._pulse_job = None
        self._slide_job = None
        self._hide_job = None
        self._drag_offset = (0, 0)
        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._end_drag)
        self.canvas.bind("<Button-3>", lambda _e: self.hide())
        self.canvas.bind("<Motion>", self._motion)
        self.canvas.bind("<Leave>", self._leave)
        if cfg.overlay_x >= 0 and cfg.overlay_y >= 0:
            self.win.geometry(f"+{cfg.overlay_x}+{cfg.overlay_y}")
        else:
            sw, sh = self.win.winfo_screenwidth(), self.win.winfo_screenheight()
            self.win.geometry(f"+{sw // 2 - _WIDTH // 2}+{sh - 300}")
        self.win.withdraw()

    # -- drawing ------------------------------------------------------------
    def _rounded(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r,
               x1, y1, x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r,
               x0, y0 + r, x0, y0]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _draw(self):
        c = self.canvas
        c.delete("all")
        body_font = tkfont.Font(family=theme.FONT,
                                size=max(16, self.cfg.overlay_font_size),
                                weight="bold")
        orig_font = tkfont.Font(family=theme.FONT, size=11)
        inner = _WIDTH - 2 * _PAD - 24
        body_lines = _wrap(self._translated, body_font, inner)
        orig_lines = (_wrap(self._original, orig_font, inner)
                      if self._original and self.cfg.show_original else [])
        line_h = body_font.metrics("linespace") + 6
        height = 64 + line_h * len(body_lines)
        if orig_lines:
            height += 14 + 18 * len(orig_lines)
        height += _PAD
        c.configure(height=height + 16)
        # soft shadow
        for i, alpha in enumerate((0.35, 0.22, 0.12)):
            off = 4 + i * 3
            self._rounded(8 + off, 8 + off, _WIDTH - 8 + off, height + off,
                          _RADIUS, fill=_lerp_color("#000000", theme.BG, alpha),
                          outline="")
        # gradient body (horizontal bands clipped by rounded outline redraw)
        steps = 28
        for i in range(steps):
            y0 = 8 + (height - 8) * i / steps
            y1 = 8 + (height - 8) * (i + 1) / steps + 1
            col = _lerp_color(theme.GRADIENT_TOP, theme.GRADIENT_BOTTOM,
                              i / steps)
            c.create_rectangle(8, y0, _WIDTH - 8, y1, fill=col, outline="")
        # cover square corners outside the rounded card
        bg = _TRANSPARENT if self._transparent_ok else theme.BG
        for (x0, y0) in ((8, 8), (_WIDTH - 8 - _RADIUS, 8),
                         (8, height - _RADIUS), (_WIDTH - 8 - _RADIUS,
                                                  height - _RADIUS)):
            c.create_rectangle(x0, y0, x0 + _RADIUS, y0 + _RADIUS,
                               fill=bg, outline="")
        self._rounded(8, 8, _WIDTH - 8, height, _RADIUS, fill="",
                      outline=theme.BORDER, width=1)
        # accent bar (cyan -> purple segments) on the right (RTL start)
        seg = 14
        for i in range(seg):
            y0 = 30 + (height - 60) * i / seg
            y1 = 30 + (height - 60) * (i + 1) / seg
            c.create_rectangle(_WIDTH - 22, y0, _WIDTH - 16, y1,
                               fill=_lerp_color(theme.CYAN, theme.PURPLE,
                                                i / seg), outline="")
        # badge
        badge_w = 118
        bx1 = _WIDTH - 40
        self._rounded(bx1 - badge_w, 24, bx1, 56, 16,
                      fill=theme.SURFACE_2, outline=theme.BORDER)
        pulse = 0.5 + 0.5 * __import__("math").sin(
            self._pulse_phase * 6.283)
        halo_r = 7 + 4 * pulse
        c.create_oval(bx1 - 24 - halo_r, 40 - halo_r, bx1 - 24 + halo_r,
                      40 + halo_r, outline=_lerp_color(
                          theme.CYAN, theme.GRADIENT_TOP, 0.55),
                      width=2)
        c.create_oval(bx1 - 30, 34, bx1 - 18, 46, fill=theme.CYAN, outline="")
        c.create_text(bx1 - 38, 40, text="ترجملي", anchor="e",
                      fill=theme.FG, font=(theme.FONT, 13, "bold"))
        # Close / minimize controls (top-left, always visible):
        # round chips with drawn glyphs, brightening on hover.
        for name, (x0, y0, x1, y1) in (("close", _CLOSE_BOX),
                                       ("minimize", _MIN_BOX)):
            hovered = self._hover_control == name
            chip = theme.ACCENT if (hovered and name == "close") else \
                theme.SURFACE_HOVER if hovered else theme.SURFACE_2
            c.create_oval(x0, y0, x1, y1, fill=chip,
                          outline=theme.BORDER)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if name == "close":
                d = 6
                for dx, dy in ((-d, -d), (d, -d)):
                    c.create_line(cx + dx, cy + dy, cx - dx, cy - dy,
                                  fill=theme.FG, width=2,
                                  capstyle="round")
            else:
                c.create_line(cx - 7, cy, cx + 7, cy, fill=theme.FG,
                              width=2, capstyle="round")
        if self._status:
            c.create_text(106, 40, text=self._status, anchor="w",
                          fill=theme.TEAL, font=(theme.FONT, 11, "bold"))
        y = 78
        for line in body_lines:
            c.create_text(_WIDTH - 44, y, text=line, anchor="ne",
                          fill=self.cfg.overlay_fg, font=body_font)
            y += line_h
        if orig_lines:
            y += 8
            c.create_line(_PAD + 8, y, _WIDTH - 44, y, fill=theme.BORDER)
            y += 10
            for line in orig_lines:
                c.create_text(_PAD + 8, y, text=line, anchor="nw",
                              fill=theme.MUTED, font=orig_font)
                y += 18

    # -- public API -----------------------------------------------------------
    def apply_config(self, cfg: Config):
        self.cfg = cfg
        if cfg.overlay_x >= 0 and cfg.overlay_y >= 0:
            self.win.geometry(f"+{cfg.overlay_x}+{cfg.overlay_y}")
        if self.visible:
            self._draw()

    def set_status(self, text: str):
        self._status = text
        if self.visible:
            self._draw()

    def show(self, translated: str, original: str = ""):
        self._translated = translated
        self._original = original
        self._draw()
        self.win.deiconify()
        self.win.lift()
        self._fade_in()
        self._slide_in()
        self._start_pulse()
        if self._hide_job:
            self.win.after_cancel(self._hide_job)
            self._hide_job = None
        if self.cfg.auto_hide_seconds > 0:
            self._hide_job = self.win.after(
                self.cfg.auto_hide_seconds * 1000, self.hide)

    def _fade_in(self, step=0):
        try:
            target = self.cfg.overlay_opacity
            self.win.attributes("-alpha", min(target, 0.15 + step * 0.17))
        except tk.TclError:
            return
        if step < 5:
            self._fade_job = self.win.after(28, lambda: self._fade_in(step + 1))

    def _slide_in(self, step=0):
        # Rise 18px into place with ease-out while fading in.
        if step == 0:
            self._slide_from = self.win.winfo_y()
        offset = round(18 * (1 - ease_out(step / 6)))
        self.win.geometry(f"+{self.win.winfo_x()}"
                          f"+{self._slide_from + offset}")
        if step < 6:
            self._slide_job = self.win.after(
                24, lambda: self._slide_in(step + 1))

    def _start_pulse(self):
        if self._pulse_job is None:
            self._pulse_tick()

    def _pulse_tick(self):
        if not self.visible:
            self._pulse_job = None
            return
        self._pulse_phase = (self._pulse_phase + 0.04) % 1.0
        self._draw()
        self._pulse_job = self.win.after(90, self._pulse_tick)

    def _motion(self, event):
        control = control_at(event.x, event.y)
        self.canvas.configure(
            cursor="hand2" if control else "fleur")
        if control != self._hover_control:
            self._hover_control = control
            self._draw()

    def _leave(self, _event):
        if self._hover_control is not None:
            self._hover_control = None
            self._draw()

    def hide(self):
        if self._pulse_job is not None:
            self.win.after_cancel(self._pulse_job)
            self._pulse_job = None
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
            self._fade_in()
            self._start_pulse()

    # -- dragging / controls --------------------------------------------------
    def _press(self, event):
        control = control_at(event.x, event.y)
        if control == "close":
            self.hide()
            if self.on_close:
                self.on_close()
            return
        if control == "minimize":
            self.hide()
            return
        self._start_drag(event)

    def _start_drag(self, event):
        self._drag_offset = (event.x_root - self.win.winfo_x(),
                             event.y_root - self.win.winfo_y())

    def _drag(self, event):
        self.win.geometry(f"+{event.x_root - self._drag_offset[0]}"
                          f"+{event.y_root - self._drag_offset[1]}")

    def _end_drag(self, _event):
        if self.on_moved:
            self.on_moved(self.win.winfo_x(), self.win.winfo_y())


class RegionSelector:
    """Full-screen dim layer: drag to pick the area to translate/watch."""

    def __init__(self, root: tk.Tk, on_done, prompt: str | None = None):
        self.on_done = on_done
        self.win = tk.Toplevel(root)
        self.win.attributes("-fullscreen", True)
        self.win.attributes("-topmost", True)
        self.win.attributes("-alpha", 0.45)
        self.win.configure(bg="#05070f", cursor="crosshair")
        self.canvas = tk.Canvas(self.win, bg="#05070f", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        sw = self.win.winfo_screenwidth()
        from .widgets import draw_rounded
        draw_rounded(self.canvas, sw // 2 - 360, 24, sw // 2 + 360, 84,
                     30, fill=theme.SURFACE, outline=theme.CYAN, width=2)
        self.canvas.create_text(
            sw // 2, 54,
            text=prompt or "اسحب لتحديد منطقة الحوار — Esc للإلغاء",
            fill="white", font=(theme.FONT, 16, "bold"))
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
            event.x, event.y, event.x, event.y, outline=theme.CYAN, width=3)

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
