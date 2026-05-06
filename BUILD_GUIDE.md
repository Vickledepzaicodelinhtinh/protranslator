# Hướng dẫn build ProTranslator thành file .exe Windows

## Quick Start

```cmd
# 1. Tạo venv và cài dependencies
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install pyinstaller

# 2. Test chạy thử
python main.py

# 3. Build (chọn 1 trong 2)
pyinstaller protranslator.spec --clean --noconfirm           # one-folder (~150MB folder)
pyinstaller protranslator_onefile.spec --clean --noconfirm   # one-file (~120MB single .exe)
```

File output ở: `dist\ProTranslator\ProTranslator.exe` hoặc `dist\ProTranslator.exe`.

## Khắc phục lỗi thường gặp khi build

### Lỗi: `ModuleNotFoundError: No module named 'xxx'` khi chạy file .exe

PyInstaller không phát hiện được module imported gián tiếp. Mở file `.spec`, thêm vào `hiddenimports`:

```python
hiddenimports=[
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    # ... thêm module bị thiếu vào đây
    'tên_module_bị_thiếu',
],
```

Build lại với `--clean`.

### Lỗi: `Failed to load Python DLL`

Thường xảy ra khi pip install bị thiếu Visual C++ Runtime. Cài Microsoft Visual C++ Redistributable 2015-2022:
https://aka.ms/vs/17/release/vc_redist.x64.exe

### Lỗi: File .exe bị Windows Defender / antivirus chặn

Đây là **false positive** rất phổ biến với PyInstaller (do bootloader bị một số AV nhận nhầm). Cách xử lý:

**Cách 1 - Tắt UPX**: Sửa file spec, đổi `upx=True` thành `upx=False` rồi build lại. File to hơn nhưng ít bị flag hơn.

**Cách 2 - Code signing**: Mua chứng chỉ Code Signing (~$100-300/năm từ DigiCert, Sectigo, SSL.com), ký file .exe bằng signtool. Đây là cách chuẩn doanh nghiệp dùng.

```cmd
signtool sign /f mycert.pfx /p password /t http://timestamp.digicert.com dist\ProTranslator.exe
```

**Cách 3 - Submit lên Microsoft** để gỡ false positive: https://www.microsoft.com/en-us/wdsi/filesubmission

### Lỗi: File .exe khởi động nhưng đóng ngay

Build với console để xem lỗi:

1. Sửa spec file: `console=False` → `console=True`
2. Build lại
3. Chạy file .exe từ Command Prompt để xem lỗi
4. Sau khi fix xong, đổi lại `console=False`

### Lỗi: `PyQt6 could not load Qt platform plugin "windows"`

Thiếu Qt plugins. Thêm vào spec file:

```python
from PyInstaller.utils.hooks import collect_data_files

a = Analysis(
    ...
    datas=collect_data_files('PyQt6'),
    ...
)
```

### File .exe quá lớn

Cách giảm size:

1. **Loại bỏ module không dùng** - thêm vào `excludes` trong spec:
```python
excludes=[
    'tkinter', 'matplotlib', 'numpy', 'pandas',
    'PyQt6.QtNetwork', 'PyQt6.QtSql', 'PyQt6.QtTest',
    'PyQt6.QtMultimedia', 'PyQt6.QtWebEngine',
],
```

2. **Bật UPX compression** (đã bật mặc định trong spec): `upx=True`

3. **Cài UPX** để compression hoạt động:
   - Tải tại https://upx.github.io/
   - Giải nén vào `C:\upx\`
   - Thêm `C:\upx\` vào PATH
   - Build lại

4. **Dùng môi trường Python sạch**: Tạo venv mới chỉ cài đúng dependencies cần.

### Build chậm hoặc bị treo

- Tắt antivirus tạm thời khi build (sau đó bật lại)
- Build từ ổ SSD thay vì HDD
- Đảm bảo còn ít nhất 5GB dung lượng trống

## Tạo bộ cài đặt Setup.exe (Inno Setup)

Sau khi có file .exe ở chế độ one-folder, dùng Inno Setup để tạo installer:

1. Tải Inno Setup: https://jrsoftware.org/isdl.php
2. Cài đặt
3. File→New từ wizard, hoặc dùng file `installer.iss` đi kèm trong project
4. Compile (F9) → ra file `Output\ProTranslator-Setup.exe`

## Test file .exe trên máy sạch

Trước khi phân phối, test trên máy Windows **chưa cài Python**:

1. Copy file .exe (hoặc folder `dist\ProTranslator\`) sang máy khác
2. Double-click chạy
3. Kiểm tra: app khởi động? Dịch được? API key lưu được?
4. Test với file Word/Excel/PDF thực tế

## Kích thước file thực tế

| Cấu hình | Kích thước | Khởi động |
|----------|-----------|-----------|
| One-folder, không UPX | ~250 MB | 1-2s |
| One-folder, UPX | ~150 MB | 1-2s |
| One-file, không UPX | ~200 MB | 4-6s |
| One-file, UPX | ~120 MB | 3-5s |

## Tự động hóa build (CI/CD)

File `.github/workflows/build.yml` có thể tự động build trên GitHub Actions:

```yaml
name: Build Windows EXE
on:
  push:
    tags: ['v*']
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt pyinstaller
      - run: pyinstaller protranslator.spec --clean --noconfirm
      - uses: actions/upload-artifact@v4
        with:
          name: ProTranslator-Windows
          path: dist/ProTranslator/
```
