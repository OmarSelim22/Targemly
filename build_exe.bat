@echo off
REM ============================================================
REM  Targemly - build Targemly.exe on Windows (double-click me)
REM  Output: dist\Targemly.exe  (one file, with icon, no console)
REM ============================================================
setlocal
cd /d "%~dp0"

echo [1/5] Creating virtual environment...
py -m venv .venv
call .venv\Scripts\activate

echo [2/5] Installing dependencies...
py -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

echo [3/5] Generating the Targemly icon (.ico)...
py tools\make_icon.py

echo [4/5] Building Targemly.exe (this takes a minute)...
pyinstaller --noconfirm --clean targemly.spec

echo [5/5] Done!
echo Your EXE is at: dist\Targemly.exe
echo Double-click it - the main window opens, no commands needed.
echo NOTE: if Tesseract OCR is not installed yet, Targemly itself
echo will guide you with a one-click install button on first run.
pause
