# ترجملي — Targemly 🎮

**ترجمة فورية للعربي فوق الألعاب.** بتلعب لعبة حواراتها إنجليزي ومفيهاش عربي؟ دوس اختصار، حدّد الحوار، وترجملي هيقرأ النص ويترجمه ويعرضه فوق اللعبة على طول — من غير ما تطلع منها.

**Real-time Arabic translation overlay for games.** Press a hotkey, select the dialogue, and Targemly OCRs it, translates it to Arabic, and shows it in a floating overlay — without leaving your game.

---

## الفكرة | The idea

ملايين الجيمرز العرب بيلعبوا ألعاب قصصية عظيمة وبيفوتهم نص الحوار. ترجملي بيحل ده بضغطة واحدة:

1. **Ctrl+Shift+T** — حدّد منطقة الحوار بالماوس
2. البرنامج يلتقط المنطقة، يقرأ النص بـ OCR، ويترجمه للعربي
3. الترجمة تظهر في كارت شفاف فوق اللعبة (RTL، قابل للسحب، كليك يمين للإخفاء)

## المميزات | Features

- 🎯 تحديد منطقة أو ترجمة الشاشة كلها باختصار لوحة مفاتيح عالمي
- 🪟 Overlay شفاف فوق اللعبة (Always-on-top) بشكل نضيف ودعم RTL كامل
- ⚡ كاش ترجمة — الجمل المتكررة بتظهر لحظيًا
- 🧹 تنظيف ذكي لنص الـ OCR (سطور ملفوفة، رموز وهمية)
- ⚙️ إعدادات JSON: اختصارات، حجم خط، شفافية، لغات
- 🛡️ مبيقعش: لو Tesseract أو النت مش موجودين، بيقولك المشكلة وحلها بدل ما ينهار

## التشغيل على Windows | Run on Windows

المتطلبات: Python 3.10+ و [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (ثبّته بالإعدادات الافتراضية وترجملي هيلاقيه لوحده).

```bat
git clone https://github.com/OmarSelim22/Targemly.git
cd Targemly
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py -m targemly
```

> لو `py -m targemly` مقالش حاجة، شغّل من جوه فولدر المشروع بعد تفعيل الـ venv، أو ثبّت الحزمة: `pip install -e .` وبعدين `targemly`.

## الاختصارات | Hotkeys

| الاختصار | الوظيفة |
|---|---|
| `Ctrl+Shift+T` | تحديد منطقة وترجمتها |
| `Ctrl+Shift+Y` | ترجمة الشاشة كلها |
| `Ctrl+Shift+H` | إظهار/إخفاء الـ Overlay |
| `Ctrl+Shift+Q` | خروج |
| كليك يمين على الكارت | إخفاء |
| سحب الكارت | نقله لأي مكان |

## الإعدادات | Configuration

أول تشغيل بيستخدم إعدادات افتراضية. عدّل `~/.targemly/config.json` (في Windows: `C:\Users\<اسمك>\.targemly\config.json`) لتغيير الاختصارات وحجم الخط والشفافية ولغة المصدر/الهدف.

## هيكل المشروع | Project structure

```
src/targemly/
  app.py        # Hotkeys + pipeline (capture → OCR → translate → overlay)
  capture.py    # Screen capture (mss, Pillow fallback)
  ocr.py        # Tesseract OCR with friendly fallback
  translate.py  # Google translation + LRU cache
  overlay.py    # Transparent overlay + region selector (tkinter)
  config.py     # JSON config with validation
  textutil.py   # OCR text cleanup
tests/          # pytest suite
```

## الاختبارات | Tests

```bat
pip install -r requirements-dev.txt
py -m pytest
```

## Roadmap

- [ ] ترجمة تلقائية مستمرة لمنطقة ثابتة (Subtitle box watcher)
- [ ] دعم لغات مصدر أكتر (ياباني/كوري) بحزم Tesseract إضافية
- [ ] محرك OCR بديل (EasyOCR) من غير تثبيت خارجي
- [ ] نسخة `.exe` جاهزة بـ PyInstaller
- [ ] إعدادات من واجهة رسومية بدل JSON
- [ ] ترجمة صوتية (Speech-to-text) للحوارات المنطوقة

## ملحوظات | Notes

- الـ Overlay بيشتغل أحسن مع اللعبة في وضع **Borderless Windowed**؛ وضع Fullscreen الحقيقي ممكن يخفي أي Overlay.
- الترجمة محتاجة نت (Google Translate). النص الأصلي بيظهر تحت الترجمة دايمًا عشان تقارن.
- ترجملي أداة ترجمة بس — مبيعدّلش في اللعبة ولا بيقرأ ذاكرتها، فهو آمن من ناحية الـ Anti-cheat من حيث المبدأ، لكن راجع قواعد لعبتك دايمًا.

## License

MIT — see [LICENSE](LICENSE). Made by [Omar Adel Selim](https://github.com/OmarSelim22).
