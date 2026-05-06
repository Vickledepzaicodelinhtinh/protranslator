# ProTranslator Portable – Hướng dẫn sử dụng

## Cài đặt: KHÔNG CẦN!

Đây là phiên bản portable. Bạn chỉ cần:

1. **Giải nén** file zip ra bất cứ thư mục nào (Desktop, USB, ổ D:\, OneDrive...)
2. **Chạy** một trong 2 cách sau:
   - Double-click `ProTranslator.exe`
   - Hoặc double-click `Run_ProTranslator.bat`

Lần đầu chạy, Windows có thể hỏi xác nhận chạy phần mềm không rõ nguồn gốc – chọn **More info** → **Run anyway**.

## Vị trí lưu cài đặt

Khác với phiên bản cài đặt thông thường, bản portable lưu **mọi cài đặt** (API key, ngôn ngữ, văn phong...) trong thư mục `portable_data\` ngay bên cạnh file `ProTranslator.exe`.

**Nghĩa là:**
- Copy cả thư mục sang USB → mang đi đâu cũng có sẵn cài đặt
- Xóa thư mục `portable_data\` → khôi phục về mặc định
- Không ghi vào registry, không cần admin rights

## Cấu trúc thư mục

```
ProTranslator-Portable/
├── ProTranslator.exe          ← File chạy chính
├── Run_ProTranslator.bat      ← Launcher tiện lợi
├── portable.flag              ← KHÔNG XÓA (đánh dấu chế độ portable)
├── README.txt                 ← File này
├── _internal/                 ← Thư viện (không động vào)
└── portable_data/             ← Tự tạo khi chạy lần đầu
    └── config.json            ← Cài đặt của bạn
```

## Yêu cầu hệ thống

- Windows 10 (64-bit) hoặc cao hơn
- ~200 MB dung lượng trống
- Kết nối internet (để gọi Claude API)

## Lần đầu sử dụng

1. Khởi động app
2. Vào tab **⚙️ Cài đặt**
3. Dán **API Key** của Anthropic Claude (lấy tại [console.anthropic.com](https://console.anthropic.com))
4. Bấm **Kiểm tra kết nối** – nếu hiện dấu ✓ là OK
5. Bấm **Lưu cài đặt**
6. Chuyển sang tab **📝 Dịch văn bản** hoặc **📁 Dịch file** để bắt đầu dịch

## Lỗi thường gặp

### "Windows protected your PC" / "Unknown publisher"
- Bấm **More info** → **Run anyway** (lần đầu)
- Đây là cảnh báo mặc định của Windows với phần mềm chưa được Microsoft chứng nhận

### App không khởi động được
- Kiểm tra Windows version (cần Win 10 trở lên)
- Cài Microsoft Visual C++ Redistributable: https://aka.ms/vs/17/release/vc_redist.x64.exe
- Tắt antivirus tạm thời và chạy lại

### "API Error: 401"
- API key sai hoặc đã hết hạn – kiểm tra lại trong tab Cài đặt
- Kiểm tra account Anthropic còn credit không

### Dịch chậm hoặc bị treo
- Vào tab Cài đặt, đổi model sang **Claude Haiku 4.5** (nhanh hơn)
- Kiểm tra kết nối internet

## Gỡ cài đặt

Đơn giản: **xóa cả thư mục** chứa app. Không có file rác nào còn sót lại trên hệ thống.

## Hỗ trợ

Mọi thắc mắc liên hệ admin nội bộ hoặc gửi email cho team IT.

---
*ProTranslator v1.0.0 Portable Edition*
