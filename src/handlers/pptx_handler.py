"""
Handler cho file PowerPoint (.pptx).

Chiến lược giữ nguyên layout:
- Duyệt từng slide → từng shape → từng paragraph → từng run.
- Chỉ thay text trong run, giữ nguyên format (font, size, color, bold...).
- Xử lý cả text trong table, group shapes, và speaker notes.
- KHÔNG đụng tới image, chart data, animation - chỉ dịch text.
"""
from typing import Callable, Optional
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


class PptxHandler:
    """Xử lý dịch file .pptx giữ nguyên slide layout."""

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
        """Dịch file pptx và lưu vào output_path."""
        prs = Presentation(input_path)

        # Thu thập tất cả paragraph cần dịch (đã flatten từ shape)
        paragraphs = []
        for slide in prs.slides:
            paragraphs.extend(self._collect_paragraphs_from_slide(slide))

            # Speaker notes
            if slide.has_notes_slide:
                notes = slide.notes_slide
                if notes.notes_text_frame is not None:
                    paragraphs.extend(notes.notes_text_frame.paragraphs)

        total = len(paragraphs)
        for i, para in enumerate(paragraphs):
            self._translate_paragraph(para)
            if progress_callback:
                progress_callback(i + 1, total)

        prs.save(output_path)

    def _collect_paragraphs_from_slide(self, slide) -> list:
        """Lấy tất cả paragraph từ shape trong slide (gồm cả nested)."""
        paragraphs = []
        for shape in slide.shapes:
            paragraphs.extend(self._extract_paragraphs(shape))
        return paragraphs

    def _extract_paragraphs(self, shape) -> list:
        """Đệ quy lấy paragraph từ một shape (xử lý group, table, text frame)."""
        result = []

        # Group shape: đệ quy
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            for sub_shape in shape.shapes:
                result.extend(self._extract_paragraphs(sub_shape))
            return result

        # Table: lấy paragraph từ từng cell
        if shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    if cell.text_frame is not None:
                        result.extend(cell.text_frame.paragraphs)
            return result

        # Text frame thường
        if shape.has_text_frame:
            result.extend(shape.text_frame.paragraphs)

        return result

    def _translate_paragraph(self, paragraph):
        """Dịch paragraph, gộp runs để có context, sau đó phân bổ lại."""
        runs = paragraph.runs
        if not runs:
            return

        run_texts = [r.text for r in runs]
        full_text = ''.join(run_texts)

        if not full_text.strip():
            return

        try:
            translated = self.translator.translate_text(
                full_text,
                self.source_lang,
                self.target_lang,
                self.tone,
                self.preserve_terms,
            )
        except Exception:
            return

        self._distribute_text_to_runs(runs, run_texts, translated)

    def _distribute_text_to_runs(self, runs, original_texts, translated):
        """Phân bổ text dịch về các run theo tỷ lệ độ dài."""
        non_empty_indices = [i for i, t in enumerate(original_texts) if t]

        if len(non_empty_indices) <= 1:
            if non_empty_indices:
                idx = non_empty_indices[0]
                runs[idx].text = translated
                for i, r in enumerate(runs):
                    if i != idx:
                        r.text = ''
            return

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
                run.text = translated[cursor:]
            else:
                portion = round(translated_len * orig_len / total_orig_len)
                end = min(cursor + portion, translated_len)
                # Cố cắt tại khoảng trắng
                if end < translated_len and translated[end] not in ' \n\t,.;:':
                    for offset in range(min(20, translated_len - end)):
                        if translated[end + offset] in ' \n\t':
                            end = end + offset + 1
                            break
                run.text = translated[cursor:end]
                cursor = end
