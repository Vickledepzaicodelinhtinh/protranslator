"""Dispatcher để chọn handler phù hợp theo extension file."""
from pathlib import Path

from .docx_handler import DocxHandler
from .xlsx_handler import XlsxHandler
from .pptx_handler import PptxHandler
from .pdf_handler import PdfHandler
from .text_handler import TextHandler

__all__ = [
    'DocxHandler', 'XlsxHandler', 'PptxHandler',
    'PdfHandler', 'TextHandler', 'get_handler', 'get_output_extension',
]

# Mapping extension -> handler class
HANDLER_MAP = {
    '.docx': DocxHandler,
    '.xlsx': XlsxHandler,
    '.xlsm': XlsxHandler,
    '.pptx': PptxHandler,
    '.pdf': PdfHandler,
    '.txt': TextHandler,
    '.md': TextHandler,
    '.markdown': TextHandler,
}


def get_handler(file_path: str, translator, source_lang, target_lang,
                tone='business', preserve_terms=None, **kwargs):
    """Tự động chọn và khởi tạo handler theo extension."""
    ext = Path(file_path).suffix.lower()
    handler_cls = HANDLER_MAP.get(ext)
    if handler_cls is None:
        raise ValueError(
            f"Định dạng file '{ext}' không được hỗ trợ. "
            f"Các định dạng hỗ trợ: {', '.join(HANDLER_MAP.keys())}"
        )
    return handler_cls(
        translator=translator,
        source_lang=source_lang,
        target_lang=target_lang,
        tone=tone,
        preserve_terms=preserve_terms,
        **kwargs,
    )


def get_output_extension(input_path: str, pdf_mode: str = 'docx') -> str:
    """Quyết định extension output. PDF có thể xuất ra docx hoặc pdf."""
    ext = Path(input_path).suffix.lower()
    if ext == '.pdf' and pdf_mode == 'docx':
        return '.docx'
    return ext


def is_supported(file_path: str) -> bool:
    """Kiểm tra file có được hỗ trợ không."""
    return Path(file_path).suffix.lower() in HANDLER_MAP
