"""OCR via Tesseract (pytesseract), with a clear, friendly fallback.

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
    "ثبّته من: https://github.com/UB-Mannheim/tesseract/wiki\n"
    "وبعدين شغّل ترجملي تاني.\n\n"
    "Tesseract OCR is not installed. Install it from "
    "https://github.com/UB-Mannheim/tesseract/wiki and restart Targemly."
)


class OcrUnavailable(RuntimeError):
    """Raised when pytesseract or the Tesseract binary is missing."""


def find_tesseract(configured: str = "") -> str | None:
    if configured and Path(configured).exists():
        return configured
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in _WINDOWS_TESSERACT_PATHS:
        if os.path.exists(candidate):
            return candidate
    return None


def extract_text(image, languages: str = "eng", tesseract_cmd: str = "") -> str:
    """OCR a PIL image and return cleaned, translation-ready text."""
    try:
        import pytesseract
    except ImportError as exc:
        raise OcrUnavailable(INSTALL_HINT) from exc

    binary = find_tesseract(tesseract_cmd)
    if binary is None:
        raise OcrUnavailable(INSTALL_HINT)
    pytesseract.pytesseract.tesseract_cmd = binary

    # Upscale small captures: OCR accuracy improves a lot below ~150 DPI text.
    if image.width < 1200:
        scale = 2
        image = image.resize((image.width * scale, image.height * scale))
    gray = image.convert("L")

    try:
        raw = pytesseract.image_to_string(gray, lang=languages)
    except Exception as exc:  # missing language pack, bad binary, ...
        raise OcrUnavailable(f"{INSTALL_HINT}\n\n({exc})") from exc
    return prepare_for_translation(raw)
