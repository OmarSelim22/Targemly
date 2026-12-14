<p align="center"><img src="assets/logo.png" width="180" alt="Targemly logo"></p>

# ترجملي — Targemly 🎮

**ترجمة فورية للعربي فوق الألعاب.** بتلعب لعبة حواراتها إنجليزي ومفيهاش عربي؟ حدّد منطقة الحوار مرة واحدة، وترجملي هيترجم كل حوار جديد لوحده ويعرضه فوق اللعبة — من غير ما تطلع منها.

**Real-time Arabic translation overlay for games.** Pick the dialogue box once and Targemly continuously OCRs it, translates every new line to Arabic, and shows it in a floating overlay — without leaving your game.


## صور من المشروع | Screenshots

![الترجمة فوق اللعبة](docs/screenshots/overlay.png)

![الإعدادات](docs/screenshots/settings.png)

![سجل الترجمات](docs/screenshots/history.png)

---

## المميزات | Features (v1.0)

- 🔁 **ترجمة تلقائية مستمرة** — حدّد منطقة الحوار مرة، وكل نص جديد يتترجم لوحده (مع Debounce عشان الحوار اللي لسه بيتكتب، وكاش عشان المتكرر يظهر لحظيًا)
- 🎯 ترجمة فورية لمنطقة محددة أو الشاشة كلها باختصار لوحة مفاتيح عالمي
- 🪟 Overlay شفاف فوق اللعبة (Always-on-top)، RTL كامل، قابل للسحب ومكانه بيتحفظ
- ⚙️ **واجهة إعدادات كاملة**: لغة المصدر/الهدف، لغة OCR، حجم الخط، الشفافية، الألوان، مكان الكارت، والاختصارات — كلها قابلة للتعديل وبتتحفظ
- 🕘 **سجل ترجمات** محفوظ مع بحث، ودوسة تنسخ الترجمة
- 🔔 أيقونة System Tray بقائمة سريعة (إظهار/إخفاء، ترجمة تلقائية، إعدادات، سجل، خروج)
- 👁️ OCR محسّن: تكبير، تباين، عكس ألوان صناديق الحوار الغامقة، واختيار لغة OCR (إنجليزي/ياباني/كوري/صيني...)
- 💾 كاش ترجمة دائم على القرص + إعادة محاولة تلقائية لو النت قطع + ترجمة جمل متعددة
- 🛡️ مبيقعش: لو Tesseract أو النت مش موجودين، بيقولك المشكلة وحلها بدل ما ينهار

## جرّبه على لعبة | Try it on a game

1. ثبّت **Tesseract OCR** من https://github.com/UB-Mannheim/tesseract/wiki (الإعدادات الافتراضية؛ علّم على لغات إضافية لو لعبتك ياباني/كوري).
2. نزّل `Targemly.exe` من تبويب **Actions** في الـ Repo (أحدث Build → Artifact اسمه `Targemly-Windows`) أو من **Releases**، أو شغّله من الكود (تحت).
3. خلّي اللعبة **Borderless Windowed** (مش Fullscreen حصري) عشان الـ Overlay يظهر فوقها.
4. شغّل ترجملي، وبعدين دوس **Ctrl+Shift+A** وحدّد صندوق الحوار بالماوس.
5. العب عادي — كل حوار جديد هيظهر مترجم فوق اللعبة لوحده. للإيقاف دوس **Ctrl+Shift+A** تاني.
6. لو الاختصارات ما اشتغلتش جوه اللعبة، شغّل ترجملي **كمسؤول** (Right-click → Run as administrator).

## التشغيل من الكود على Windows | Run from source

المتطلبات: Python 3.10+ و Tesseract OCR (فوق).

```bat
git clone https://github.com/OmarSelim22/Targemly.git
cd Targemly
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py -m targemly
```

> لو `py -m targemly` مقالش حاجة، اتأكد إنك مفعّل الـ venv وجوه فولدر المشروع، أو ثبّت الحزمة: `pip install -e .` وبعدين `targemly`.

## بناء EXE | Build the EXE

- **محليًا**: دوس مرتين على `build_exe.bat` — هيطلع `dist\Targemly.exe`.
- **تلقائيًا**: كل Push على `main` بيشغّل GitHub Actions على Windows ويرفع `Targemly.exe` كـ Artifact، وكل Tag بصيغة `v*` بينشره في Release.

> ملحوظة: الـ EXE مش بيضمّن Tesseract — لازم يتثبت لوحده (خطوة 1 فوق).

## الاختصارات | Hotkeys

| الاختصار | الوظيفة |
|---|---|
| `Ctrl+Shift+A` | تشغيل/إيقاف الترجمة التلقائية المستمرة |
| `Ctrl+Shift+T` | تحديد منطقة وترجمتها مرة واحدة |
| `Ctrl+Shift+Y` | ترجمة الشاشة كلها |
| `Ctrl+Shift+H` | إظهار/إخفاء الـ Overlay |
| `Ctrl+Shift+S` | الإعدادات |
| `Ctrl+Shift+G` | سجل الترجمات |
| `Ctrl+Shift+Q` | خروج |
| كليك يمين على الكارت | إخفاء |
| سحب الكارت | نقله (المكان بيتحفظ) |

كل الاختصارات قابلة للتعديل من الإعدادات.

## الإعدادات والبيانات | Settings & data

من واجهة الإعدادات (`Ctrl+Shift+S`) أو ملف `C:\Users\<اسمك>\.targemly\config.json`.
الكاش والسجل بيتحفظوا في نفس الفولدر: `translation_cache.json` و `history.json`.

## هيكل المشروع | Project structure

```
src/targemly/
  app.py           # Hotkeys + tray + pipeline + auto-mode wiring
  watcher.py       # Continuous watcher: change detection + debounce
  capture.py       # Screen capture (mss, Pillow fallback)
  ocr.py           # Tesseract OCR + preprocessing + friendly errors
  translate.py     # Translation + disk cache + retries + chunking
  overlay.py       # Transparent overlay + region selector (tkinter)
  settings_gui.py  # Settings + History windows
  history.py       # Persistent translation history
  tray.py          # System tray icon (pystray, graceful fallback)
  config.py        # JSON config with validation
  textutil.py      # OCR text cleanup
tests/             # pytest suite
.github/workflows/ # Windows EXE build (PyInstaller)
build_exe.bat      # Local EXE build on Windows
```

## الاختبارات | Tests

```bat
pip install -r requirements-dev.txt
py -m pytest
```

## ملحوظات مهمة | Notes

- الـ Overlay بيشتغل أحسن مع **Borderless Windowed**؛ الـ Fullscreen الحصري ممكن يخفيه.
- ترجملي بيقرأ الشاشة بس — مبيعدّلش في ملفات اللعبة ولا ذاكرتها، فهو مش Cheat. بس راجع قوانين أي لعبة أونلاين تنافسية قبل الاستخدام.
- الترجمة محتاجة نت (Google Translate عبر deep-translator، من غير API key).

## Roadmap

- [ ] دعم ترجمة صوتية (Speech-to-text) للحوارات المنطوقة
- [ ] بروفايلات مناطق محفوظة لكل لعبة
- [ ] محرك OCR بديل (EasyOCR) من غير تثبيت خارجي

## License

MIT — شوف [LICENSE](LICENSE).
