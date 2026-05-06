@echo off
REM ============================================================
REM  Build Portable - Tu dong build va dong goi ban Portable
REM ============================================================
REM  Chay file nay tren Windows tu thu muc translator_app
REM  Yeu cau: da cai Python, da co venv voi deps + pyinstaller
REM ============================================================

setlocal
cd /d "%~dp0"

echo.
echo =========================================================
echo   ProTranslator - Build Portable Edition
echo =========================================================
echo.

REM Buoc 1: Kich hoat venv
if exist "venv\Scripts\activate.bat" (
    echo [1/4] Kich hoat virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [CANH BAO] Khong tim thay venv. Dung Python he thong.
)

REM Buoc 2: Kiem tra PyInstaller
echo [2/4] Kiem tra PyInstaller...
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo PyInstaller chua duoc cai. Dang cai...
    pip install pyinstaller
    if errorlevel 1 (
        echo [LOI] Khong cai duoc PyInstaller
        pause
        exit /b 1
    )
)

REM Buoc 3: Build PyInstaller
echo [3/4] Build voi PyInstaller (mat ~3-5 phut)...
pyinstaller protranslator_portable.spec --clean --noconfirm
if errorlevel 1 (
    echo [LOI] PyInstaller build that bai
    pause
    exit /b 1
)

REM Buoc 4: Dong goi thanh zip portable
echo [4/4] Dong goi thanh ZIP portable...
python make_portable.py
if errorlevel 1 (
    echo [LOI] Dong goi that bai
    pause
    exit /b 1
)

echo.
echo =========================================================
echo   HOAN TAT! Kiem tra file ProTranslator-Portable-*.zip
echo =========================================================
echo.
pause
