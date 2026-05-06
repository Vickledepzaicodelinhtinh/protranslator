# ProTranslator – Ứng dụng dịch thuật chuyên nghiệp

Ứng dụng desktop Windows dịch văn bản và tài liệu, **giữ nguyên layout** sau khi dịch. Hỗ trợ song chiều giữa tiếng Việt và 7 ngôn ngữ: Anh, Nhật, Hàn, Pháp, Đức, Tây Ban Nha, Trung. Sử dụng Claude API của Anthropic để đảm bảo chất lượng dịch văn phong doanh nghiệp.

## Tính năng nổi bật

- **Giữ nguyên layout 100%** cho Word, Excel, PowerPoint (font, màu, table, header/footer, slide layout, công thức, image)
- **PDF** với 2 chế độ: xuất ra Word (khuyến nghị) hoặc PDF overlay
- **Dịch văn bản trực tiếp** với khả năng dán nội dung lớn (tự động chia chunk)
- **4 văn phong**: Doanh nghiệp, Thân thiện, Kỹ thuật, Học thuật
- **Thuật ngữ giữ nguyên**: bảo vệ tên thương hiệu, sản phẩm khỏi bị dịch
- **Drag & drop** file, progress bar real-time, kéo thả thuận tiện
- **Giao diện tiếng Việt** thuần, sidebar điều hướng rõ ràng

## Yêu cầu

- Windows 10/11 (64-bit)
- Python 3.10+ (chỉ khi chạy từ source code)
- Claude API key – đăng ký miễn phí tại [console.anthropic.com](https://console.anthropic.com)

## Cài đặt và chạy từ source

```bash
# 1. Clone hoặc tải về thư mục project
cd translator_app

# 2. Tạo virtual environment (khuyến nghị)
python -m venv venv
venv\Scripts\activate              # Windows
# source venv/bin/activate          # Linux/Mac

# 3. Cài dependencies
pip install -r requirements.txt

# 4. Chạy ứng dụng
python main.py
```

Lần đầu chạy: vào tab **Cài đặt** → dán API key → bấm **Kiểm tra kết nối** → **Lưu cài đặt**.

## Đóng gói thành file .exe (Windows)

```bash
# Cài thêm PyInstaller
pip install pyinstaller

# Build
pyinstaller protranslator.spec

# File .exe sẽ ở: dist/ProTranslator/ProTranslator.exe
```

Để có file .exe đơn lẻ (one-file mode), sửa `protranslator.spec`:
- Đổi `exclude_binaries=True` thành `False`
- Xóa toàn bộ block `coll = COLLECT(...)`
- Thêm `a.binaries, a.zipfiles, a.datas,` vào hàm `EXE(...)`

## Cấu trúc dự án

```
translator_app/
├── main.py                    # Entry point
├── requirements.txt
├── protranslator.spec         # PyInstaller config
├── src/
│   ├── core/
│   │   ├── config.py          # Quản lý config, API key, ngôn ngữ
│   │   └── translator.py      # Engine dịch (Claude API + chunking)
│   ├── handlers/              # Xử lý từng định dạng file
│   │   ├── docx_handler.py    # Word - giữ nguyên runs/format
│   │   ├── xlsx_handler.py    # Excel - giữ nguyên cells/formulas
│   │   ├── pptx_handler.py    # PowerPoint - giữ nguyên slides
│   │   ├── pdf_handler.py     # PDF - 2 mode: docx hoặc overlay
│   │   └── text_handler.py    # Text/Markdown
│   └── ui/
│       ├── main_window.py     # Cửa sổ chính + 3 tab
│       ├── worker.py          # QThread chạy dịch background
│       └── styles.py          # Stylesheet QSS
└── assets/                    # Icon, logo (nếu có)
```

## Cách hoạt động

### Giữ nguyên layout

- **Word/PowerPoint**: gom các "runs" trong một paragraph để có context dịch tốt → phân bổ ngược về runs theo tỷ lệ độ dài → format từng run (font, bold, color) được bảo toàn nguyên vẹn
- **Excel**: dịch từng cell có chứa text, bỏ qua công thức và số → format cell, merged cells, styles giữ nguyên
- **PDF**: trích text theo block → dịch → tái tạo Word giữ structure cơ bản
- **Markdown/Text**: prompt được thiết kế để bảo toàn `**bold**`, `# heading`, lists, tables, code blocks

### Chất lượng dịch

System prompt yêu cầu Claude:
- Dịch tự nhiên, đúng văn phong (business/casual/technical/academic)
- Giữ nguyên placeholders, URLs, tên riêng
- Output sạch (không thêm "Translation:" thừa)
- Tôn trọng danh sách thuật ngữ giữ nguyên do user cung cấp

### Bảo mật

- API key lưu cục bộ tại `%APPDATA%\ProTranslator\config.json`
- Không gửi data lên server nào ngoài Anthropic API
- Toàn bộ xử lý file diễn ra trên máy local

## Tips sử dụng

- **File lớn**: chia file thành nhiều file nhỏ hơn để tránh timeout
- **PDF scan/ảnh**: cần OCR trước (app này không tự động OCR)
- **Excel có công thức**: công thức sẽ được giữ nguyên, chỉ dịch text
- **Tiết kiệm chi phí**: dùng model Claude Haiku 4.5 cho file đơn giản
- **Chất lượng cao nhất**: dùng Claude Opus 4.7 cho tài liệu quan trọng

## Khắc phục sự cố

| Lỗi | Cách xử lý |
|-----|-----------|
| `API Error: 401` | API key sai – kiểm tra lại trong Cài đặt |
| `API Error: 429` | Vượt rate limit – chờ vài giây rồi thử lại |
| `API Error: 529` | Server Anthropic quá tải – thử lại sau |
| File .docx mở không được | File gốc bị lỗi/khóa – kiểm tra với Word |
| PDF dịch xong layout sai | Dùng chế độ "Xuất ra Word" thay vì PDF |

## License

Mã nguồn cá nhân – sử dụng tự do cho mục đích nội bộ doanh nghiệp.
