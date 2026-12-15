<p align="center"><img src="assets/logo.png" width="180" alt="Targemly logo"></p>

# ترجملي — Targemly 🎮

**ترجمة فورية للعربي فوق الألعاب.** بتلعب لعبة حواراتها إنجليزي ومفيهاش عربي؟ حدّد منطقة الحوار مرة واحدة، وترجملي هيترجم كل حوار جديد لوحده ويعرضه فوق اللعبة — من غير ما تطلع منها.

**Real-time Arabic translation overlay for games.** Pick the dialogue box once and Targemly continuously OCRs it, translates every new line to Arabic, and shows it in a floating overlay — without leaving your game.


## صور من المشروع | Screenshots

![النافذة الرئيسية](docs/screenshots/main.png)

![الترجمة فوق اللعبة](docs/screenshots/overlay.png)

![الإعدادات](docs/screenshots/settings.png)

![سجل الترجمات](docs/screenshots/history.png)

---

## المميزات | Features (v1.1)

- 🖱️ **من غير كوماندز خالص** — دوس على `Targemly.exe` تفتح نافذة رئيسية بزراير واضحة، بتتصغر عادي وبتتخبى في الـ Tray، والـ Overlay بيظهر بس وقت الترجمة وبيتقفل بزر ✕ واضح
- 👋 **إرشاد أول تشغيل بالعربي** جوه النافذة خطوة خطوة، ولو Tesseract مش متثبت فيه زرار تثبيت بضغطة واحدة (ونسخة الـ EXE من GitHub Actions بييجي Tesseract مدمج جواها أصلًا)
- 🔁 **ترجمة تلقائية مستمرة** — حدّد منطقة الحوار مرة، وكل نص جديد يتترجم لوحده (مع Debounce عشان الحوار اللي لسه بيتكتب، وكاش عشان المتكرر يظهر لحظيًا)
- 🪶 **خفيف على اللعبة** — لو صورة الحوار ما اتغيرتش، الـ OCR بيتلغي تمامًا في الدورة دي وبيشتغل بس لما يظهر نص جديد، فمفيش شغل تقيل شغال على الفاضي وانت بتلعب
- 🎯 ترجمة فورية لمنطقة محددة أو الشاشة كلها باختصار لوحة مفاتيح عالمي
- 🪟 Overlay شفاف فوق اللعبة (Always-on-top)، RTL كامل، قابل للسحب ومكانه بيتحفظ
- ⚙️ **واجهة إعدادات كاملة**: لغة المصدر/الهدف، لغة OCR، حجم الخط، الشفافية، الألوان، مكان الكارت، والاختصارات — كلها قابلة للتعديل وبتتحفظ
- 🕘 **سجل ترجمات** محفوظ مع بحث، ودوسة تنسخ الترجمة
- 🔔 أيقونة System Tray بقائمة سريعة (إظهار/إخفاء، ترجمة تلقائية، إعدادات، سجل، خروج)
- 👁️ OCR محسّن: تكبير، تباين، عكس ألوان صناديق الحوار الغامقة، واختيار لغة OCR (إنجليزي/ياباني/كوري/صيني...)
- 💾 كاش ترجمة دائم على القرص + إعادة محاولة تلقائية لو النت قطع + ترجمة جمل متعددة
- 🛡️ مبيقعش: لو Tesseract أو النت مش موجودين، بيقولك المشكلة وحلها بدل ما ينهار

## جرّبه على لعبة | Try it on a game (من غير كوماندز)

1. نزّل `Targemly.exe` من تبويب **Actions** في الـ Repo (أحدث Build → Artifact اسمه `Targemly-Windows`) أو من **Releases**.
2. دوس عليه مرتين — هتفتح **النافذة الرئيسية** على طول. أول مرة هتلاقي إرشاد بالعربي خطوة خطوة جوه النافذة، امشِ معاه.
3. لو محرك قراءة النص Tesseract مش متثبت عندك، النافذة هتقولك ودوس زرار **«ثبّت Tesseract دلوقتي»** وهيتثبت لوحده. (نسخة GitHub Actions بييجي مدمج جواها، فغالبًا مش هتحتاج الخطوة دي.)
4. خلّي اللعبة **Borderless Windowed** (مش Fullscreen حصري) عشان الترجمة تظهر فوقها.
5. دوس **«تحديد منطقة الحوار»** واسحب حوالين صندوق الكلام في اللعبة، وبعدين **«بدء الترجمة التلقائية»**.
6. صغّر نافذة ترجملي عادي أو اخفيها للـ Tray وكمل لعب — كل حوار جديد هيتترجم لوحده، وكارت الترجمة بيتقفل بزر **✕** أو بيتصغر بزر **—**.
7. لو الاختصارات ما اشتغلتش جوه اللعبة، شغّل ترجملي **كمسؤول** (Right-click → Run as administrator).

## التشغيل من الكود على Windows | Run from source

المتطلبات: Python 3.10+ و Tesseract OCR (فوق).

```bat
git clone https://github.com/OmarSelim22/Targemly.git
cd Targemly
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py run_targemly.py
```

> `run_targemly.py` في جذر المشروع بيظبط مسار `src/` لوحده، فمفيش حاجة اسمها `No module named targemly`. بدائل: `pip install -e .` وبعدين `targemly` أو `py -m targemly`.

## بناء EXE | Build the EXE

- **محليًا**: دوس مرتين على `build_exe.bat` — بيولّد الأيقونة (`tools/make_icon.py` → `assets/targemly.ico` متعدد المقاسات) وبيبني بـ `targemly.spec` (PyInstaller، ملف واحد، من غير كونسول، بالأيقونة) ويطلع `dist\Targemly.exe`.
- **تلقائيًا**: كل Push على `main` بيشغّل GitHub Actions على Windows: اختبارات، توليد أيقونة، دمج Tesseract جوه الـ EXE (Best effort)، بناء ورفع `Targemly.exe` كـ Artifact، وكل Tag بصيغة `v*` بينشره في Release.

> لو Tesseract مش مدمج ومش متثبت، ترجملي نفسه بيرشدك بزرار تثبيت بضغطة واحدة في أول تشغيل — مفيش خطوات تقنية على الجيمر.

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
| زرار ✕ على الكارت | إغلاق كارت الترجمة |
| زرار — على الكارت | تصغير/إخفاء الكارت |
| كليك يمين على الكارت | إخفاء |
| سحب الكارت | نقله (المكان بيتحفظ) |

كل الاختصارات قابلة للتعديل من الإعدادات.

## الإعدادات والبيانات | Settings & data

من واجهة الإعدادات (`Ctrl+Shift+S`) أو ملف `C:\Users\<اسمك>\.targemly\config.json`.
الكاش والسجل بيتحفظوا في نفس الفولدر: `translation_cache.json` و `history.json`.

## هيكل المشروع | Project structure

```
run_targemly.py    # Entry point: py run_targemly.py (no PYTHONPATH)
targemly.spec      # PyInstaller spec (one-file EXE + icon)
tools/make_icon.py # Generates assets/targemly.ico + icon.png
src/targemly/
  app.py           # Main window + hotkeys + tray + pipeline wiring
  main_gui.py      # Main window: buttons, first-run Arabic guide
  setup_check.py   # Tesseract check + one-click installer
  icon.py          # App icon drawn in code (window/tray/EXE)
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
