"""
Handler cho file Word (.docx).

Chiến lược giữ nguyên layout:
- Đọc từng RUN (đơn vị format nhỏ nhất trong docx) thay vì paragraph.
- Mỗi run có format riêng (bold, italic, font, color...) - chỉ thay text, giữ nguyên format.
- Xử lý cả paragraph trong body, table, header, footer, footnote.
- Gom các runs lân cận có cùng style để dịch context tốt hơn, sau đó phân bổ lại.
"""
from typing import Callable, Optional
from docx import Document
from docx.document import Document as DocType
from docx.oxml.ns import qn


class DocxHandler:
    """Xử lý dịch file .docx giữ nguyên layout hoàn toàn."""

    def __init__(self, translator, source_lang, target_lang,
                 tone='business', preserve_terms=None):
        self.translator = translator
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.tone = tone
        self.preserve_terms = preserve_terms or []

    def translate(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ):
        """Dịch file docx và lưu kết quả vào output_path."""
        doc = Document(input_path)

        # Thu thập tất cả paragraph cần dịch
        all_paragraphs = self._collect_all_paragraphs(doc)
        total = len(all_paragraphs)

        for i, para in enumerate(all_paragraphs):
            self._translate_paragraph(para)
            if progress_callback:
                progress_callback(i + 1, total)

        doc.save(output_path)

    def _collect_all_paragraphs(self, doc: DocType) -> list:
        """Thu thập paragraph từ body, table, header, footer."""
        paragraphs = []

        # Body paragraphs
        paragraphs.extend(doc.paragraphs)

        # Tables trong body
        for table in doc.tables:
            paragraphs.extend(self._get_table_paragraphs(table))

        # Header & Footer của mỗi section
        for section in doc.sections:
            for hf in [section.header, section.footer,
                       section.first_page_header, section.first_page_footer,
                       section.even_page_header, section.even_page_footer]:
                if hf is None:
                    continue
                paragraphs.extend(hf.paragraphs)
                for table in hf.tables:
                    paragraphs.extend(self._get_table_paragraphs(table))

        return paragraphs

    def _get_table_paragraphs(self, table) -> list:
        """Lấy hết paragraph trong bảng (kể cả nested table)."""
        result = []
        for row in table.rows:
            for cell in row.cells:
                result.extend(cell.paragraphs)
                for nested in cell.tables:
                    result.extend(self._get_table_paragraphs(nested))
        return result

    def _translate_paragraph(self, paragraph):
        """
        Dịch một paragraph nhưng giữ nguyên format của từng run.

        Cách tiếp cận: gộp text của tất cả runs trong paragraph để dịch
        có context, sau đó phân bổ lại theo tỷ lệ độ dài ban đầu.
        Đây là compromise giữa giữ nguyên format và chất lượng dịch.
        """
        runs = paragraph.runs
        if not runs:
            return

        # Lấy text gốc kèm độ dài từng run
        run_texts = [r.text for r in runs]
        full_text = ''.join(run_texts)

        if not full_text.strip():
            return

        # Dịch nguyên paragraph
        try:
            translated = self.translator.translate_text(
                full_text,
                self.source_lang,
                self.target_lang,
                self.tone,
                self.preserve_terms,
            )
        except Exception:
            # Nếu lỗi thì giữ nguyên text gốc
            return

        # Phân bổ text dịch về các runs
        self._distribute_text_to_runs(runs, run_texts, translated)

    def _distribute_text_to_runs(self, runs, original_texts, translated):
        """
        Phân bổ text đã dịch về các runs theo tỷ lệ độ dài.

        Logic:
        - Nếu chỉ có 1 run: gán toàn bộ
        - Nếu có nhiều runs: phân bổ theo tỷ lệ ký tự, run cuối nhận phần dư
        - Run rỗng giữ nguyên rỗng
        """
        non_empty_indices = [i for i, t in enumerate(original_texts) if t]

        if len(non_empty_indices) <= 1:
            # Trường hợp đơn giản: dồn hết vào run đầu tiên có nội dung
            if non_empty_indices:
                idx = non_empty_indices[0]
                runs[idx].text = translated
                # Xóa text các runs khác
                for i, r in enumerate(runs):
                    if i != idx:
                        r.text = ''
            return

        # Phân bổ theo tỷ lệ
        total_orig_len = sum(len(t) for t in original_texts)
        if total_orig_len == 0:
            return

        translated_len = len(translated)
        cursor = 0

        for i, run in enumerate(runs):
            orig_len = len(original_texts[i])
            if orig_len == 0:
                run.text = ''
                continue

            if i == non_empty_indices[-1]:
                # Run cuối cùng nhận phần còn lại
                run.text = translated[cursor:]
            else:
                # Phân bổ theo tỷ lệ
                portion = round(translated_len * orig_len / total_orig_len)
                end = min(cursor + portion, translated_len)
                # Cố gắng cắt tại khoảng trắng để không bị giữa từ
                if end < translated_len and translated[end] not in ' \n\t,.;:':
                    # Tìm khoảng trắng gần nhất trong phạm vi cho phép
                    for offset in range(min(20, translated_len - end)):
                        if translated[end + offset] in ' \n\t':
                            end = end + offset + 1
                            break
                run.text = translated[cursor:end]
                cursor = end
