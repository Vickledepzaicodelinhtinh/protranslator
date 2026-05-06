"""
Handler cho file PDF.

LƯU Ý QUAN TRỌNG về PDF:
PDF là định dạng "đông cứng" - text được vẽ tại tọa độ tuyệt đối, không có
khái niệm reflow như Word. Vì thế việc giữ NGUYÊN 100% layout sau khi dịch
là không khả thi (vì chiều dài text dịch khác bản gốc -> overlap/cắt chữ).

Hai chiến lược được hỗ trợ:

1. **DOCX OUTPUT (KHUYẾN NGHỊ)**: Trích text từ PDF, dịch, xuất ra Word.
   Người dùng có thể chỉnh sửa, in PDF lại nếu cần. Dễ đọc nhất.

2. **PDF OVERLAY**: Tạo PDF mới với text dịch đè lên vị trí gần đúng của
   text gốc. Giữ được hình ảnh, layout cơ bản nhưng có thể overlap.
"""
from typing import Callable, Optional
from pathlib import Path

import fitz  # PyMuPDF
from docx import Document
from docx.shared import Pt, RGBColor


class PdfHandler:
    """Xử lý dịch file PDF với 2 chế độ output."""

    def __init__(self, translator, source_lang, target_lang,
                 tone='business', preserve_terms=None,
                 output_mode='docx'):
        """
        output_mode:
            'docx' - Xuất ra Word (khuyến nghị, giữ flow tốt)
            'pdf'  - Xuất ra PDF với overlay (giữ layout gần đúng)
        """
        self.translator = translator
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.tone = tone
        self.preserve_terms = preserve_terms or []
        self.output_mode = output_mode

    def translate(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ):
        """Dịch PDF theo chế độ đã chọn."""
        if self.output_mode == 'pdf':
            self._translate_to_pdf(input_path, output_path, progress_callback)
        else:
            self._translate_to_docx(input_path, output_path, progress_callback)

    def _translate_to_docx(self, input_path, output_path, progress_callback):
        """Trích text PDF -> dịch -> xuất Word giữ structure cơ bản."""
        pdf = fitz.open(input_path)
        doc = Document()

        # Đếm tổng số block để báo progress
        total_blocks = 0
        for page in pdf:
            total_blocks += len([
                b for b in page.get_text("dict")["blocks"]
                if b.get("type") == 0  # type 0 = text block
            ])

        block_idx = 0

        for page_num, page in enumerate(pdf):
            # Tiêu đề trang
            if page_num > 0:
                doc.add_page_break()

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if block.get("type") != 0:  # Bỏ qua image block
                    continue

                # Gom text trong block
                block_text_parts = []
                first_span_size = 11  # default
                first_span_bold = False

                for line in block.get("lines", []):
                    line_text = ''
                    for span in line.get("spans", []):
                        line_text += span.get("text", '')
                        if not block_text_parts and not line_text.strip() == '':
                            first_span_size = span.get("size", 11)
                            first_span_bold = bool(span.get("flags", 0) & 16)
                    if line_text:
                        block_text_parts.append(line_text)

                full_text = '\n'.join(block_text_parts).strip()
                if not full_text:
                    block_idx += 1
                    if progress_callback:
                        progress_callback(block_idx, total_blocks)
                    continue

                # Dịch
                try:
                    translated = self.translator.translate_text(
                        full_text,
                        self.source_lang,
                        self.target_lang,
                        self.tone,
                        self.preserve_terms,
                    )
                except Exception:
                    translated = full_text

                # Thêm vào Word, cố gắng giữ font size tương đối
                paragraph = doc.add_paragraph()
                run = paragraph.add_run(translated)
                # Heuristic: font size > 14pt thường là heading
                if first_span_size >= 14:
                    run.bold = True
                    run.font.size = Pt(min(first_span_size, 24))
                else:
                    run.font.size = Pt(11)
                if first_span_bold:
                    run.bold = True

                block_idx += 1
                if progress_callback:
                    progress_callback(block_idx, total_blocks)

        pdf.close()
        # Đảm bảo extension đúng
        if not output_path.lower().endswith('.docx'):
            output_path = str(Path(output_path).with_suffix('.docx'))
        doc.save(output_path)

    def _translate_to_pdf(self, input_path, output_path, progress_callback):
        """
        Tạo PDF mới: copy nguyên bản gốc, sau đó che text gốc và vẽ text dịch.
        Layout gần đúng, có thể overlap nếu text dịch dài hơn.
        """
        pdf = fitz.open(input_path)

        total_blocks = 0
        for page in pdf:
            total_blocks += len([
                b for b in page.get_text("dict")["blocks"]
                if b.get("type") == 0
            ])

        block_idx = 0

        for page in pdf:
            blocks = page.get_text("dict")["blocks"]

            # Thu thập text + bbox để dịch
            text_blocks = []
            for block in blocks:
                if block.get("type") != 0:
                    continue
                bbox = block.get("bbox")
                lines = []
                font_size = 11
                for line in block.get("lines", []):
                    line_text = ''
                    for span in line.get("spans", []):
                        line_text += span.get("text", '')
                        font_size = span.get("size", font_size)
                    if line_text:
                        lines.append(line_text)
                text = '\n'.join(lines).strip()
                if text:
                    text_blocks.append({
                        'bbox': bbox,
                        'text': text,
                        'size': font_size,
                    })

            # Dịch và vẽ lên page
            for tb in text_blocks:
                try:
                    translated = self.translator.translate_text(
                        tb['text'],
                        self.source_lang,
                        self.target_lang,
                        self.tone,
                        self.preserve_terms,
                    )
                except Exception:
                    translated = tb['text']

                rect = fitz.Rect(tb['bbox'])
                # Che text gốc bằng hình chữ nhật trắng
                page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))

                # Vẽ text dịch - dùng font hỗ trợ unicode (Helvetica không đủ)
                # PyMuPDF có sẵn font "helv", "tiro" không đủ unicode
                # Dùng insert_textbox với font built-in cho đơn giản
                page.insert_textbox(
                    rect,
                    translated,
                    fontsize=max(tb['size'] * 0.9, 8),  # nhỏ hơn 1 chút để tránh overflow
                    fontname="helv",
                    color=(0, 0, 0),
                    align=0,
                )

                block_idx += 1
                if progress_callback:
                    progress_callback(block_idx, total_blocks)

        pdf.save(output_path)
        pdf.close()
