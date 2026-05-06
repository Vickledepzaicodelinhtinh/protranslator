# 🚀 Hướng dẫn build .exe trên GitHub Actions (KHÔNG cần cài Python)

Tài liệu này dành cho người **chưa từng dùng GitHub**. Làm theo từng bước, tổng thời gian ~15 phút.

## 📋 Tổng quan

GitHub có dịch vụ "Actions" cho phép chạy code trên máy ảo Windows của họ.
Bạn chỉ cần upload code lên → GitHub tự động build → bạn tải file .zip về.

**Kết quả cuối:** File `ProTranslator-Portable-1.0.0.zip` ~80MB, end user chỉ cần giải nén + double-click .exe để dùng.

---

## 🎯 Bước 1: Tạo tài khoản GitHub (3 phút)

1. Truy cập https://github.com/signup
2. Nhập email, tạo password, chọn username
3. Verify email
4. Hoàn tất

> 💡 GitHub miễn phí cho dự án cá nhân, có sẵn 2000 phút build/tháng đủ dùng.

---

## 📦 Bước 2: Tạo Repository mới (2 phút)

1. Đăng nhập GitHub, bấm dấu **`+`** ở góc phải trên → **New repository**
2. Điền thông tin:
   - **Repository name**: `protranslator` (hoặc tên bất kỳ)
   - **Description**: `Ứng dụng dịch thuật chuyên nghiệp` (tùy chọn)
   - Chọn **Private** (chỉ mình bạn thấy được) hoặc **Public**
   - **KHÔNG TICK** "Add a README file" (vì project đã có sẵn)
   - **KHÔNG TICK** "Add .gitignore" 
   - **KHÔNG TICK** "Choose a license"
3. Bấm **Create repository**

Sau khi tạo, GitHub sẽ hiện trang hướng dẫn — **bỏ qua, đọc tiếp bên dưới**.

---

## 📤 Bước 3: Upload code lên GitHub (5 phút)

Có 2 cách. **Chọn 1 cách phù hợp với bạn:**

### Cách A: Dùng web GitHub (dễ nhất, không cần cài gì) ⭐

1. Trên trang repository vừa tạo, bấm link **"uploading an existing file"**
   (link nằm ở giữa trang, trong dòng *"...or push an existing repository..."*)

   Hoặc truy cập trực tiếp: `https://github.com/<USERNAME>/<REPO>/upload/main`

2. **Giải nén** file `ProTranslator.zip` ra Desktop trước

3. **Kéo thả TOÀN BỘ** nội dung bên trong thư mục `translator_app/` (không phải kéo cả thư mục) vào trang web GitHub.
   
   ⚠️ **Quan trọng:** Phải kéo nội dung BÊN TRONG thư mục, để các file như `main.py`, thư mục `src/`, `.github/`... nằm ở root của repository.

4. Đợi tất cả file upload xong (có thanh progress xanh ở mỗi file)

5. Cuộn xuống dưới, ô **"Commit changes"**:
   - Title: `Initial commit`
   - Bấm nút **Commit changes** màu xanh

> 🔥 **LƯU Ý CỰC QUAN TRỌNG**: Thư mục `.github` (có dấu chấm ở đầu) chứa file workflow là TRÁI TIM của hệ thống build. Nếu thư mục này không hiện trên web sau khi upload, **GitHub Actions sẽ không chạy**. Xem mục Troubleshooting bên dưới nếu gặp vấn đề.

### Cách B: Dùng GitHub Desktop (tiện hơn nếu sẽ dùng nhiều lần)

1. Tải GitHub Desktop: https://desktop.github.com
2. Cài đặt → đăng nhập tài khoản
3. **File → Clone repository** → chọn repo vừa tạo → Clone
4. Mở thư mục clone, copy toàn bộ file từ `translator_app/` vào
5. Trong GitHub Desktop: nhập commit message → **Commit to main** → **Push origin**

---

## ▶️ Bước 4: Chạy build trên GitHub Actions (1 phút khởi động + 5-7 phút build)

1. Vào repository trên GitHub web
2. Bấm tab **Actions** (ở thanh menu trên: Code | Issues | Pull requests | **Actions** | ...)

3. Lần đầu, GitHub có thể hỏi *"Workflows aren't being run on this repository"* → bấm **I understand my workflows, go ahead and enable them**

4. Bên trái thấy workflow tên **"Build Windows Portable"** → Bấm vào

5. Bên phải có nút **"Run workflow"** màu xám → bấm → **Run workflow** màu xanh

6. **Đợi 5-7 phút**. Bạn sẽ thấy:
   - Vòng tròn vàng quay = đang build
   - ✅ Xanh = thành công
   - ❌ Đỏ = lỗi (xem mục Troubleshooting)

> 💡 Trong khi đợi, bạn có thể bấm vào job đang chạy để xem log real-time, rất thú vị.

---

## 📥 Bước 5: Tải file .exe đã build (30 giây)

1. Sau khi build thành công (dấu ✅), bấm vào tên build run vừa chạy

2. Cuộn xuống cuối trang, mục **"Artifacts"** sẽ thấy:
   ```
   📦 ProTranslator-Portable-Windows
   ```

3. Bấm vào → tự động tải về file `ProTranslator-Portable-Windows.zip`

4. Giải nén file zip vừa tải → bên trong có file **`ProTranslator-Portable-1.0.0.zip`** (~80MB)

5. **File này là file cuối cùng để gửi cho user!**

---

## ✅ Bước 6: Test trên máy Windows

1. Gửi file `ProTranslator-Portable-1.0.0.zip` cho user (qua email, OneDrive, USB...)

2. User làm 3 bước:
   - **Tải về**
   - **Giải nén** ra Desktop hoặc bất cứ đâu
   - **Double-click** `ProTranslator.exe` trong thư mục giải nén

3. Lần đầu chạy, Windows có thể hiện cảnh báo:
   > "Windows protected your PC"
   
   → Bấm **More info** → **Run anyway** (chỉ cần làm 1 lần)

4. App khởi động, vào tab **Cài đặt** → nhập **API Key** Claude → **Lưu**

5. Bắt đầu dịch! 🎉

---

## 🔄 Cập nhật khi sửa code

Lần sau bạn muốn build lại sau khi sửa code:

**Cách A (qua web):**
1. Vào repository → tìm file cần sửa → bấm icon bút chì → sửa → Commit changes
2. Vào tab Actions → đợi tự động build (workflow chạy mỗi lần push)
3. Tải file mới ở Artifacts

**Cách B (qua GitHub Desktop):**
1. Sửa code trong thư mục local
2. Mở GitHub Desktop → Commit → Push
3. Vào tab Actions trên web → đợi build → tải file mới

---

## 🏷️ Tạo Release chính thức (tùy chọn)

Khi muốn có một bản "phát hành chính thức" có link cố định để chia sẻ:

1. Trên GitHub web, vào repository
2. Bấm tab **Code**, bên phải tìm **Releases** → **Create a new release**
3. **Choose a tag** → gõ `v1.0.0` → **Create new tag: v1.0.0**
4. Title: `ProTranslator v1.0.0`
5. Mô tả thay đổi
6. Bấm **Publish release**

GitHub Actions sẽ tự động build và đính kèm file `.zip` vào release. Sau đó, bất kỳ ai có link release đều tải được trực tiếp.

---

## 🐛 Troubleshooting

### "Workflow này không xuất hiện trong tab Actions"

**Nguyên nhân:** Thư mục `.github/workflows/` không được upload đúng.

**Cách xử lý:**
1. Vào repository trên web, kiểm tra xem có thư mục `.github` không
2. Nếu không có:
   - Bấm **Add file** → **Create new file**
   - Trong ô tên file, gõ chính xác: `.github/workflows/build-windows.yml` (chú ý: dấu chấm và dấu gạch chéo)
   - Copy nội dung từ file local `.github/workflows/build-windows.yml` paste vào
   - Commit changes

### "Build bị đỏ ❌"

1. Bấm vào build run đỏ → bấm vào job thất bại → đọc log
2. Lỗi thường gặp:
   - **`No module named X`**: thiếu module trong `requirements.txt` → thêm vào → push lại
   - **`File not found: protranslator_portable.spec`**: chưa upload file spec → upload bổ sung
   - **Timeout**: hiếm gặp, chỉ cần Run workflow lại

### "File zip tải về bị hỏng"

GitHub Artifacts tự nén thêm 1 lớp zip. Cách giải nén đúng:
1. Tải file `ProTranslator-Portable-Windows.zip` từ Artifacts
2. Giải nén lần 1 → thấy file `ProTranslator-Portable-1.0.0.zip` bên trong
3. Đây mới là file cuối để gửi user

### "End user mở .exe bị Windows chặn"

Đây là cảnh báo SmartScreen do file chưa được Microsoft chứng nhận, **không phải lỗi của bạn**. User chỉ cần:
- Bấm **More info** → **Run anyway** (1 lần đầu duy nhất)

Để loại bỏ hoàn toàn cảnh báo này, cần mua Code Signing certificate (~$100-300/năm).

### "Tôi không muốn workflow chạy mỗi lần push code"

Sửa file `.github/workflows/build-windows.yml`, **xóa** hoặc comment phần `push:`:

```yaml
on:
  workflow_dispatch:    # Giữ lại - chỉ build khi bấm nút thủ công
  # push:               # Comment out
  #   branches: [main]
```

---

## 💰 Chi phí

- Repository **Public**: hoàn toàn miễn phí, build không giới hạn
- Repository **Private**: miễn phí 2000 phút/tháng (đủ build ~285 lần)

Nếu vượt quota, GitHub không charge bạn đâu — workflow chỉ ngừng chạy đến tháng sau.

---

## 🎓 Tóm tắt 1 dòng

```
Tải code → Tạo GitHub repo → Upload → Tab Actions → Run workflow → Đợi 7 phút → Tải zip → Gửi user
```

Một lần setup, dùng mãi mãi. Không cần cài Python, không cần học command line.
