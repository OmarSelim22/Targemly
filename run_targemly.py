"""Double-click / `py run_targemly.py` entry point (no PYTHONPATH needed).

Adds the src/ layout folder to sys.path, then starts the Targemly
main window. The packaged Targemly.exe uses this same file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from targemly.app import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
