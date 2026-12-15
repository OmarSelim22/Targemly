# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Targemly.exe (one file, windowed, with icon).

Build (Windows):  pyinstaller --noconfirm --clean targemly.spec
build_exe.bat and the GitHub Actions workflow run tools/make_icon.py
first so assets/targemly.ico exists, and the workflow also drops a
bundled Tesseract into ./tesseract/ when available so gamers need
zero setup — the spec includes it automatically when present.
"""
import os

datas = []
if os.path.exists(os.path.join("assets", "icon.png")):
    datas.append((os.path.join("assets", "icon.png"), "assets"))
if os.path.exists(os.path.join("assets", "targemly.ico")):
    datas.append((os.path.join("assets", "targemly.ico"), "assets"))
if os.path.isdir("tesseract"):
    datas.append(("tesseract", "tesseract"))

a = Analysis(
    ["run_targemly.py"],
    pathex=["src"],
    binaries=[],
    datas=datas,
    hiddenimports=["pystray._win32", "keyboard"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Targemly",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # windowed: no console behind the GUI
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join("assets", "targemly.ico"),
)
