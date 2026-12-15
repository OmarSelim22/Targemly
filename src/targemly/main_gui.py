"""Targemly main window: a normal, friendly GUI with buttons.

This is the window gamers see when they double-click Targemly.exe —
no commands, no sticky overlay. It can be minimized like any app,
hidden to the system tray, and it walks first-time users through
setup in simple Arabic, step by step, inside the window itself.
The translation overlay only appears while translating.

Layout is responsive: the content area scrolls (mouse wheel too),
the footer (Tray / Quit / hotkeys) is pinned so it is never cut
off, text wraps to the current width, and geometry/padding scale
with the display DPI so nothing is clipped at small or maximized
sizes.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import theme
from .config import Config
from .dpi import apply_tk_scaling, clamp_window_size
from .settings_gui import _style
from .widgets import PulseDot, RoundedButton, RoundedCard, draw_icon


# Pure label helpers (unit-tested without a display).
def auto_button_label(running: bool) -> str:
    # No emoji glyphs: the play/stop icon is drawn on the button.
    return "إيقاف الترجمة التلقائية" if running else \
        "بدء الترجمة التلقائية"


def auto_button_icon(running: bool) -> str:
    return "stop" if running else "play"


def status_line(auto_running: bool, region_ready: bool,
                setup_ready: bool) -> str:
    if not setup_ready:
        return "محتاجين خطوة التثبيت اللي تحت الأول"
    if auto_running:
        return "الترجمة التلقائية شغالة — العب براحتك"
    if region_ready:
        return "جاهز! دوس «بدء الترجمة التلقائية» أو حدّد منطقة جديدة"
    return "جاهز! أول خطوة: حدّد منطقة الحوار في اللعبة"


FIRST_RUN_STEPS = [
    ("١", "افتح اللعبة وخلّيها Borderless Windowed",
     "من إعدادات الجرافيك في اللعبة اختار Borderless أو Windowed "
     "بدل Fullscreen، عشان الترجمة تظهر فوقها."),
    ("٢", "حدّد منطقة الحوار",
     "دوس زرار «تحديد منطقة الحوار» واسحب بالماوس حوالين صندوق "
     "الكلام في اللعبة. مرة واحدة بس وبيتحفظ."),
    ("٣", "شغّل الترجمة التلقائية والعب",
     "دوس «بدء الترجمة التلقائية» — كل حوار جديد هيتترجم لوحده "
     "ويظهر فوق اللعبة. صغّر النافذة دي عادي وكمل لعب."),
]

# Base (96-DPI) window metrics; multiplied by the DPI scale factor.
BASE_WIDTH = 600
BASE_HEIGHT = 800
MIN_WIDTH = 440
MIN_HEIGHT = 520


class MainWindow:
    """Normal top-level window; the app object owns all behaviour."""

    def __init__(self, root: tk.Tk, cfg: Config, callbacks: dict,
                 setup_status, version: str = ""):
        self.root = root
        self.cfg = cfg
        self.cb = callbacks
        self.version = version
        self._wrap_labels: list[tuple[tk.Widget, int]] = []
        # Sharp text on scaled displays: fonts scale with real DPI,
        # and we scale pixel geometry/padding by the same factor.
        self.scale = apply_tk_scaling(root)
        root.title("ترجملي — Targemly")
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        width, height = clamp_window_size(
            round(BASE_WIDTH * self.scale), round(BASE_HEIGHT * self.scale),
            screen_w, screen_h)
        root.geometry(f"{width}x{height}")
        min_w, min_h = clamp_window_size(
            round(MIN_WIDTH * self.scale), round(MIN_HEIGHT * self.scale),
            screen_w, screen_h)
        root.minsize(min_w, min_h)
        _style(root, scale=self.scale)
        self._icon_photo = None
        self._apply_icon()
        self._build(setup_status)

    def _s(self, value: float) -> int:
        """Scale a 96-DPI pixel value to the current display."""
        return max(1, round(value * self.scale))

    # -- icon ---------------------------------------------------------------
    def _apply_icon(self):
        try:
            from PIL import ImageTk
            from .icon import make_icon_image
            # Render at display resolution so the icon stays crisp.
            self._icon_photo = ImageTk.PhotoImage(
                make_icon_image(self._s(64)))
            self.root.iconphoto(True, self._icon_photo)
        except Exception:
            pass
        # Windows taskbar/title icon from the bundled .ico when present.
        try:
            from .icon import asset_path
            ico = asset_path("targemly.ico")
            if ico:
                self.root.iconbitmap(str(ico))
        except Exception:
            pass

    # -- layout ---------------------------------------------------------------
    def _build(self, setup_status):
        # Pinned footer first (packed at the bottom) so Tray/Quit and
        # the hotkeys hint are ALWAYS visible, whatever the size.
        self._build_footer()

        # Scrollable content area fills the rest. If the window is
        # small (or maximized on a short screen) nothing is clipped:
        # everything is reachable by scrolling / mouse wheel.
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)
        self._canvas = tk.Canvas(container, bg=theme.BG,
                                 highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical",
                                  command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        frame = ttk.Frame(self._canvas, padding=self._s(20))
        self._content = frame
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", self._on_content_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._bind_mousewheel(self._canvas)
        self._bind_mousewheel(frame)
        frame.columnconfigure(0, weight=1)

        # Header: icon + name + tagline.
        header = ttk.Frame(frame)
        header.pack(fill="x")
        try:
            from PIL import ImageTk
            from .icon import make_icon_image
            self._logo_photo = ImageTk.PhotoImage(
                make_icon_image(self._s(72)))
            tk.Label(header, image=self._logo_photo,
                     bg=theme.BG).pack(side="right", padx=(self._s(10), 0))
        except Exception:
            self._logo_photo = None
        titles = ttk.Frame(header)
        titles.pack(side="right", fill="x", expand=True)
        ttk.Label(titles, text="ترجملي", style="Header.TLabel").pack(
            anchor="e")
        ttk.Label(titles,
                  text="ترجمة فورية للعربي فوق أي لعبة",
                  style="Sub.TLabel").pack(anchor="e")

        # Gradient accent line under the header.
        accent = tk.Canvas(frame, height=self._s(4), bg=theme.BG,
                           highlightthickness=0)
        accent.pack(fill="x", pady=(self._s(14), 0))

        def _draw_accent(event, c=accent):
            c.delete("all")
            seg = 40
            from .widgets import lerp_color
            for i in range(seg):
                x0 = event.width * i / seg
                x1 = event.width * (i + 1) / seg + 1
                c.create_rectangle(
                    x0, 0, x1, event.height, outline="",
                    fill=lerp_color(theme.CYAN, theme.ACCENT, i / seg))
        accent.bind("<Configure>", _draw_accent)

        # Status pill: rounded card + pulsing dot while auto runs.
        status_card = RoundedCard(frame, scale=self.scale, radius=18,
                                  padding=10)
        status_card.pack(fill="x", pady=(self._s(12), self._s(10)))
        self._pulse = PulseDot(status_card.body, scale=self.scale,
                               bg=status_card.body.cget("bg"))
        self._pulse.pack(side="right", padx=(self._s(4), self._s(8)))
        self._status = tk.StringVar(value="")
        status_lbl = tk.Label(status_card.body, textvariable=self._status,
                              bg=status_card.body.cget("bg"),
                              fg=theme.TEAL,
                              font=(theme.FONT, 12, "bold"),
                              justify="right")
        status_lbl.pack(side="right", fill="x", expand=True)
        self._wrap_labels.append((status_lbl, 110))

        # Setup / first-run guide (shown until dismissed or ready+done).
        self._guide = ttk.Frame(frame)
        self._guide.pack(fill="x")
        self._render_guide(setup_status)

        # Main actions.
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(self._s(6), 0))
        actions.columnconfigure(0, weight=1, uniform="actions")
        actions.columnconfigure(1, weight=1, uniform="actions")
        self._auto_btn = RoundedButton(
            actions, text=auto_button_label(False),
            icon=auto_button_icon(False), variant="primary",
            scale=self.scale, height=62, font_size=14, bold=True,
            entrance_delay=60,
            command=lambda: self.cb["toggle_auto"]())
        self._auto_btn.grid(row=0, column=0, columnspan=2, sticky="ew",
                            pady=self._s(4))
        buttons = [
            ("تحديد منطقة الحوار", "target", "repick_region"),
            ("ترجمة منطقة مرة واحدة", "text", "select_region"),
            ("ترجمة الشاشة كلها", "monitor", "fullscreen"),
            ("إظهار/إخفاء الترجمة", "eye", "toggle_overlay"),
            ("الإعدادات", "gear", "settings"),
            ("سجل الترجمات", "clock", "history"),
        ]
        for i, (label, icon, key) in enumerate(buttons):
            RoundedButton(actions, text=label, icon=icon,
                          scale=self.scale, height=56,
                          entrance_delay=120 + i * 55,
                          command=lambda k=key: self.cb[k]()).grid(
                row=1 + i // 2, column=1 - (i % 2), sticky="ew",
                padx=self._s(3), pady=self._s(3))

        # Last translation preview.
        ttk.Label(frame, text="آخر ترجمة", style="Sub.TLabel").pack(
            anchor="e", pady=(self._s(14), self._s(2)))
        last_card = RoundedCard(frame, scale=self.scale, radius=18,
                                padding=12)
        last_card.pack(fill="x")
        self._last = tk.Text(last_card.body, height=4,
                             bg=last_card.body.cget("bg"),
                             fg=theme.FG, wrap="word",
                             font=(theme.FONT, 12),
                             padx=self._s(6), pady=self._s(4),
                             relief="flat", highlightthickness=0,
                             insertbackground=theme.FG)
        self._last.pack(fill="x")
        self._last.insert("end", "لسه مفيش ترجمة. شغّل الترجمة التلقائية "
                                 "أو حدّد منطقة من اللعبة.")
        self._last.configure(state="disabled")
        # Let wheel events over the preview scroll the page, not trap.
        self._bind_mousewheel(self._last)
        self._bind_wheel_tree(frame)

    def _build_footer(self):
        footer = ttk.Frame(self.root, padding=(self._s(20), self._s(8),
                                              self._s(20), self._s(12)))
        footer.pack(side="bottom", fill="x")
        row = ttk.Frame(footer)
        row.pack(fill="x")
        RoundedButton(row, text="تصغير للـ Tray", icon="tray",
                      variant="ghost", scale=self.scale, height=44,
                      font_size=11,
                      command=lambda: self.cb["hide_to_tray"]()).pack(
            side="right", padx=self._s(3), fill="x", expand=True)
        RoundedButton(row, text="خروج", icon="exit", variant="ghost",
                      scale=self.scale, height=44, font_size=11,
                      command=lambda: self.cb["quit"]()).pack(
            side="left", padx=self._s(3), fill="x", expand=True)
        if self.version:
            ttk.Label(row, text=f"Targemly v{self.version}",
                      style="Sub.TLabel").pack(side="left",
                                                padx=self._s(8))
        hint = (f"اختصارات: {self.cfg.hotkey_auto} ترجمة تلقائية • "
                f"{self.cfg.hotkey_region} تحديد منطقة • "
                f"{self.cfg.hotkey_toggle_overlay} إخفاء الترجمة")
        hint_lbl = ttk.Label(footer, text=hint, style="Sub.TLabel",
                             justify="right")
        hint_lbl.pack(anchor="e", pady=(self._s(6), 0))
        self._wrap_labels.append((hint_lbl, 40))

    # -- responsive behaviour ---------------------------------------------------
    def _on_content_configure(self, _event=None):
        self._canvas.configure(
            scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        # Content always matches the visible width (no horizontal
        # clipping when maximized or shrunk), and wrapping text
        # re-wraps to the new width.
        # Cap the column width so maximized windows stay readable
        # instead of stretching buttons across the whole screen.
        content_w = min(event.width, self._s(780))
        self._canvas.coords(self._canvas_window,
                            (event.width - content_w) // 2, 0)
        self._canvas.itemconfigure(self._canvas_window, width=content_w)
        self._apply_wrap(content_w)

    def _apply_wrap(self, width):
        for widget, margin in self._wrap_labels:
            try:
                widget.configure(
                    wraplength=max(self._s(200),
                                   width - self._s(margin)))
            except tk.TclError:
                pass

    def _bind_mousewheel(self, widget):
        def on_wheel(event):
            if getattr(event, "num", None) == 4:      # Linux scroll up
                delta = -1
            elif getattr(event, "num", None) == 5:    # Linux scroll down
                delta = 1
            else:                                     # Windows/macOS
                delta = -1 if event.delta > 0 else 1
            self._canvas.yview_scroll(delta, "units")
            return "break"
        widget.bind("<MouseWheel>", on_wheel)
        widget.bind("<Button-4>", on_wheel)
        widget.bind("<Button-5>", on_wheel)

    def _render_guide(self, setup_status):
        for child in self._guide.winfo_children():
            child.destroy()
        # Drop stale wrap labels from the previous guide render.
        self._wrap_labels = [
            (w, m) for w, m in self._wrap_labels if w.winfo_exists()]
        show_guide = (not setup_status.ready) or \
            (not self.cfg.first_run_done)
        if not show_guide:
            return
        card = RoundedCard(self._guide, scale=self.scale, radius=20,
                           padding=16)
        card.pack(fill="x", pady=(0, self._s(8)))
        box = card.body
        card_bg = box.cget("bg")
        title = ("أول مرة؟ امشِ معايا خطوة خطوة"
                 if setup_status.ready
                 else "قبل ما نبدأ — خطوة تثبيت واحدة")
        tk.Label(box, text=title, bg=card_bg, fg=theme.PURPLE,
                 font=(theme.FONT, 12, "bold")).pack(anchor="e",
                                                      pady=(0, self._s(8)))
        if not setup_status.ready:
            tk.Label(box, text=setup_status.headline_ar, bg=card_bg,
                     fg=theme.FG,
                     font=(theme.FONT, 13, "bold")).pack(anchor="e")
            detail = tk.Label(box, text=setup_status.detail_ar,
                              bg=card_bg, fg=theme.MUTED,
                              font=(theme.FONT, 11), justify="right")
            detail.pack(anchor="e", pady=(self._s(2), self._s(10)))
            self._wrap_labels.append((detail, 96))
            self._install_btn = RoundedButton(
                box, text="ثبّت Tesseract دلوقتي (ضغطة واحدة)",
                icon="download", variant="primary", scale=self.scale,
                height=58, font_size=13, bold=True, bg=card_bg,
                command=lambda: self.cb["install_tesseract"]())
            self._install_btn.pack(fill="x")
            RoundedButton(
                box, text="أو افتح صفحة التنزيل بنفسك", icon="globe",
                variant="ghost", scale=self.scale, height=48,
                font_size=11, bg=card_bg,
                command=lambda: self.cb["open_tesseract_page"]()
                ).pack(fill="x", pady=(self._s(6), 0))
            self._install_status = tk.StringVar(value="")
            install_lbl = tk.Label(
                box, textvariable=self._install_status, bg=card_bg,
                fg=theme.MUTED, font=(theme.FONT, 11), justify="right")
            install_lbl.pack(anchor="e", pady=(self._s(6), 0))
            self._wrap_labels.append((install_lbl, 96))
            self._bind_wheel_tree(box)
            return
        for number, step_title, detail_text in FIRST_RUN_STEPS:
            row = tk.Frame(box, bg=card_bg)
            row.pack(fill="x", pady=self._s(4))
            # Number in a drawn circle, not a square label.
            badge = tk.Canvas(row, width=self._s(36), height=self._s(36),
                              bg=card_bg, highlightthickness=0)
            badge.pack(side="right", padx=(self._s(10), 0))
            d = self._s(34)
            badge.create_oval(1, 1, d, d, fill=theme.ACCENT, outline="")
            badge.create_text(d / 2 + 1, d / 2 + 1, text=number,
                              fill=theme.ACCENT_FG,
                              font=(theme.FONT, 14, "bold"))
            texts = tk.Frame(row, bg=card_bg)
            texts.pack(side="right", fill="x", expand=True)
            tk.Label(texts, text=step_title, bg=card_bg, fg=theme.FG,
                     font=(theme.FONT, 12, "bold")).pack(anchor="e")
            detail = tk.Label(texts, text=detail_text, bg=card_bg,
                              fg=theme.MUTED, font=(theme.FONT, 11),
                              justify="right")
            detail.pack(anchor="e")
            self._wrap_labels.append((detail, 140))
        RoundedButton(box, text="تمام، فهمت", icon="check",
                      variant="primary", scale=self.scale, height=52,
                      bold=True, bg=card_bg,
                      command=lambda: self.cb["dismiss_guide"]()).pack(
            fill="x", pady=(self._s(10), 0))
        self._bind_wheel_tree(box)

    def _bind_wheel_tree(self, widget):
        """Mouse wheel over any child scrolls the page, never traps."""
        self._bind_mousewheel(widget)
        for child in widget.winfo_children():
            self._bind_wheel_tree(child)

    # -- updates from the app -------------------------------------------------
    def refresh(self, *, auto_running: bool, region_ready: bool,
                setup_status):
        self._auto_btn.configure(text=auto_button_label(auto_running),
                                 icon=auto_button_icon(auto_running))
        self._pulse.set_active(auto_running)
        self._status.set(status_line(auto_running, region_ready,
                                     setup_status.ready))
        self._render_guide(setup_status)
        # Re-apply wrapping for the freshly rendered guide.
        width = self._canvas.winfo_width()
        if width > 1:
            self._apply_wrap(width)

    def set_install_status(self, text: str):
        var = getattr(self, "_install_status", None)
        if var is not None:
            var.set(text)

    def show_translation(self, translated: str, original: str = ""):
        self._last.configure(state="normal")
        self._last.delete("1.0", "end")
        self._last.insert("end", translated)
        if original:
            self._last.insert("end", f"\n\n{original}")
        self._last.configure(state="disabled")

    def show(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def hide(self):
        self.root.withdraw()
