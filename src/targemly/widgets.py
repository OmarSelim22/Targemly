"""Hand-drawn rounded widgets for Targemly's main window.

Tk's stock buttons are square and emoji glyphs render as missing-
glyph boxes on many Windows installs, so the interactive pieces are
drawn on Canvas instead: real rounded corners, a soft shadow, a
subtle vertical gradient, smooth hover/press animation, a staggered
entrance, and vector icons drawn with lines/shapes (no emoji font
needed). Everything scales with the display DPI factor passed in.
"""
from __future__ import annotations

import math
import tkinter as tk

from . import theme

# Icons drawn by draw_icon(); kept as data so tests can assert every
# button in the UI uses a drawable icon instead of an emoji glyph.
ICONS = frozenset({
    "play", "stop", "target", "text", "monitor", "eye", "gear",
    "clock", "download", "check", "tray", "exit", "globe", "spark",
})


def lerp_color(c1: str, c2: str, t: float) -> str:
    """Blend two #rrggbb colours; t is clamped to [0, 1]."""
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(
        f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def ease_out(t: float) -> float:
    """Cubic ease-out for hover/entrance motion; t clamped to [0, 1]."""
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def rounded_points(x0, y0, x1, y1, r):
    """Polygon points for a rounded rect (smooth=True does the rest)."""
    r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    return [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r,
            x1, y1, x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r,
            x0, y0 + r, x0, y0]


def draw_rounded(canvas, x0, y0, x1, y1, r, **kw):
    return canvas.create_polygon(
        rounded_points(x0, y0, x1, y1, r), smooth=True, **kw)


def parent_bg(parent, fallback=theme.BG):
    """Background colour of the widget behind a canvas.

    A canvas has no transparency in Tk, so its bg must match
    whatever it sits on (page, card body, ...) or the square
    corners outside the rounded shape show as dark squares.
    ttk frames report no bg of their own — they use the page BG.
    """
    try:
        bg = parent.cget("bg")
    except Exception:
        return fallback
    return bg if bg else fallback


def corner_inset(y, y0, y1, r):
    """Horizontal inset of a rounded rect's edge at height ``y``.

    0 along the straight sides, growing to ``r`` at the very top
    and bottom rows where the corner arc curves away.
    """
    r = max(0.0, min(r, (y1 - y0) / 2))
    if r == 0:
        return 0.0
    if y < y0 + r:
        dy = (y0 + r) - y
    elif y > y1 - r:
        dy = y - (y1 - r)
    else:
        return 0.0
    dy = min(dy, r)
    return r - math.sqrt(max(r * r - dy * dy, 0.0))


def gradient_bands(x0, y0, x1, y1, r, steps=None):
    """Horizontal gradient bands clipped to a rounded rect.

    Returns [(bx0, by0, bx1, by1, t), ...]. Each band's inset is
    the largest corner inset inside the band, so no band ever
    paints outside the rounded shape — the old approach (full
    rectangle + background squares over the corners) erased the
    gradient inside each corner square and left black squares.
    """
    height = max(1.0, y1 - y0)
    if steps is None:
        steps = max(18, int(height / 2))
    bands = []
    for i in range(steps):
        by0 = y0 + height * i / steps
        by1 = y0 + height * (i + 1) / steps + 1
        inset = max(corner_inset(by0, y0, y1, r),
                    corner_inset(min(by1, y1), y0, y1, r))
        bands.append((x0 + inset, by0, x1 - inset, by1, i / steps))
    return bands


def draw_gradient_rounded(canvas, x0, y0, x1, y1, r, top, bottom,
                          tags=None):
    """Fill a rounded rect with a vertical gradient, no squares.

    A solid rounded polygon in the mid colour goes down first so
    the hairline between a band edge and the corner arc blends
    instead of showing the canvas background.
    """
    kw = {"tags": tags} if tags else {}
    draw_rounded(canvas, x0, y0, x1, y1, r,
                 fill=lerp_color(top, bottom, 0.5), outline="", **kw)
    for bx0, by0, bx1, by1, t in gradient_bands(x0, y0, x1, y1, r):
        if bx1 > bx0:
            canvas.create_rectangle(
                bx0, by0, bx1, by1, outline="",
                fill=lerp_color(top, bottom, t), **kw)


def draw_icon(canvas, name, cx, cy, size, color, width=2):
    """Draw a simple vector icon centred at (cx, cy).

    ``size`` is the icon's bounding-box edge. Only lines/ovals/
    polygons — renders identically on every Windows font setup.
    """
    s = size / 2.0
    w = max(1, round(width))
    line = dict(fill=color, width=w, capstyle="round", joinstyle="round")
    if name == "play":
        canvas.create_polygon(cx - s * 0.55, cy - s * 0.8,
                              cx - s * 0.55, cy + s * 0.8,
                              cx + s * 0.85, cy, fill=color, outline="")
    elif name == "stop":
        canvas.create_rectangle(cx - s * 0.62, cy - s * 0.62,
                                cx + s * 0.62, cy + s * 0.62,
                                fill=color, outline="")
    elif name == "target":
        for f in (1.0, 0.62):
            canvas.create_oval(cx - s * f, cy - s * f, cx + s * f,
                               cy + s * f, outline=color, width=w)
        canvas.create_oval(cx - s * 0.22, cy - s * 0.22, cx + s * 0.22,
                           cy + s * 0.22, fill=color, outline="")
    elif name == "text":  # speech bubble with lines
        draw_rounded(canvas, cx - s, cy - s * 0.85, cx + s, cy + s * 0.45,
                     s * 0.45, outline=color, width=w, fill="")
        canvas.create_polygon(cx - s * 0.35, cy + s * 0.42,
                              cx - s * 0.35, cy + s * 0.95,
                              cx + s * 0.25, cy + s * 0.42,
                              outline=color, fill="", width=w)
        for dy in (-0.38, 0.02):
            canvas.create_line(cx - s * 0.55, cy + s * dy,
                               cx + s * 0.55, cy + s * dy, **line)
    elif name == "monitor":
        draw_rounded(canvas, cx - s, cy - s * 0.8, cx + s, cy + s * 0.55,
                     s * 0.25, outline=color, width=w, fill="")
        canvas.create_line(cx, cy + s * 0.55, cx, cy + s * 0.85, **line)
        canvas.create_line(cx - s * 0.5, cy + s * 0.92,
                           cx + s * 0.5, cy + s * 0.92, **line)
    elif name == "eye":
        pts = []
        for i in range(25):
            t = i / 24
            x = cx - s + 2 * s * t
            y = cy - math.sin(math.pi * t) * s * 0.72
            pts += [x, y]
        for i in range(24, -1, -1):
            t = i / 24
            x = cx - s + 2 * s * t
            y = cy + math.sin(math.pi * t) * s * 0.72
            pts += [x, y]
        canvas.create_polygon(pts, smooth=True, outline=color,
                              width=w, fill="")
        canvas.create_oval(cx - s * 0.34, cy - s * 0.34, cx + s * 0.34,
                           cy + s * 0.34, outline=color, width=w)
        canvas.create_oval(cx - s * 0.13, cy - s * 0.13, cx + s * 0.13,
                           cy + s * 0.13, fill=color, outline="")
    elif name == "gear":
        for i in range(8):
            a = i * math.pi / 4
            canvas.create_line(cx + math.cos(a) * s * 0.62,
                               cy + math.sin(a) * s * 0.62,
                               cx + math.cos(a) * s * 0.98,
                               cy + math.sin(a) * s * 0.98, **line)
        canvas.create_oval(cx - s * 0.62, cy - s * 0.62, cx + s * 0.62,
                           cy + s * 0.62, outline=color, width=w)
        canvas.create_oval(cx - s * 0.24, cy - s * 0.24, cx + s * 0.24,
                           cy + s * 0.24, outline=color, width=w)
    elif name == "clock":
        canvas.create_oval(cx - s * 0.92, cy - s * 0.92, cx + s * 0.92,
                           cy + s * 0.92, outline=color, width=w)
        canvas.create_line(cx, cy, cx, cy - s * 0.58, **line)
        canvas.create_line(cx, cy, cx + s * 0.42, cy + s * 0.18, **line)
    elif name == "download":
        canvas.create_line(cx, cy - s * 0.9, cx, cy + s * 0.35, **line)
        canvas.create_line(cx - s * 0.45, cy - s * 0.05, cx, cy + s * 0.45,
                           cx + s * 0.45, cy - s * 0.05, **line)
        canvas.create_line(cx - s * 0.85, cy + s * 0.85,
                           cx + s * 0.85, cy + s * 0.85, **line)
    elif name == "check":
        canvas.create_line(cx - s * 0.8, cy + s * 0.05, cx - s * 0.25,
                           cy + s * 0.65, cx + s * 0.85, cy - s * 0.7,
                           **line)
    elif name == "tray":  # minimize into tray: arrow into a tray
        canvas.create_line(cx, cy - s * 0.9, cx, cy + s * 0.1, **line)
        canvas.create_line(cx - s * 0.4, cy - s * 0.3, cx, cy + s * 0.18,
                           cx + s * 0.4, cy - s * 0.3, **line)
        canvas.create_line(cx - s, cy + s * 0.35, cx - s, cy + s * 0.85,
                           cx + s, cy + s * 0.85, cx + s, cy + s * 0.35,
                           **line)
    elif name == "exit":  # door + arrow out
        canvas.create_line(cx + s * 0.15, cy - s * 0.9, cx + s * 0.85,
                           cy - s * 0.9, cx + s * 0.85, cy + s * 0.9,
                           cx + s * 0.15, cy + s * 0.9, **line)
        canvas.create_line(cx - s * 0.95, cy, cx + s * 0.35, cy, **line)
        canvas.create_line(cx - s * 0.05, cy - s * 0.42, cx + s * 0.42, cy,
                           cx - s * 0.05, cy + s * 0.42, **line)
    elif name == "globe":
        canvas.create_oval(cx - s * 0.92, cy - s * 0.92, cx + s * 0.92,
                           cy + s * 0.92, outline=color, width=w)
        canvas.create_oval(cx - s * 0.42, cy - s * 0.92, cx + s * 0.42,
                           cy + s * 0.92, outline=color, width=w)
        canvas.create_line(cx - s * 0.92, cy, cx + s * 0.92, cy, **line)
    elif name == "spark":
        pts = []
        for i in range(8):
            a = i * math.pi / 4 - math.pi / 2
            r = s if i % 2 == 0 else s * 0.32
            pts += [cx + math.cos(a) * r, cy + math.sin(a) * r]
        canvas.create_polygon(pts, smooth=True, fill=color, outline="")
    else:  # unknown icon: plain dot, never a missing-glyph box
        canvas.create_oval(cx - s * 0.3, cy - s * 0.3, cx + s * 0.3,
                           cy + s * 0.3, fill=color, outline="")


class RoundedButton(tk.Canvas):
    """Canvas button: rounded, gradient, shadow, animated states.

    Drop-in for the ttk.Button uses in the main window: pack/grid it
    with fill/sticky, call ``configure(text=..., icon=...)`` later.
    ``variant`` is "primary" (calm violet), "surface" or "ghost".
    """

    _VARIANTS = {
        # (top, bottom, hover_top, hover_bottom, fg, icon, border)
        "primary": (theme.ACCENT_HOVER, theme.ACCENT, "#8b7bf5",
                    theme.ACCENT_HOVER, theme.ACCENT_FG,
                    theme.ACCENT_FG, theme.ACCENT_HOVER),
        "surface": (theme.SURFACE_2, theme.SURFACE, theme.SURFACE_HOVER,
                    theme.SURFACE_2, theme.FG, theme.PURPLE, theme.BORDER),
        "ghost": (theme.BG, theme.BG, theme.SURFACE_2, theme.SURFACE,
                  theme.MUTED, theme.MUTED, theme.BORDER),
    }

    def __init__(self, parent, text="", icon=None, command=None,
                 variant="surface", scale=1.0, height=52, font_size=12,
                 bold=False, bg=None, entrance_delay=0, **kw):
        # Canvas bg must match what's behind the button (page or
        # card) exactly, in every state, or corners show as squares.
        bg = bg or parent_bg(parent)
        self._scale = scale
        self._text = text
        self._icon = icon
        self._command = command
        self._variant = variant if variant in self._VARIANTS else "surface"
        self._font = (theme.FONT, font_size, "bold" if bold else "normal")
        self._bg = bg
        self._hover = 0.0        # 0..1 animated
        self._press = 0.0        # 0..1 animated
        self._enter = 0.0        # 0..1 entrance progress
        self._hover_target = 0.0
        self._press_target = 0.0
        self._anim_job = None
        self._focused = False
        super().__init__(parent, height=round(height * scale), bg=bg,
                         highlightthickness=0, cursor="hand2",
                         takefocus=1, **kw)
        self.bind("<Configure>", lambda _e: self._draw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<FocusIn>", lambda _e: self._set_focus(True))
        self.bind("<FocusOut>", lambda _e: self._set_focus(False))
        self.bind("<Return>", lambda _e: self._activate())
        self.bind("<space>", lambda _e: self._activate())
        if entrance_delay:
            self.after(entrance_delay, lambda: self._animate())
        else:
            self._animate()

    # ttk.Button-ish surface -------------------------------------------
    def configure(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        if "text" in kw:
            self._text = kw.pop("text")
        if "icon" in kw:
            self._icon = kw.pop("icon")
        if "command" in kw:
            self._command = kw.pop("command")
        if kw:
            super().configure(**kw)
        self._draw()

    config = configure

    def cget(self, key):
        if key == "text":
            return self._text
        if key == "icon":
            return self._icon
        return super().cget(key)

    # animation ----------------------------------------------------------
    def _animate(self):
        self._anim_job = None
        moving = False
        for attr, target, speed in (
                ("_enter", 1.0, 0.09),
                ("_hover", self._hover_target, 0.22),
                ("_press", self._press_target, 0.35)):
            cur = getattr(self, attr)
            if abs(cur - target) > 0.01:
                step = max(-speed, min(speed, target - cur))
                setattr(self, attr, cur + step)
                moving = True
            else:
                setattr(self, attr, target)
        self._draw()
        if moving:
            self._anim_job = self.after(16, self._animate)

    def _kick(self):
        if self._anim_job is None:
            self._anim_job = self.after(16, self._animate)

    def _on_enter(self, _e):
        self._hover_target = 1.0
        self._kick()

    def _on_leave(self, _e):
        self._hover_target = 0.0
        self._press_target = 0.0
        self._kick()

    def _on_press(self, _e):
        self.focus_set()
        self._press_target = 1.0
        self._kick()

    def _on_release(self, event):
        self._press_target = 0.0
        self._kick()
        if 0 <= event.x <= self.winfo_width() and \
                0 <= event.y <= self.winfo_height():
            self._activate()

    def _activate(self):
        if self._command:
            self._command()

    def _set_focus(self, focused):
        self._focused = focused
        self._draw()

    # drawing --------------------------------------------------------------
    def _draw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10 or h < 10:
            return
        s = self._scale
        top, bottom, htop, hbottom, fg, icon_fg, border = \
            self._VARIANTS[self._variant]
        hover = ease_out(self._hover)
        top = lerp_color(top, htop, hover)
        bottom = lerp_color(bottom, hbottom, hover)
        enter = ease_out(self._enter)
        # Entrance: fade in from the page background + rise into place.
        top = lerp_color(self._bg, top, enter)
        bottom = lerp_color(self._bg, bottom, enter)
        fg = lerp_color(self._bg, fg, enter)
        icon_fg = lerp_color(self._bg, icon_fg, enter)
        border = lerp_color(self._bg, border, enter)
        press = ease_out(self._press)
        inset = 2 + press * 2.5 * s
        lift = (1.0 - enter) * 10 * s + press * 1.5 * s
        radius = min(16 * s, (h - 2 * inset) / 2)

        c = self
        c.delete("all")
        x0, y0 = inset, inset + lift
        x1, y1 = w - inset, h - inset + lift - (1.0 - enter) * 10 * s
        y1 = min(y1, h - inset)
        # Soft shadow (fades as the button is pressed down).
        shadow = lerp_color(self._bg, "#000000",
                            0.45 * enter * (1.0 - 0.6 * press))
        draw_rounded(c, x0, y0 + 3 * s, x1, y1 + 3 * s, radius,
                     fill=shadow, outline="")
        # Vertical gradient clipped to the rounded shape itself —
        # never paint background squares over the corners.
        draw_gradient_rounded(c, x0, y0, x1, y1, radius, top, bottom)
        draw_rounded(c, x0, y0, x1, y1, radius, fill="",
                     outline=theme.CYAN if self._focused else border,
                     width=max(1, round((2 if self._focused else 1) * s)))
        # Top sheen line for a subtle glossy edge.
        c.create_line(x0 + radius, y0 + 1.5 * s, x1 - radius,
                      y0 + 1.5 * s,
                      fill=lerp_color(top, "#ffffff", 0.18 * enter),
                      width=max(1, round(s)))

        cy = (y0 + y1) / 2
        text_x = w / 2
        if self._icon:
            # Icon chip on the right (RTL start), text nudged left.
            chip = 30 * s
            chip_cx = x1 - 14 * s - chip / 2
            chip_bg = lerp_color(bottom, "#ffffff",
                                 0.14 + 0.10 * hover) \
                if self._variant == "primary" else \
                lerp_color(theme.SURFACE, theme.ACCENT, 0.25 + 0.2 * hover)
            chip_bg = lerp_color(self._bg, chip_bg, enter)
            c.create_oval(chip_cx - chip / 2, cy - chip / 2,
                          chip_cx + chip / 2, cy + chip / 2,
                          fill=chip_bg, outline="")
            draw_icon(c, self._icon, chip_cx, cy, 17 * s, icon_fg,
                      width=1.8 * s)
            text_x = (x0 + (chip_cx - chip / 2)) / 2 + 6 * s
        if self._text:
            c.create_text(text_x, cy, text=self._text, fill=fg,
                          font=self._font, anchor="center")


class RoundedCard(tk.Canvas):
    """Rounded gradient card hosting an inner frame (``card.body``).

    The canvas sizes itself to the inner frame's requested height and
    stretches it to the card width, so it behaves in pack/grid flow
    and inside the scrollable content area without clipping.
    """

    def __init__(self, parent, scale=1.0, bg=None,
                 fill_top=theme.GRADIENT_TOP,
                 fill_bottom=theme.GRADIENT_BOTTOM,
                 border=theme.BORDER, radius=20, padding=16, **kw):
        bg = bg or parent_bg(parent)
        self._scale = scale
        self._bg = bg
        self._fill_top = fill_top
        self._fill_bottom = fill_bottom
        self._border = border
        self._radius = radius
        self._padding = round(padding * scale)
        super().__init__(parent, bg=bg, highlightthickness=0, **kw)
        self.body = tk.Frame(self, bg=lerp_color(fill_top, fill_bottom, 0.35))
        self._window = self.create_window(
            self._padding, self._padding, window=self.body, anchor="nw")
        self.bind("<Configure>", self._on_configure)
        self.body.bind("<Configure>", self._on_body_configure)

    def _on_configure(self, event):
        width = max(10, event.width - 2 * self._padding)
        self.itemconfigure(self._window, width=width)
        self._draw()

    def _on_body_configure(self, _event=None):
        height = self.body.winfo_reqheight() + 2 * self._padding
        if abs(height - self.winfo_reqheight()) > 1:
            self.configure(height=height)
        self._draw()

    def _draw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10 or h < 10:
            return
        s = self._scale
        inset = 2
        x0, y0, x1, y1 = inset, inset, w - inset, h - inset - 2 * s
        radius = min(self._radius * s, (y1 - y0) / 2)
        c = self
        c.delete("card")
        shadow = lerp_color(self._bg, "#000000", 0.4)
        draw_rounded(c, x0, y0 + 3 * s, x1, y1 + 3 * s, radius,
                     fill=shadow, outline="", tags="card")
        draw_gradient_rounded(c, x0, y0, x1, y1, radius,
                              self._fill_top, self._fill_bottom,
                              tags="card")
        draw_rounded(c, x0, y0, x1, y1, radius, fill="",
                     outline=self._border,
                     width=max(1, round(s)), tags="card")
        c.tag_lower("card")


class PulseDot(tk.Canvas):
    """Status dot with a soft expanding halo while active."""

    def __init__(self, parent, scale=1.0, bg=None, **kw):
        bg = bg or parent_bg(parent, fallback=theme.SURFACE)
        self._scale = scale
        self._bg = bg
        self._active = False
        self._phase = 0.0
        self._job = None
        size = round(26 * scale)
        super().__init__(parent, width=size, height=size, bg=bg,
                         highlightthickness=0, **kw)
        self._draw()

    def set_active(self, active: bool):
        self._active = active
        if active and self._job is None:
            self._tick()
        elif not active:
            if self._job is not None:
                self.after_cancel(self._job)
                self._job = None
            self._draw()

    def _tick(self):
        self._phase = (self._phase + 0.045) % 1.0
        self._draw()
        self._job = self.after(40, self._tick) if self._active else None

    def _draw(self):
        w = self.winfo_width() or round(26 * self._scale)
        h = self.winfo_height() or w
        cx, cy = w / 2, h / 2
        s = self._scale
        self.delete("all")
        if self._active:
            halo_r = (5 + 7 * self._phase) * s
            halo = lerp_color(theme.TEAL, self._bg, self._phase)
            self.create_oval(cx - halo_r, cy - halo_r, cx + halo_r,
                             cy + halo_r, outline=halo,
                             width=max(1, round(1.6 * s)))
            core = theme.TEAL
        else:
            core = theme.MUTED
        r = 5 * s
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=core,
                         outline="")
