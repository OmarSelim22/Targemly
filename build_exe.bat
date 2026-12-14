@echo off
REM Targemly - build a standalone Targemly.exe on Windows
setlocal
cd /d "%~dp0"

echo [1/4] Creating virtual environment...
py -m venv .venv
call .venv\Scripts\activate

echo [2/4] Installing dependencies...
py -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

echo [3/4] Building Targemly.exe (this takes a minute)...
pyinstaller --noconfirm --clean --onefile --windowed --name Targemly --paths src --hidden-import pystray._win32 src\targemly\__main__.py

echo [4/4] Done!
echo Your EXE is at: dist\Targemly.exe
echo NOTE: Tesseract OCR still needs to be installed separately:
echo https://github.com/UB-Mannheim/tesseract/wiki
pause
