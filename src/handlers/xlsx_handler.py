"""
Handler cho file Excel (.xlsx).

Chiến lược giữ nguyên layout:
- Đọc từng cell, chỉ dịch cell có chứa text (không dịch số, công thức, date).
- Giữ nguyên format ô (font, color, border, alignment) bằng openpyxl.
- Bảo toàn merged cells, sheet names, comments.
- KHÔNG dịch cell chứa formula (bắt đầu bằng '=').
"""
from typing import Callable, Optional
from openpyxl import load_workbook
from openpyxl.cell.cell import Cell


class XlsxHandler:
    """Xử lý dịch file .xlsx giữ nguyên cấu trúc bảng tính."""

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
        """Dịch file xlsx và lưu vào output_path."""
        # keep_vba=True để giữ macro, data_only=False để giữ formulas
        wb = load_workbook(input_path, keep_vba=input_path.endswith('.xlsm'))

        # Đếm tổng số cell cần dịch để báo progress
        cells_to_translate = []
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    if self._should_translate(cell):
                        cells_to_translate.append(cell)

        total = len(cells_to_translate)
        for i, cell in enumerate(cells_to_translate):
            self._translate_cell(cell)
            if progress_callback:
                progress_callback(i + 1, total)

        wb.save(output_path)

    def _should_translate(self, cell: Cell) -> bool:
        """Quyết định xem có nên dịch cell này không."""
        if cell.value is None:
            return False
        # Không dịch formula
        if isinstance(cell.value, str) and cell.value.startswith('='):
            return False
        # Chỉ dịch string
        if not isinstance(cell.value, str):
            return False
        # Bỏ qua string toàn số/khoảng trắng
        if not cell.value.strip():
            return False
        # Bỏ qua nếu chỉ là số ở dạng string
        try:
            float(cell.value.replace(',', '').replace('.', '').strip())
            return False
        except ValueError:
            pass
        # Phải có ít nhất 1 ký tự chữ
        if not any(c.isalpha() for c in cell.value):
            return False
        return True

    def _translate_cell(self, cell: Cell):
        """Dịch giá trị trong cell, giữ nguyên format."""
        try:
            translated = self.translator.translate_text(
                cell.value,
                self.source_lang,
                self.target_lang,
                self.tone,
                self.preserve_terms,
            )
            cell.value = translated
        except Exception:
            # Lỗi thì giữ nguyên giá trị gốc
            pass
