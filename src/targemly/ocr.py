"""OCR via Tesseract (pytesseract) with preprocessing and friendly errors.

Preprocessing pipeline (configurable): upscale small captures, convert to
grayscale, auto-invert dark backgrounds (light text on dark dialogue boxes
is the norm in games), binarise with a threshold, and add a white border.
Targemly never crashes because OCR is missing: it raises OcrUnavailable
with install instructions the overlay can show to the user.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from .textutil import prepare_for_translation

_WINDOWS_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    str(Path.home() / r"AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
]

INSTALL_HINT = (
    "محرك قراءة النص (Tesseract OCR) مش متثبت.\n"
    "افتح نافذة ترجملي الرئيسية ودوس زرار «ثبّت Tesseract دلوقتي» "
    "وهيتثبت لوحده.\n\n"
    "Tesseract OCR is not installed. Open the Targemly main window and "
    "press the one-click install button."
)

LANGUAGE_HINT = (
    "حزمة لغة OCR المطلوبة مش متثبتة في Tesseract.\n"
    "أعد تثبيت Tesseract وعلّم على اللغات الإضافية اللي محتاجها "
    "(ياباني/كوري/صيني...) أو غيّر لغة OCR من الإعدادات لـ eng.\n\n"
    "The selected OCR language pack is not installed in Tesseract. "
    "Reinstall Tesseract with the extra languages, or switch OCR language "
    "back to eng in Settings."
)


class OcrUnavailable(RuntimeError):
    """Raised when pytesseract, the Tesseract binary, or a language
    pack is missing."""


def bundled_tesseract() -> str | None:
    """Tesseract shipped inside the EXE bundle / next to the app."""
    import sys
    candidates = []
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        candidates += [Path(bundle) / "tesseract" / "tesseract.exe",
                       Path(bundle) / "tesseract.exe"]
    exe_dir = Path(sys.executable).resolve().parent
    candidates.append(exe_dir / "tesseract" / "tesseract.exe")
    candidates.append(Path(__file__).resolve().parents[2]
                      / "tesseract" / "tesseract.exe")
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return None


def find_tesseract(configured: str = "") -> str | None:
    if configured and Path(configured).exists():
        return configured
    bundled = bundled_tesseract()
    if bundled:
        return bundled
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in _WINDOWS_TESSERACT_PATHS:
        if os.path.exists(candidate):
            return candidate
    return None


def preprocess_image(image, threshold: int = 160, upscale_below: int = 1400):
    """Prepare a capture for OCR: upscale, grayscale, auto-invert,
    threshold, white border. Pure PIL — unit-testable without Tesseract."""
    from PIL import Image, ImageOps

    img = image.convert("RGB")
    if img.width < upscale_below:
        scale = 2 if img.width >= 500 else 3
        img = img.resize((img.width * scale, img.height * scale),
                         Image.LANCZOS)
    gray = img.convert("L")
    # Games usually show light text on a dark box; Tesseract wants the
    # opposite. Invert when the average pixel is dark.
    histogram = gray.histogram()
    total = sum(histogram) or 1
    mean = sum(i * count for i, count in enumerate(histogram)) / total
    if mean < 128:
        gray = ImageOps.invert(gray)
    # Binarise: crisp black text on white.
    binary = gray.point(lambda p: 255 if p >= threshold else 0)
    return ImageOps.expand(binary, border=12, fill=255)


def extract_text(image, languages: str = "eng", tesseract_cmd: str = "",
                 preprocess: bool = True, threshold: int = 160,
                 upscale_below: int = 1400) -> str:
    """OCR a PIL image and return cleaned, translation-ready text."""
    try:
        import pytesseract
    except ImportError as exc:
        raise OcrUnavailable(INSTALL_HINT) from exc

    binary = find_tesseract(tesseract_cmd)
    if binary is None:
        raise OcrUnavailable(INSTALL_HINT)
    pytesseract.pytesseract.tesseract_cmd = binary

    prepared = (preprocess_image(image, threshold, upscale_below)
                if preprocess else image.convert("L"))
    try:
        raw = pytesseract.image_to_string(
            prepared, lang=languages,
            config="--psm 6")  # assume a uniform block of text (dialogue)
    except Exception as exc:
        message = str(exc).lower()
        if "language" in message or "traineddata" in message or \
                "failed loading" in message:
            raise OcrUnavailable(f"{LANGUAGE_HINT}\n\n({exc})") from exc
        raise OcrUnavailable(f"{INSTALL_HINT}\n\n({exc})") from exc
    return prepare_for_translation(raw)
