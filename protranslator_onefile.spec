# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file - ONE FILE MODE.
Tạo ra MỘT file ProTranslator.exe duy nhất (~120MB).

Cách dùng:
    pyinstaller protranslator_onefile.spec --clean --noconfirm
"""

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'anthropic',
        'docx',
        'openpyxl',
        'pptx',
        'fitz',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy.testing',
        'PyQt6.QtNetwork',
        'PyQt6.QtSql',
        'PyQt6.QtTest',
        'PyQt6.QtMultimedia',
        'PyQt6.QtWebEngine',
        'PyQt6.QtWebEngineCore',
        'PyQt6.QtWebEngineWidgets',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Tất cả gộp vào EXE - không có COLLECT
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ProTranslator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                   # Nén UPX để giảm size
    upx_exclude=[
        'vcruntime140.dll',     # Một số dll không nên nén UPX
        'python311.dll',
        'qwindows.dll',
        'qwindowsvistastyle.dll',
    ],
    runtime_tmpdir=None,
    console=False,              # GUI app - không hiện console
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/icon.ico',   # Bỏ comment khi có icon
)
