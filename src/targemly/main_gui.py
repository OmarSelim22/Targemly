"""Targemly main window: a normal, friendly GUI with buttons.

This is the window gamers see when they double-click Targemly.exe —
no commands, no sticky overlay. It can be minimized like any app,
hidden to the system tray, and it walks first-time users through
setup in simple Arabic, step by step, inside the window itself.
The translation overlay only appears while translating.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import theme
from .config import Config
from .settings_gui import _style

# Pure label helpers (unit-tested without a display).
def auto_button_label(running: bool) -> str:
    return "⏹  إيقاف الترجمة التلقائية" if running else \
        "▶  بدء الترجمة التلقائية"


def status_line(auto_running: bool, region_ready: bool,
                setup_ready: bool) -> str:
    if not setup_ready:
        return "محتاجين خطوة التثبيت اللي تحت الأول 👇"
    if auto_running:
        return "● الترجمة التلقائية شغالة — العب براحتك"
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


class MainWindow:
    """Normal top-level window; the app object owns all behaviour."""

    def __init__(self, root: tk.Tk, cfg: Config, callbacks: dict,
                 setup_status, version: str = ""):
        self.root = root
        self.cfg = cfg
        self.cb = callbacks
        self.version = version
        root.title("ترجملي — Targemly")
        root.geometry("560x720")
        root.minsize(480, 600)
        _style(root)
        self._icon_photo = None
        self._apply_icon()
        self._build(setup_status)

    # -- icon ---------------------------------------------------------------
    def _apply_icon(self):
        try:
            from PIL import ImageTk
            from .icon import make_icon_image
            self._icon_photo = ImageTk.PhotoImage(make_icon_image(64))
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
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)

        # Header: icon + name + tagline.
        header = ttk.Frame(frame)
        header.pack(fill="x")
        try:
            from PIL import ImageTk
            from .icon import make_icon_image
            self._logo_photo = ImageTk.PhotoImage(make_icon_image(72))
            tk.Label(header, image=self._logo_photo,
                     bg=theme.BG).pack(side="right", padx=(10, 0))
        except Exception:
            self._logo_photo = None
        titles = ttk.Frame(header)
        titles.pack(side="right", fill="x", expand=True)
        ttk.Label(titles, text="ترجملي", style="Header.TLabel").pack(
            anchor="e")
        ttk.Label(titles,
                  text="ترجمة فورية للعربي فوق أي لعبة 🎮",
                  style="Sub.TLabel").pack(anchor="e")

        self._status = tk.StringVar(value="")
        status_lbl = tk.Label(frame, textvariable=self._status,
                              bg=theme.SURFACE, fg=theme.CYAN,
                              font=(theme.FONT, 12, "bold"),
                              padx=12, pady=10, wraplength=500,
                              justify="right")
        status_lbl.pack(fill="x", pady=(16, 10))

        # Setup / first-run guide (shown until dismissed or ready+done).
        self._guide = ttk.Frame(frame)
        self._guide.pack(fill="x")
        self._render_guide(setup_status)

        # Main actions.
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(6, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        self._auto_btn = ttk.Button(
            actions, text=auto_button_label(False),
            style="Accent.TButton",
            command=lambda: self.cb["toggle_auto"]())
        self._auto_btn.grid(row=0, column=0, columnspan=2, sticky="ew",
                            pady=4, ipady=8)
        buttons = [
            ("🎯  تحديد منطقة الحوار", "repick_region"),
            ("🔤  ترجمة منطقة مرة واحدة", "select_region"),
            ("🖥  ترجمة الشاشة كلها", "fullscreen"),
            ("👁  إظهار/إخفاء الترجمة", "toggle_overlay"),
            ("⚙️  الإعدادات", "settings"),
            ("🕘  سجل الترجمات", "history"),
        ]
        for i, (label, key) in enumerate(buttons):
            ttk.Button(actions, text=label,
                       command=lambda k=key: self.cb[k]()).grid(
                row=1 + i // 2, column=1 - (i % 2), sticky="ew",
                padx=3, pady=3, ipady=5)

        # Last translation preview.
        ttk.Label(frame, text="آخر ترجمة", style="Sub.TLabel").pack(
            anchor="e", pady=(14, 2))
        self._last = tk.Text(frame, height=4, bg=theme.SURFACE,
                             fg=theme.FG, wrap="word",
                             font=(theme.FONT, 12), padx=10, pady=8,
                             relief="flat")
        self._last.pack(fill="x")
        self._last.insert("end", "لسه مفيش ترجمة. شغّل الترجمة التلقائية "
                                 "أو حدّد منطقة من اللعبة.")
        self._last.configure(state="disabled")

        # Footer: minimize / tray / quit + hotkeys hint.
        footer = ttk.Frame(frame)
        footer.pack(fill="x", pady=(14, 0))
        ttk.Button(footer, text="تصغير للـ Tray",
                   command=lambda: self.cb["hide_to_tray"]()).pack(
            side="right", padx=3)
        ttk.Button(footer, text="خروج",
                   command=lambda: self.cb["quit"]()).pack(
            side="left", padx=3)
        hint = (f"اختصارات: {self.cfg.hotkey_auto} ترجمة تلقائية • "
                f"{self.cfg.hotkey_region} تحديد منطقة • "
                f"{self.cfg.hotkey_toggle_overlay} إخفاء الترجمة")
        ttk.Label(frame, text=hint, style="Sub.TLabel",
                  wraplength=520, justify="right").pack(
            anchor="e", pady=(8, 0))
        if self.version:
            ttk.Label(frame, text=f"Targemly v{self.version}",
                      style="Sub.TLabel").pack(anchor="w")

    def _render_guide(self, setup_status):
        for child in self._guide.winfo_children():
            child.destroy()
        show_guide = (not setup_status.ready) or \
            (not self.cfg.first_run_done)
        if not show_guide:
            return
        box = ttk.LabelFrame(
            self._guide,
            text="أول مرة؟ امشِ معايا خطوة خطوة 👇"
            if setup_status.ready else "قبل ما نبدأ — خطوة تثبيت واحدة",
            padding=12)
        box.pack(fill="x", pady=(0, 8))
        if not setup_status.ready:
            ttk.Label(box, text=setup_status.headline_ar,
                      font=(theme.FONT, 13, "bold")).pack(anchor="e")
            ttk.Label(box, text=setup_status.detail_ar,
                      style="Sub.TLabel", wraplength=480,
                      justify="right").pack(anchor="e", pady=(2, 8))
            self._install_btn = ttk.Button(
                box, text="⬇  ثبّت Tesseract دلوقتي (ضغطة واحدة)",
                style="Accent.TButton",
                command=lambda: self.cb["install_tesseract"]())
            self._install_btn.pack(fill="x", ipady=6)
            ttk.Button(box, text="أو افتح صفحة التنزيل بنفسك",
                       command=lambda: self.cb["open_tesseract_page"]()
                       ).pack(fill="x", pady=(4, 0))
            self._install_status = tk.StringVar(value="")
            ttk.Label(box, textvariable=self._install_status,
                      style="Sub.TLabel", wraplength=480,
                      justify="right").pack(anchor="e", pady=(6, 0))
            return
        for number, title, detail in FIRST_RUN_STEPS:
            row = ttk.Frame(box)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=number, bg=theme.CYAN, fg="#06202b",
                     font=(theme.FONT, 13, "bold"), width=3,
                     pady=4).pack(side="right", padx=(8, 0))
            texts = ttk.Frame(row)
            texts.pack(side="right", fill="x", expand=True)
            ttk.Label(texts, text=title,
                      font=(theme.FONT, 12, "bold")).pack(anchor="e")
            ttk.Label(texts, text=detail, style="Sub.TLabel",
                      wraplength=430, justify="right").pack(anchor="e")
        ttk.Button(box, text="تمام، فهمت ✅",
                   command=lambda: self.cb["dismiss_guide"]()).pack(
            fill="x", pady=(8, 0), ipady=4)

    # -- updates from the app -------------------------------------------------
    def refresh(self, *, auto_running: bool, region_ready: bool,
                setup_status):
        self._auto_btn.configure(text=auto_button_label(auto_running))
        self._status.set(status_line(auto_running, region_ready,
                                     setup_status.ready))
        self._render_guide(setup_status)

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
