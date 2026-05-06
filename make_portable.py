"""
Script tự động đóng gói bản portable thành ProTranslator-Portable.zip.

Chạy script này SAU KHI đã build bằng PyInstaller:
    pyinstaller protranslator_portable.spec --clean --noconfirm
    python make_portable.py

Output: ProTranslator-Portable-1.0.0.zip
"""
import os
import shutil
import sys
import zipfile
from pathlib import Path

VERSION = "1.0.0"
APP_NAME = "ProTranslator"

# Đường dẫn các thư mục
BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR / "dist" / "ProTranslator"           # Output từ PyInstaller
PORTABLE_DIR = BASE_DIR / "build_portable" / f"{APP_NAME}-Portable"  # Staging
OUTPUT_ZIP = BASE_DIR / f"{APP_NAME}-Portable-{VERSION}.zip"

# Files cần copy thêm vào bản portable (ngoài output PyInstaller)
EXTRA_FILES = [
    ("portable.flag", "portable.flag"),
    ("Run_ProTranslator.bat", "Run_ProTranslator.bat"),
    ("README_PORTABLE.txt", "README.txt"),
]


def check_prerequisites():
    """Kiểm tra đã build PyInstaller chưa."""
    if not DIST_DIR.exists():
        print("❌ LỖI: Chưa build PyInstaller.")
        print(f"   Không tìm thấy: {DIST_DIR}")
        print("\nVui lòng chạy lệnh sau trước:")
        print("   pyinstaller protranslator_portable.spec --clean --noconfirm")
        sys.exit(1)

    exe_path = DIST_DIR / f"{APP_NAME}.exe"
    if not exe_path.exists():
        print(f"❌ LỖI: Không tìm thấy {exe_path}")
        sys.exit(1)

    for src_name, _ in EXTRA_FILES:
        if not (BASE_DIR / src_name).exists():
            print(f"❌ LỖI: Thiếu file {src_name}")
            sys.exit(1)

    print("✓ Tất cả file cần thiết đã sẵn sàng")


def prepare_portable_dir():
    """Tạo thư mục staging cho bản portable."""
    if PORTABLE_DIR.exists():
        print(f"🗑  Xóa thư mục staging cũ: {PORTABLE_DIR}")
        shutil.rmtree(PORTABLE_DIR)

    PORTABLE_DIR.parent.mkdir(parents=True, exist_ok=True)

    print(f"📦 Copy build PyInstaller → {PORTABLE_DIR}")
    shutil.copytree(DIST_DIR, PORTABLE_DIR)


def copy_extra_files():
    """Copy các file đi kèm bản portable."""
    print("📄 Copy các file portable kèm theo:")
    for src_name, dest_name in EXTRA_FILES:
        src = BASE_DIR / src_name
        dest = PORTABLE_DIR / dest_name
        shutil.copy2(src, dest)
        print(f"   ✓ {src_name} → {dest_name}")


def create_zip():
    """Đóng gói thành file zip."""
    if OUTPUT_ZIP.exists():
        print(f"🗑  Xóa zip cũ: {OUTPUT_ZIP}")
        OUTPUT_ZIP.unlink()

    print(f"🗜  Đang nén thành {OUTPUT_ZIP.name}...")

    total_files = sum(1 for _ in PORTABLE_DIR.rglob('*') if _.is_file())
    current = 0

    with zipfile.ZipFile(
        OUTPUT_ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=9
    ) as zf:
        for file_path in PORTABLE_DIR.rglob('*'):
            if file_path.is_file():
                # Đường dẫn trong zip: ProTranslator-Portable/...
                arcname = PORTABLE_DIR.name / file_path.relative_to(PORTABLE_DIR)
                zf.write(file_path, arcname)
                current += 1
                if current % 50 == 0 or current == total_files:
                    pct = current * 100 // total_files
                    print(f"   {current}/{total_files} files ({pct}%)", end='\r')

    print(f"\n✓ Đã tạo: {OUTPUT_ZIP}")


def print_summary():
    """In tổng kết."""
    if not OUTPUT_ZIP.exists():
        return

    size_mb = OUTPUT_ZIP.stat().st_size / (1024 * 1024)
    print("\n" + "=" * 60)
    print(f"✨ HOÀN TẤT - Bản Portable đã sẵn sàng phân phối")
    print("=" * 60)
    print(f"📦 File:      {OUTPUT_ZIP.name}")
    print(f"💾 Kích thước: {size_mb:.1f} MB")
    print(f"📁 Vị trí:     {OUTPUT_ZIP}")
    print("\n📋 User cần làm:")
    print("   1. Tải file zip về")
    print("   2. Giải nén ra bất cứ đâu (Desktop, USB, ổ D:\\...)")
    print("   3. Double-click ProTranslator.exe để chạy")
    print("\n💡 Test ngay: giải nén ra và chạy thử trên máy này")
    print("=" * 60)


def main():
    print("🚀 ProTranslator - Build Portable Edition")
    print("=" * 60)

    check_prerequisites()
    prepare_portable_dir()
    copy_extra_files()
    create_zip()
    print_summary()


if __name__ == '__main__':
    main()
