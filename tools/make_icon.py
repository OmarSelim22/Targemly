"""Generate assets/targemly.ico (multi-size) + assets/icon.png.

Run automatically by build_exe.bat and the GitHub Actions workflow
before PyInstaller, so the EXE always carries the Targemly icon:
    py tools/make_icon.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from targemly.icon import save_ico, save_png  # noqa: E402

if __name__ == "__main__":
    ico = save_ico(ROOT / "assets" / "targemly.ico")
    png = save_png(ROOT / "assets" / "icon.png", 512)
    print(f"Wrote {ico} and {png}")
