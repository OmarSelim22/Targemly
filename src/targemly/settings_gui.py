"""Settings + History windows (tkinter)."""
from __future__ import annotations

import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

from .config import (OCR_LANGUAGES, SOURCE_LANGUAGES, TARGET_LANGUAGES,
                     Config)
from . import theme
from .history import HistoryStore

_BG = theme.BG
_FG = theme.FG
_ACCENT = theme.PURPLE

HOTKEY_LABELS = [
    ("hotkey_region", "تحديد منطقة وترجمتها"),
    ("hotkey_fullscreen", "ترجمة الشاشة كلها"),
    ("hotkey_auto", "تشغيل/إيقاف الترجمة التلقائية"),
    ("hotkey_toggle_overlay", "إظهار/إخفاء الترجمة"),
    ("hotkey_settings", "فتح الإعدادات"),
    ("hotkey_history", "فتح سجل الترجمات"),
    ("hotkey_quit", "خروج"),
]


def _style(win: tk.Toplevel, scale: float = 1.0):
    win.configure(bg=_BG)
    style = ttk.Style(win)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    pad = lambda v: max(1, round(v * scale))  # noqa: E731
    style.configure(".", background=_BG, foreground=_FG,
                    fieldbackground=theme.SURFACE, font=(theme.FONT, 11))
    style.configure("TFrame", background=_BG)
    style.configure("TLabel", background=_BG, foreground=_FG)
    style.configure("TCombobox", fieldbackground=theme.SURFACE,
                    background=theme.SURFACE, foreground=_FG, padding=pad(6))
    style.configure("TEntry", fieldbackground=theme.SURFACE,
                    foreground=_FG, padding=pad(6))
    style.configure("TSpinbox", fieldbackground=theme.SURFACE,
                    foreground=_FG, padding=pad(6))
    style.configure("TButton", background=theme.SURFACE_2, foreground=_FG,
                    padding=(pad(14), pad(8)), borderwidth=0,
                    focusthickness=0)
    style.map("TButton", background=[("active", theme.SURFACE_HOVER),
                                     ("pressed", theme.BORDER)])
    # One calm violet primary action — no glowing cyan slab.
    style.configure("Accent.TButton", background=theme.ACCENT,
                    foreground=theme.ACCENT_FG,
                    font=(theme.FONT, 12, "bold"))
    style.map("Accent.TButton",
              background=[("active", theme.ACCENT_HOVER),
                          ("pressed", theme.ACCENT)])
    style.configure("TCheckbutton", background=_BG, foreground=_FG)
    style.configure("TLabelframe", background=_BG, foreground=_ACCENT,
                    bordercolor=theme.BORDER, relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label", background=_BG, foreground=_ACCENT,
                    font=(theme.FONT, 12, "bold"))
    style.configure("Header.TLabel", background=_BG, foreground=_FG,
                    font=(theme.FONT, 20, "bold"))
    style.configure("Sub.TLabel", background=_BG, foreground=theme.MUTED,
                    font=(theme.FONT, 11))
    style.configure("Vertical.TScrollbar", background=theme.SURFACE_2,
                    troughcolor=_BG, borderwidth=0, arrowsize=pad(12))
    style.map("Vertical.TScrollbar",
              background=[("active", theme.SURFACE_HOVER)])


class SettingsWindow:
    """Edit every Config field; calls on_save(new_cfg) after validation."""

    def __init__(self, root: tk.Tk, cfg: Config, on_save):
        self.cfg = cfg
        self.on_save = on_save
        self.win = tk.Toplevel(root)
        self.win.title("إعدادات ترجملي — Targemly Settings")
        self.win.attributes("-topmost", True)
        self.win.minsize(520, 480)
        _style(self.win)
        self._vars: dict[str, tk.Variable] = {}
        self._build()
        self.win.focus_force()

    def _row(self, parent, label, widget, row):
        ttk.Label(parent, text=label).grid(row=row, column=1, sticky="e",
                                           padx=6, pady=3)
        widget.grid(row=row, column=0, sticky="ew", padx=6, pady=3)

    def _build(self):
        cfg = self.cfg
        frame = ttk.Frame(self.win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="ترجملي — الإعدادات",
                  style="Header.TLabel").pack(anchor="e")
        ttk.Label(frame, text="ظبط اللغات والشكل والاختصارات على مزاجك",
                  style="Sub.TLabel").pack(anchor="e", pady=(2, 12))
        frame.columnconfigure(0, weight=1)

        lang_box = ttk.LabelFrame(frame, text="اللغات | Languages", padding=8)
        lang_box.pack(fill="x", pady=4)
        lang_box.columnconfigure(0, weight=1)

        self._source_labels = [f"{ar} — {en}" for _c, ar, en in SOURCE_LANGUAGES]
        self._source_codes = [c for c, _a, _e in SOURCE_LANGUAGES]
        src = ttk.Combobox(lang_box, values=self._source_labels,
                           state="readonly")
        src.current(self._source_codes.index(cfg.source_language)
                    if cfg.source_language in self._source_codes else 0)
        self._vars["source_language"] = src
        self._row(lang_box, "لغة اللعبة (المصدر)", src, 0)

        self._target_labels = [f"{ar} — {en}" for _c, ar, en in TARGET_LANGUAGES]
        self._target_codes = [c for c, _a, _e in TARGET_LANGUAGES]
        tgt = ttk.Combobox(lang_box, values=self._target_labels,
                           state="readonly")
        tgt.current(self._target_codes.index(cfg.target_language)
                    if cfg.target_language in self._target_codes else 0)
        self._vars["target_language"] = tgt
        self._row(lang_box, "لغة الترجمة (الهدف)", tgt, 1)

        self._ocr_labels = [label for _c, label in OCR_LANGUAGES]
        self._ocr_codes = [c for c, _l in OCR_LANGUAGES]
        ocr = ttk.Combobox(lang_box, values=self._ocr_labels, state="readonly")
        ocr.current(self._ocr_codes.index(cfg.ocr_languages)
                    if cfg.ocr_languages in self._ocr_codes else 0)
        self._vars["ocr_languages"] = ocr
        self._row(lang_box, "لغة قراءة النص OCR", ocr, 2)

        look_box = ttk.LabelFrame(frame, text="شكل الترجمة | Overlay", padding=8)
        look_box.pack(fill="x", pady=4)
        look_box.columnconfigure(0, weight=1)

        font_var = tk.IntVar(value=cfg.overlay_font_size)
        self._vars["overlay_font_size"] = font_var
        self._row(look_box, "حجم الخط",
                  ttk.Spinbox(look_box, from_=10, to=48, textvariable=font_var),
                  0)

        opacity_var = tk.DoubleVar(value=cfg.overlay_opacity)
        self._vars["overlay_opacity"] = opacity_var
        self._row(look_box, "الشفافية",
                  ttk.Scale(look_box, from_=0.3, to=1.0,
                            variable=opacity_var, orient="horizontal"), 1)

        pos_var = tk.StringVar(value=(
            "أسفل الشاشة (افتراضي)" if cfg.overlay_x < 0
            else f"مكان محفوظ ({cfg.overlay_x}, {cfg.overlay_y}) — "
                 "اسحب الكارت لتغييره"))
        ttk.Label(look_box, textvariable=pos_var).grid(
            row=2, column=0, sticky="ew", padx=6, pady=3)
        ttk.Label(look_box, text="مكان الكارت").grid(
            row=2, column=1, sticky="e", padx=6, pady=3)

        def reset_position():
            self.cfg.overlay_x = -1
            self.cfg.overlay_y = -1
            pos_var.set("أسفل الشاشة (افتراضي)")

        ttk.Button(look_box, text="رجّع المكان للافتراضي",
                   command=reset_position).grid(row=3, column=0, sticky="ew",
                                                padx=6, pady=3)

        self._colors = {"overlay_bg": cfg.overlay_bg,
                        "overlay_fg": cfg.overlay_fg,
                        "overlay_accent": cfg.overlay_accent}
        for i, (field_name, label) in enumerate([
                ("overlay_bg", "لون الخلفية"), ("overlay_fg", "لون النص"),
                ("overlay_accent", "لون التمييز")], start=4):
            btn = ttk.Button(
                look_box, text=f"{label}: {self._colors[field_name]}",
                command=lambda f=field_name, b=None: self._pick_color(f))
            btn.grid(row=i, column=0, sticky="ew", padx=6, pady=3)
            ttk.Label(look_box, text=label).grid(row=i, column=1, sticky="e",
                                                 padx=6, pady=3)
            self._vars[field_name] = btn

        show_var = tk.BooleanVar(value=cfg.show_original)
        self._vars["show_original"] = show_var
        ttk.Checkbutton(look_box, text="إظهار النص الأصلي تحت الترجمة",
                        variable=show_var).grid(row=7, column=0, columnspan=2,
                                                sticky="e", padx=6, pady=3)
        hide_var = tk.IntVar(value=cfg.auto_hide_seconds)
        self._vars["auto_hide_seconds"] = hide_var
        self._row(look_box, "إخفاء تلقائي بعد (ثواني، 0=لا)",
                  ttk.Spinbox(look_box, from_=0, to=60, textvariable=hide_var),
                  8)

        auto_box = ttk.LabelFrame(
            frame, text="الترجمة التلقائية المستمرة | Auto-translate",
            padding=8)
        auto_box.pack(fill="x", pady=4)
        auto_box.columnconfigure(0, weight=1)
        interval_var = tk.IntVar(value=cfg.watch_interval_ms)
        self._vars["watch_interval_ms"] = interval_var
        self._row(auto_box, "فحص المنطقة كل (مللي ثانية)",
                  ttk.Spinbox(auto_box, from_=200, to=3000, increment=100,
                              textvariable=interval_var), 0)
        debounce_var = tk.IntVar(value=cfg.watch_debounce_ms)
        self._vars["watch_debounce_ms"] = debounce_var
        self._row(auto_box, "انتظار استقرار النص (مللي ثانية)",
                  ttk.Spinbox(auto_box, from_=0, to=2000, increment=50,
                              textvariable=debounce_var), 1)
        preprocess_var = tk.BooleanVar(value=cfg.ocr_preprocess)
        self._vars["ocr_preprocess"] = preprocess_var
        ttk.Checkbutton(auto_box,
                        text="تحسين صورة OCR (تباين/تكبير/عكس الألوان)",
                        variable=preprocess_var).grid(
                            row=2, column=0, columnspan=2, sticky="e",
                            padx=6, pady=3)

        keys_box = ttk.LabelFrame(frame, text="الاختصارات | Hotkeys",
                                  padding=8)
        keys_box.pack(fill="x", pady=4)
        keys_box.columnconfigure(0, weight=1)
        for i, (field_name, label) in enumerate(HOTKEY_LABELS):
            var = tk.StringVar(value=getattr(cfg, field_name))
            self._vars[field_name] = var
            self._row(keys_box, label, ttk.Entry(keys_box, textvariable=var), i)
        ttk.Label(keys_box, text="الصيغة: ctrl+shift+t").grid(
            row=len(HOTKEY_LABELS), column=0, columnspan=2, sticky="e",
            padx=6)

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="حفظ وتطبيق", style="Accent.TButton", command=self._save).pack(
            side="right", padx=4)
        ttk.Button(buttons, text="إلغاء", command=self.win.destroy).pack(
            side="right", padx=4)

    def _pick_color(self, field_name: str):
        _rgb, hex_color = colorchooser.askcolor(
            color=self._colors[field_name], parent=self.win,
            title="اختر لون")
        if hex_color:
            self._colors[field_name] = hex_color
            self._vars[field_name].configure(
                text=f"{field_name}: {hex_color}")

    def _save(self):
        cfg = self.cfg
        try:
            cfg.source_language = self._source_codes[
                self._vars["source_language"].current()]
            cfg.target_language = self._target_codes[
                self._vars["target_language"].current()]
            cfg.ocr_languages = self._ocr_codes[
                self._vars["ocr_languages"].current()]
            cfg.overlay_font_size = int(self._vars["overlay_font_size"].get())
            cfg.overlay_opacity = round(
                float(self._vars["overlay_opacity"].get()), 2)
            cfg.overlay_bg = self._colors["overlay_bg"]
            cfg.overlay_fg = self._colors["overlay_fg"]
            cfg.overlay_accent = self._colors["overlay_accent"]
            cfg.show_original = bool(self._vars["show_original"].get())
            cfg.auto_hide_seconds = int(self._vars["auto_hide_seconds"].get())
            cfg.watch_interval_ms = int(self._vars["watch_interval_ms"].get())
            cfg.watch_debounce_ms = int(self._vars["watch_debounce_ms"].get())
            cfg.ocr_preprocess = bool(self._vars["ocr_preprocess"].get())
            for field_name, _label in HOTKEY_LABELS:
                setattr(cfg, field_name,
                        self._vars[field_name].get().strip().lower())
            cfg.validate()
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("إعدادات غير صالحة", str(exc),
                                 parent=self.win)
            return
        self.on_save(cfg)
        self.win.destroy()


class HistoryWindow:
    """Searchable list of past translations; click copies the Arabic."""

    def __init__(self, root: tk.Tk, store: HistoryStore):
        self.store = store
        self.win = tk.Toplevel(root)
        self.win.title("سجل ترجمات ترجملي — History")
        self.win.attributes("-topmost", True)
        self.win.geometry("720x520")
        self.win.minsize(520, 400)
        _style(self.win)

        ttk.Label(self.win, text="سجل الترجمات",
                  style="Header.TLabel").pack(anchor="e", padx=16, pady=(14, 2))
        ttk.Label(self.win, text="كل ترجمة عدت عليك، دوس عليها تنسخها",
                  style="Sub.TLabel").pack(anchor="e", padx=16)
        top = ttk.Frame(self.win, padding=12)
        top.pack(fill="x")
        self._query = tk.StringVar()
        entry = ttk.Entry(top, textvariable=self._query)
        entry.pack(side="right", fill="x", expand=True, padx=4)
        ttk.Label(top, text="بحث:").pack(side="right")
        ttk.Button(top, text="مسح السجل", command=self._clear).pack(
            side="left", padx=4)
        self._query.trace_add("write", lambda *_a: self._refresh())

        self.text = tk.Text(self.win, bg=theme.SURFACE, fg=_FG, wrap="word",
                            font=("Segoe UI", 11), padx=10, pady=10)
        self.text.pack(fill="both", expand=True, padx=8, pady=8)
        self.text.configure(state="disabled")
        ttk.Label(self.win,
                  text="دوس على أي ترجمة عشان تنسخها").pack(pady=(0, 8))
        self._refresh()
        entry.focus_set()

    def _refresh(self):
        entries = self.store.list(self._query.get())
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if not entries:
            self.text.insert("end", "لسه مفيش ترجمات محفوظة.")
        for i, entry in enumerate(entries):
            tag = f"entry{i}"
            self.text.insert(
                "end", f"[{entry.time_label}] {entry.original}\n", tag)
            self.text.insert("end", f"{entry.translated}\n\n", tag)
            self.text.tag_bind(
                tag, "<Button-1>",
                lambda _e, t=entry.translated: self._copy(t))
        self.text.configure(state="disabled")

    def _copy(self, text: str):
        self.win.clipboard_clear()
        self.win.clipboard_append(text)

    def _clear(self):
        if messagebox.askyesno("مسح السجل",
                               "متأكد؟ هيتمسح سجل الترجمات كله.",
                               parent=self.win):
            self.store.clear()
            self._refresh()
