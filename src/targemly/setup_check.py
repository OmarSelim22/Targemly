"""First-run setup checks: is Tesseract ready, and one-click fixes.

Gamers should never see a terminal. If OCR is missing, the main window
shows a friendly Arabic guide with a single button that downloads the
official Tesseract installer and launches it; a second button opens the
download page as a fallback. When Targemly is packaged with a bundled
Tesseract (the CI EXE build does this), no setup is needed at all.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser
from dataclasses import dataclass
from pathlib import Path

from .ocr import bundled_tesseract, find_tesseract

TESSERACT_WIKI = "https://github.com/UB-Mannheim/tesseract/wiki"
# Official UB-Mannheim Windows installer (64-bit). The wiki page above
# always lists the newest build if this pinned one ever moves.
TESSERACT_INSTALLER_URL = (
    "https://github.com/UB-Mannheim/tesseract/releases/download/"
    "v5.5.0.20241111/tesseract-ocr-w64-setup-5.5.0.20241111.exe"
)


@dataclass
class SetupStatus:
    tesseract_path: str | None
    bundled: bool = False

    @property
    def ready(self) -> bool:
        return self.tesseract_path is not None

    @property
    def headline_ar(self) -> str:
        if self.ready:
            return "كل حاجة جاهزة ✅"
        return "خطوة واحدة ناقصة قبل ما نبدأ"

    @property
    def detail_ar(self) -> str:
        if self.ready and self.bundled:
            return "محرك قراءة النص مدمج مع ترجملي، مش محتاج تثبت حاجة."
        if self.ready:
            return "محرك قراءة النص (Tesseract) متثبت وجاهز."
        return ("ترجملي محتاج محرك قراءة النص Tesseract عشان يقرأ كلام "
                "اللعبة. دوس الزرار اللي تحت وهيتثبت لوحده، "
                "من غير أي خطوات تقنية.")


def check_setup(configured_tesseract: str = "") -> SetupStatus:
    bundled = bundled_tesseract()
    if bundled:
        return SetupStatus(bundled, bundled=True)
    return SetupStatus(find_tesseract(configured_tesseract))


def open_tesseract_page() -> bool:
    try:
        return bool(webbrowser.open(TESSERACT_WIKI))
    except Exception:
        return False


def download_and_launch_installer(progress=None) -> Path:
    """Download the official installer and launch it (Windows).

    ``progress`` optionally receives 0..1 floats. Raises RuntimeError
    with a friendly Arabic message on any failure so the GUI can show
    it and offer the download-page fallback.
    """
    if os.name != "nt":
        raise RuntimeError(
            "التثبيت التلقائي متاح على Windows بس. "
            f"نزّل Tesseract من: {TESSERACT_WIKI}")
    target = Path(tempfile.gettempdir()) / "tesseract-ocr-setup.exe"
    try:
        request = urllib.request.Request(
            TESSERACT_INSTALLER_URL,
            headers={"User-Agent": "Targemly"})
        with urllib.request.urlopen(request, timeout=60) as response:
            total = int(response.headers.get("Content-Length") or 0)
            done = 0
            with open(target, "wb") as fh:
                while True:
                    chunk = response.read(1024 * 256)
                    if not chunk:
                        break
                    fh.write(chunk)
                    done += len(chunk)
                    if progress and total:
                        progress(min(1.0, done / total))
    except Exception as exc:
        raise RuntimeError(
            "معرفتش أنزّل مثبت Tesseract (يمكن النت فاصل). "
            "جرّب زرار فتح صفحة التنزيل.") from exc
    try:
        # /S = silent NSIS install to the default folder, which
        # find_tesseract() already knows how to locate.
        subprocess.Popen([str(target), "/S"],
                         creationflags=getattr(subprocess,
                                               "CREATE_NO_WINDOW", 0))
    except Exception as exc:
        raise RuntimeError(
            f"نزّلت المثبت بس معرفتش أشغّله. شغّله بنفسك من: {target}"
        ) from exc
    return target
