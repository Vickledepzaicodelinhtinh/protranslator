"""
Handler cho text thường (.txt) và Markdown (.md).

Chiến lược:
- Text thuần: dịch trực tiếp, giữ nguyên dòng/khoảng trắng nhờ prompt.
- Markdown: prompt đã có instruction giữ nguyên markup -> dịch trực tiếp OK.
- Văn bản dài: chia chunk theo paragraph để tránh quá tokens.
"""
from typing import Callable, Optional


class TextHandler:
    """Xử lý dịch file text/markdown."""

    def __init__(self, translator, source_lang, target_lang,
                 tone='business', preserve_terms=None,
                 max_chunk_size=3000):
        self.translator = translator
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.tone = tone
        self.preserve_terms = preserve_terms or []
        self.max_chunk_size = max_chunk_size

    def translate(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ):
        """Đọc file, dịch và ghi ra output_path."""
        # Đọc với encoding utf-8, fallback sang utf-8-sig nếu BOM
        text = self._read_text(input_path)

        translated = self.translator.translate_long_text(
            text,
            self.source_lang,
            self.target_lang,
            self.tone,
            self.preserve_terms,
            self.max_chunk_size,
            progress_callback,
        )

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(translated)

    def _read_text(self, path: str) -> str:
        """Đọc text với fallback nhiều encoding."""
        encodings = ['utf-8', 'utf-8-sig', 'utf-16', 'cp1252', 'latin-1']
        last_err = None
        for enc in encodings:
            try:
                with open(path, 'r', encoding=enc) as f:
                    return f.read()
            except UnicodeDecodeError as e:
                last_err = e
                continue
        raise RuntimeError(f"Không đọc được file với encoding nào: {last_err}")

    def translate_string(
        self,
        text: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> str:
        """Dịch trực tiếp một string (cho chế độ dán văn bản)."""
        return self.translator.translate_long_text(
            text,
            self.source_lang,
            self.target_lang,
            self.tone,
            self.preserve_terms,
            self.max_chunk_size,
            progress_callback,
        )
