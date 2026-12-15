<div align="center">

# 🎮 ترجملي — Targemly

### ترجمة فورية للعربي فوق الألعاب

**بتلعب لعبة حواراتها إنجليزي ومفيهاش عربي؟ حدّد منطقة الحوار مرة واحدة، وترجملي هيترجم كل حوار جديد لوحده ويعرضه فوق اللعبة — من غير ما تطلع منها.**

**Real-time Arabic translation overlay for games.** Pick the dialogue box once and Targemly continuously OCRs it, translates every new line to Arabic, and shows it in a floating overlay — without leaving your game.

[![Version 0.4.0](https://img.shields.io/badge/Version-0.4.0-blueviolet.svg)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-yellow.svg)](https://www.python.org/)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](#-جرّبه-على-لعبة--try-it-on-a-game)
[![Tests](https://img.shields.io/badge/Tests-61%20passing-brightgreen.svg)](#-الاختبارات--tests)

</div>

---

## ✨ المميزات | Features

| الميزة | التفاصيل |
|---|---|
| 🖱️ من غير كوماندز | دوس على `Targemly.exe` تفتح نافذة رئيسية بزراير واضحة، بتتصغر عادي وبتتخبى في الـ Tray |
| 👋 إرشاد أول تشغيل | شرح بالعربي خطوة خطوة جوه النافذة، وزرار تثبيت Tesseract بضغطة واحدة لو ناقص |
| 🔁 ترجمة تلقائية مستمرة | حدّد منطقة الحوار مرة، وكل نص جديد يتترجم لوحده |
| 🪶 خفيف على اللعبة | لو الحوار ما اتغيرش، الـ OCR بيتلغي في الدورة دي — مفيش شغل تقيل على الفاضي |
| 🪟 Overlay شفاف | فوق اللعبة (Always-on-top)، RTL كامل، قابل للسحب، وبيتقفل بزر ✕ واضح |
| ⚙️ إعدادات كاملة | اللغة، حجم الخط، الشفافية، الألوان، مكان الكارت، والاختصارات |
| 🕘 سجل ترجمات | محفوظ مع بحث، ودوسة تنسخ الترجمة |
| 👁️ OCR محسّن | تكبير وتباين وعكس ألوان صناديق الحوار الغامقة، ولغات متعددة |
| 💾 كاش دائم | الترجمة المتكررة بتظهر لحظيًا، وإعادة محاولة تلقائية لو النت قطع |
| 🛡️ مبيقعش | لو Tesseract أو النت مش موجودين، بيقولك المشكلة وحلها |

## 🚀 جرّبه على لعبة | Try it on a game

> من غير كوماندز خالص — دي خطوات الجيمر:

1. نزّل `Targemly.exe` من تبويب **Actions** (أحدث Build → Artifact اسمه `Targemly-Windows`) أو من **Releases**.
2. دوس عليه مرتين — هتفتح النافذة الرئيسية، وأول مرة هتلاقي إرشاد بالعربي امشِ معاه.
3. لو Tesseract مش متثبت، دوس زرار **«ثبّت Tesseract دلوقتي»** وهيتثبت لوحده.
4. خلّي اللعبة **Borderless Windowed** (مش Fullscreen حصري) عشان الترجمة تظهر فوقها.
5. دوس **«تحديد منطقة الحوار»** واسحب حوالين صندوق الكلام، وبعدين **«بدء الترجمة التلقائية»**.
6. صغّر ترجملي أو اخفيه للـ Tray وكمل لعب — كل حوار جديد هيتترجم لوحده.
7. لو الاختصارات ما اشتغلتش جوه اللعبة، شغّل ترجملي **كمسؤول** (Right-click → Run as administrator).

## ⌨️ الاختصارات | Hotkeys

| الاختصار | الوظيفة |
|---|---|
| `Ctrl+Shift+A` | تشغيل/إيقاف الترجمة التلقائية المستمرة |
| `Ctrl+Shift+T` | تحديد منطقة وترجمتها مرة واحدة |
| `Ctrl+Shift+Y` | ترجمة الشاشة كلها |
| `Ctrl+Shift+H` | إظهار/إخفاء الـ Overlay |
| `Ctrl+Shift+S` | الإعدادات |
| `Ctrl+Shift+G` | سجل الترجمات |
| `Ctrl+Shift+Q` | خروج |

كل الاختصارات قابلة للتعديل من الإعدادات. كارت الترجمة بيتسحب بالماوس (المكان بيتحفظ)، وبيتقفل بزر ✕ أو بيتصغر بزر —.

## ❓ أسئلة شائعة | FAQ

**هيأثر على أداء اللعبة؟**
تأثيره خفيف جدًا: بيصور منطقة صغيرة ولو الحوار ثابت بيعدّي الـ OCR خالص. على جهاز ضعيف قلّل سرعة الفحص من الإعدادات.

**يشتغل على ألعاب FitGirl أو أي لعبة؟**
أيوه، لأنه بيقرأ الشاشة بس ومبيعدّلش في ملفات اللعبة ولا ذاكرتها. الشرط الوحيد: اللعبة تكون Borderless Windowed.

**هو Cheat؟**
لأ، هو Overlay ترجمة زي أي أداة ترجمة شاشة. بس راجع قوانين أي لعبة أونلاين تنافسية قبل الاستخدام.

**محتاج نت؟**
الترجمة محتاجة نت (Google Translate من غير API key)، والكاش بيخلي المتكرر يظهر من غير نت.

**الترجمة مش بتظهر فوق اللعبة؟**
غالبًا اللعبة Fullscreen حصري — حوّلها Borderless Windowed. ولو الاختصارات مش شغالة، شغّل ترجملي كمسؤول.

## 💻 التشغيل من الكود | Run from source

المتطلبات: Python 3.10+ و Tesseract OCR.

```bat
git clone https://github.com/OmarSelim22/Targemly.git
cd Targemly
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py run_targemly.py
```

## 📦 بناء EXE | Build the EXE

- **محليًا**: دوس مرتين على `build_exe.bat` ويطلع `dist\Targemly.exe` (ملف واحد، بالأيقونة، من غير كونسول).
- **تلقائيًا**: GitHub Actions على Windows بيبني الـ EXE ويدمج Tesseract جواه ويرفعه Artifact، وكل Tag بصيغة `v*` بينشره في Release.

## 🗂️ هيكل المشروع | Project structure

```
run_targemly.py    # Entry point (no PYTHONPATH needed)
targemly.spec      # PyInstaller spec (one-file EXE + icon)
build_exe.bat      # Local EXE build on Windows
src/targemly/
  main_gui.py      # Main window: buttons, first-run Arabic guide
  app.py           # Hotkeys + tray + pipeline wiring
  watcher.py       # Continuous watcher: change detection + debounce
  capture.py       # Screen capture
  ocr.py           # Tesseract OCR + preprocessing
  translate.py     # Translation + disk cache + retries
  overlay.py       # Transparent overlay + region selector
  settings_gui.py  # Settings + History windows
  history.py       # Persistent translation history
  config.py        # JSON config with validation
tests/             # pytest suite
```

## 🧪 الاختبارات | Tests

```bat
pip install -r requirements-dev.txt
py -m pytest
```

## 🗺️ Roadmap

- [ ] دعم ترجمة صوتية (Speech-to-text) للحوارات المنطوقة
- [ ] بروفايلات مناطق محفوظة لكل لعبة
- [ ] محرك OCR بديل (EasyOCR) من غير تثبيت خارجي

## 📄 License

MIT — شوف [LICENSE](LICENSE).

<div align="center">

**اتعمل بحب للجيمرز العرب 🎮**

</div>
