"""
Worker thread cho dịch thuật - chạy trong background để không freeze UI.
Dùng QThread để có thể emit signal về progress, kết quả, lỗi.
"""
from PyQt6.QtCore import QThread, pyqtSignal

from ..core.translator import TranslationEngine
from ..handlers import get_handler


class TranslationWorker(QThread):
    """Worker chạy task dịch trong background thread."""

    progress = pyqtSignal(int, int)  # current, total
    finished_ok = pyqtSignal(str)  # output_path hoặc translated_text
    error = pyqtSignal(str)
    status = pyqtSignal(str)  # message hiện trạng thái

    def __init__(self, mode, **kwargs):
        """
        mode: 'file' hoặc 'text'
        kwargs phụ thuộc mode:
            file: input_path, output_path, api_key, model, source_lang,
                  target_lang, tone, preserve_terms, pdf_output_mode
            text: text, api_key, model, source_lang, target_lang, tone,
                  preserve_terms, max_chunk_size
        """
        super().__init__()
        self.mode = mode
        self.params = kwargs
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        try:
            translator = TranslationEngine(
                api_key=self.params['api_key'],
                model=self.params.get('model', 'claude-sonnet-4-6'),
            )

            self.status.emit("Đang dịch...")

            def progress_cb(current, total):
                if self._cancelled:
                    raise InterruptedError("Đã hủy bởi người dùng")
                self.progress.emit(current, total)

            if self.mode == 'file':
                self._run_file_mode(translator, progress_cb)
            else:
                self._run_text_mode(translator, progress_cb)

        except InterruptedError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"{type(e).__name__}: {str(e)}")

    def _run_file_mode(self, translator, progress_cb):
        """Dịch file."""
        input_path = self.params['input_path']
        output_path = self.params['output_path']

        # Nếu là PDF, lấy thêm tham số output mode
        extra = {}
        if input_path.lower().endswith('.pdf'):
            extra['output_mode'] = self.params.get('pdf_output_mode', 'docx')

        handler = get_handler(
            file_path=input_path,
            translator=translator,
            source_lang=self.params['source_lang'],
            target_lang=self.params['target_lang'],
            tone=self.params.get('tone', 'business'),
            preserve_terms=self.params.get('preserve_terms', []),
            **extra,
        )

        handler.translate(
            input_path=input_path,
            output_path=output_path,
            progress_callback=progress_cb,
        )

        self.finished_ok.emit(output_path)

    def _run_text_mode(self, translator, progress_cb):
        """Dịch text trực tiếp."""
        translated = translator.translate_long_text(
            text=self.params['text'],
            source_lang=self.params['source_lang'],
            target_lang=self.params['target_lang'],
            tone=self.params.get('tone', 'business'),
            preserve_terms=self.params.get('preserve_terms', []),
            max_chunk_size=self.params.get('max_chunk_size', 3000),
            progress_callback=progress_cb,
        )
        self.finished_ok.emit(translated)
