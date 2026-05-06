@echo off
REM ============================================================
REM  ProTranslator Portable Launcher
REM  Khoi dong ung dung va xu ly loi neu co
REM ============================================================

cd /d "%~dp0"

REM Kiem tra .exe co ton tai khong
if not exist "ProTranslator.exe" (
    echo.
    echo [LOI] Khong tim thay ProTranslator.exe trong thu muc nay.
    echo Vui long giai nen lai bo Portable hoac kiem tra file da bi xoa chua.
    echo.
    pause
    exit /b 1
)

REM Khoi dong app
start "" "ProTranslator.exe"
exit /b 0
