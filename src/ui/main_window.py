"""
Cửa sổ chính của ứng dụng dịch thuật.

Layout: sidebar bên trái (chuyển trang) + content bên phải (3 trang chính)
1. Dịch văn bản (paste text)
2. Dịch file
3. Cài đặt (API key, model, terms)
"""
import os
from pathlib import Path

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QFont, QPixmap, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QPlainTextEdit, QLineEdit, QFrame, QStackedWidget,
    QFileDialog, QMessageBox, QProgressBar, QStatusBar, QGroupBox,
    QCheckBox, QRadioButton, QButtonGroup, QApplication, QSpacerItem,
    QSizePolicy, QListWidget, QListWidgetItem,
)

from ..core.config import (
    SUPPORTED_LANGUAGES, AVAILABLE_MODELS, load_config, save_config,
    reset_config, get_config_path, IS_PORTABLE,
)
from ..core.translator import TranslationEngine
from ..handlers import is_supported, get_output_extension
from .worker import TranslationWorker
from .styles import APP_QSS


class DropZone(QFrame):
    """Khu vực drop file với hỗ trợ kéo thả."""
    def __init__(self, parent=None, on_file_dropped=None):
        super().__init__(parent)
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(180)
        self.on_file_dropped = on_file_dropped

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_label = QLabel("📄")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("font-size: 48pt; color: #94a3b8;")

        self.text_label = QLabel("Kéo thả file vào đây\nhoặc nhấn nút bên dưới để chọn")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setStyleSheet("color: #64748b; font-size: 11pt;")

        hint_label = QLabel("Hỗ trợ: .docx, .xlsx, .pptx, .pdf, .txt, .md")
        hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint_label.setStyleSheet("color: #94a3b8; font-size: 9pt;")

        layout.addWidget(icon_label)
        layout.addWidget(self.text_label)
        layout.addWidget(hint_label)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setProperty("dragOver", True)
            self.style().polish(self)

    def dragLeaveEvent(self, event):
        self.setProperty("dragOver", False)
        self.style().polish(self)

    def dropEvent(self, event: QDropEvent):
        self.setProperty("dragOver", False)
        self.style().polish(self)
        urls = event.mimeData().urls()
        if urls and self.on_file_dropped:
            file_path = urls[0].toLocalFile()
            self.on_file_dropped(file_path)


class MainWindow(QMainWindow):
    """Cửa sổ chính."""

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.worker = None
        self.current_input_file = None

        self.setWindowTitle("ProTranslator – Dịch thuật chuyên nghiệp")
        self.setMinimumSize(1100, 720)
        self.setStyleSheet(APP_QSS)

        self._build_ui()
        self._load_config_into_ui()

    # =========================================================================
    # UI BUILDING
    # =========================================================================
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        self.sidebar = self._build_sidebar()
        layout.addWidget(self.sidebar)

        # Content area
        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_text_page())
        self.stack.addWidget(self._build_file_page())
        self.stack.addWidget(self._build_settings_page())
        layout.addWidget(self.stack, 1)

        # Status bar
        status_bar = QStatusBar()
        status_bar.showMessage("Sẵn sàng")
        self.setStatusBar(status_bar)

    def _build_sidebar(self) -> QWidget:
        widget = QWidget()
        widget.setObjectName("sidebar")
        widget.setFixedWidth(220)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(2)

        # Logo / brand
        brand = QLabel("ProTranslator")
        brand.setStyleSheet(
            "color: white; font-size: 16pt; font-weight: 700;"
            "padding: 12px 20px 4px 20px;"
        )
        sub_text = "Dịch thuật doanh nghiệp"
        if IS_PORTABLE:
            sub_text += "  ·  💼 Portable"
        sub = QLabel(sub_text)
        sub.setStyleSheet("color: #94a3b8; font-size: 9pt; padding: 0 20px 16px 20px;")
        layout.addWidget(brand)
        layout.addWidget(sub)

        # Navigation
        nav_label = QLabel("ĐIỀU HƯỚNG")
        nav_label.setObjectName("sidebarLabel")
        layout.addWidget(nav_label)

        self.nav_buttons = []
        nav_items = [
            ("📝  Dịch văn bản", 0),
            ("📁  Dịch file", 1),
            ("⚙️  Cài đặt", 2),
        ]
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        for text, idx in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("sidebarButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, i=idx: self.stack.setCurrentIndex(i))
            self.nav_group.addButton(btn, idx)
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        self.nav_buttons[0].setChecked(True)

        layout.addStretch()

        # Footer info
        footer = QLabel("v1.0.0\n© 2026 ProTranslator")
        footer.setStyleSheet("color: #64748b; font-size: 8pt; padding: 12px 20px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

        return widget

    # ---------- PAGE 1: TEXT TRANSLATION ----------
    def _build_text_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Header
        title = QLabel("Dịch văn bản")
        title.setObjectName("title")
        subtitle = QLabel(
            "Dán văn bản cần dịch vào ô bên trái, kết quả hiển thị bên phải."
        )
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Language selector row
        lang_row = self._build_language_row(prefix='text_')
        layout.addLayout(lang_row)

        # Two text areas
        text_row = QHBoxLayout()
        text_row.setSpacing(12)

        source_card = QFrame()
        source_card.setObjectName("card")
        source_layout = QVBoxLayout(source_card)
        source_layout.setContentsMargins(12, 8, 12, 12)
        source_label = QLabel("Văn bản nguồn")
        source_label.setObjectName("sectionLabel")
        self.source_text = QPlainTextEdit()
        self.source_text.setPlaceholderText("Dán văn bản cần dịch vào đây...")
        self.source_text.setMinimumHeight(280)
        source_layout.addWidget(source_label)
        source_layout.addWidget(self.source_text)
        text_row.addWidget(source_card, 1)

        target_card = QFrame()
        target_card.setObjectName("card")
        target_layout = QVBoxLayout(target_card)
        target_layout.setContentsMargins(12, 8, 12, 12)
        target_label = QLabel("Bản dịch")
        target_label.setObjectName("sectionLabel")
        self.target_text = QPlainTextEdit()
        self.target_text.setReadOnly(True)
        self.target_text.setPlaceholderText("Kết quả dịch sẽ hiển thị ở đây...")
        target_layout.addWidget(target_label)
        target_layout.addWidget(self.target_text)
        text_row.addWidget(target_card, 1)

        layout.addLayout(text_row, 1)

        # Action row
        action_row = QHBoxLayout()
        self.text_progress = QProgressBar()
        self.text_progress.setVisible(False)

        copy_btn = QPushButton("📋 Sao chép")
        copy_btn.clicked.connect(self._copy_translated_text)

        clear_btn = QPushButton("🗑️ Xóa")
        clear_btn.clicked.connect(self._clear_text)

        self.text_translate_btn = QPushButton("Dịch ngay")
        self.text_translate_btn.setObjectName("primaryButton")
        self.text_translate_btn.clicked.connect(self._on_translate_text)

        action_row.addWidget(self.text_progress, 1)
        action_row.addWidget(copy_btn)
        action_row.addWidget(clear_btn)
        action_row.addWidget(self.text_translate_btn)

        layout.addLayout(action_row)

        return page

    # ---------- PAGE 2: FILE TRANSLATION ----------
    def _build_file_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        title = QLabel("Dịch file")
        title.setObjectName("title")
        subtitle = QLabel(
            "Tải lên file Word, Excel, PowerPoint, PDF, hoặc text. "
            "Layout sẽ được giữ nguyên."
        )
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Language row
        lang_row = self._build_language_row(prefix='file_')
        layout.addLayout(lang_row)

        # Drop zone
        self.drop_zone = DropZone(on_file_dropped=self._on_file_selected)
        layout.addWidget(self.drop_zone)

        # File info card (hiện sau khi chọn file)
        self.file_info_card = QFrame()
        self.file_info_card.setObjectName("card")
        self.file_info_card.setVisible(False)
        info_layout = QVBoxLayout(self.file_info_card)
        info_layout.setContentsMargins(16, 12, 16, 12)

        self.file_info_label = QLabel("")
        self.file_info_label.setStyleSheet("font-weight: 600; color: #1e293b;")
        info_layout.addWidget(self.file_info_label)

        # PDF mode (chỉ hiện khi là PDF)
        self.pdf_mode_group = QGroupBox("Chế độ output cho PDF")
        pdf_layout = QHBoxLayout(self.pdf_mode_group)
        self.pdf_to_docx = QRadioButton("Xuất ra Word (.docx) – khuyến nghị")
        self.pdf_to_pdf = QRadioButton("Xuất ra PDF (giữ layout gần đúng)")
        self.pdf_to_docx.setChecked(True)
        pdf_layout.addWidget(self.pdf_to_docx)
        pdf_layout.addWidget(self.pdf_to_pdf)
        pdf_layout.addStretch()
        self.pdf_mode_group.setVisible(False)
        info_layout.addWidget(self.pdf_mode_group)

        layout.addWidget(self.file_info_card)

        # Buttons row
        button_row = QHBoxLayout()
        select_btn = QPushButton("📂 Chọn file")
        select_btn.clicked.connect(self._browse_file)

        button_row.addWidget(select_btn)
        button_row.addStretch()

        self.file_progress = QProgressBar()
        self.file_progress.setVisible(False)
        button_row.addWidget(self.file_progress, 2)

        self.file_translate_btn = QPushButton("Bắt đầu dịch")
        self.file_translate_btn.setObjectName("primaryButton")
        self.file_translate_btn.setEnabled(False)
        self.file_translate_btn.clicked.connect(self._on_translate_file)
        button_row.addWidget(self.file_translate_btn)

        layout.addLayout(button_row)
        layout.addStretch()

        return page

    # ---------- PAGE 3: SETTINGS ----------
    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        title = QLabel("Cài đặt")
        title.setObjectName("title")
        subtitle = QLabel("Cấu hình API và tùy chọn dịch.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # API Key group
        api_group = QGroupBox("API Anthropic Claude")
        api_layout = QVBoxLayout(api_group)

        api_label = QLabel(
            "API key được lưu cục bộ, không gửi đi đâu khác. "
            "Lấy key tại: console.anthropic.com"
        )
        api_label.setStyleSheet("color: #64748b; font-size: 9pt;")
        api_label.setWordWrap(True)
        api_layout.addWidget(api_label)

        api_row = QHBoxLayout()
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setPlaceholderText("sk-ant-...")

        self.show_key_btn = QPushButton("👁")
        self.show_key_btn.setFixedWidth(40)
        self.show_key_btn.setCheckable(True)
        self.show_key_btn.clicked.connect(self._toggle_api_visibility)

        api_row.addWidget(self.api_key_input, 1)
        api_row.addWidget(self.show_key_btn)
        api_layout.addLayout(api_row)

        # Model selector
        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        for model_id, model_name in AVAILABLE_MODELS.items():
            self.model_combo.addItem(model_name, model_id)
        model_row.addWidget(self.model_combo, 1)
        api_layout.addLayout(model_row)

        # Test connection button
        test_row = QHBoxLayout()
        self.test_btn = QPushButton("Kiểm tra kết nối")
        self.test_btn.clicked.connect(self._test_api_connection)
        self.test_status = QLabel("")
        test_row.addWidget(self.test_btn)
        test_row.addWidget(self.test_status, 1)
        api_layout.addLayout(test_row)

        layout.addWidget(api_group)

        # Translation settings group
        trans_group = QGroupBox("Tùy chọn dịch")
        trans_layout = QVBoxLayout(trans_group)

        # Tone
        tone_row = QHBoxLayout()
        tone_row.addWidget(QLabel("Văn phong:"))
        self.tone_combo = QComboBox()
        self.tone_combo.addItem("Doanh nghiệp (chuyên nghiệp)", "business")
        self.tone_combo.addItem("Thân thiện (tự nhiên)", "casual")
        self.tone_combo.addItem("Kỹ thuật (chính xác thuật ngữ)", "technical")
        self.tone_combo.addItem("Học thuật (trang trọng)", "academic")
        tone_row.addWidget(self.tone_combo, 1)
        trans_layout.addLayout(tone_row)

        # Preserve terms
        terms_label = QLabel(
            "Thuật ngữ giữ nguyên (mỗi dòng một thuật ngữ — VD tên thương hiệu, sản phẩm):"
        )
        terms_label.setStyleSheet("color: #64748b; font-size: 9pt;")
        trans_layout.addWidget(terms_label)
        self.preserve_terms_input = QPlainTextEdit()
        self.preserve_terms_input.setMaximumHeight(100)
        self.preserve_terms_input.setPlaceholderText("ProTranslator\nClaude AI\n...")
        trans_layout.addWidget(self.preserve_terms_input)

        layout.addWidget(trans_group)

        # Storage info group (thông tin nơi lưu config)
        storage_group = QGroupBox("Lưu trữ")
        storage_layout = QVBoxLayout(storage_group)

        mode_text = "💼 Chế độ Portable" if IS_PORTABLE else "📦 Chế độ Cài đặt"
        mode_label = QLabel(f"<b>{mode_text}</b>")
        mode_label.setStyleSheet("color: #1e293b;")
        storage_layout.addWidget(mode_label)

        path_label = QLabel(f"Vị trí config:\n{get_config_path()}")
        path_label.setStyleSheet("color: #64748b; font-size: 9pt;")
        path_label.setWordWrap(True)
        path_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        storage_layout.addWidget(path_label)

        storage_btn_row = QHBoxLayout()
        open_folder_btn = QPushButton("📁 Mở thư mục config")
        open_folder_btn.clicked.connect(self._open_config_folder)
        reset_btn = QPushButton("🗑️ Khôi phục mặc định")
        reset_btn.setObjectName("dangerButton")
        reset_btn.clicked.connect(self._reset_settings)
        storage_btn_row.addWidget(open_folder_btn)
        storage_btn_row.addWidget(reset_btn)
        storage_btn_row.addStretch()
        storage_layout.addLayout(storage_btn_row)

        layout.addWidget(storage_group)

        # Save button
        save_row = QHBoxLayout()
        save_row.addStretch()
        self.save_settings_btn = QPushButton("Lưu cài đặt")
        self.save_settings_btn.setObjectName("primaryButton")
        self.save_settings_btn.clicked.connect(self._save_settings)
        save_row.addWidget(self.save_settings_btn)
        layout.addLayout(save_row)

        layout.addStretch()
        return page

    def _build_language_row(self, prefix='') -> QHBoxLayout:
        """Hàng chọn ngôn ngữ nguồn -> đích, có nút swap ở giữa."""
        row = QHBoxLayout()
        row.setSpacing(8)

        src_label = QLabel("Từ:")
        row.addWidget(src_label)

        src_combo = QComboBox()
        for code, name in SUPPORTED_LANGUAGES.items():
            src_combo.addItem(name, code)
        row.addWidget(src_combo, 1)

        swap_btn = QPushButton("⇄")
        swap_btn.setFixedWidth(40)
        swap_btn.setToolTip("Đổi chiều dịch")
        row.addWidget(swap_btn)

        tgt_label = QLabel("Sang:")
        row.addWidget(tgt_label)

        tgt_combo = QComboBox()
        for code, name in SUPPORTED_LANGUAGES.items():
            tgt_combo.addItem(name, code)
        row.addWidget(tgt_combo, 1)

        # Lưu reference theo prefix để truy cập từ method khác
        setattr(self, f"{prefix}src_combo", src_combo)
        setattr(self, f"{prefix}tgt_combo", tgt_combo)

        def swap():
            si = src_combo.currentIndex()
            ti = tgt_combo.currentIndex()
            src_combo.setCurrentIndex(ti)
            tgt_combo.setCurrentIndex(si)

        swap_btn.clicked.connect(swap)

        return row

    # =========================================================================
    # CONFIG LOAD/SAVE
    # =========================================================================
    def _load_config_into_ui(self):
        # API key
        self.api_key_input.setText(self.config.get('api_key', ''))

        # Model
        model_id = self.config.get('model', 'claude-sonnet-4-6')
        idx = self.model_combo.findData(model_id)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)

        # Tone
        tone = self.config.get('tone', 'business')
        idx = self.tone_combo.findData(tone)
        if idx >= 0:
            self.tone_combo.setCurrentIndex(idx)

        # Preserve terms
        terms = self.config.get('preserve_terms', [])
        self.preserve_terms_input.setPlainText('\n'.join(terms))

        # Languages (apply cho cả 2 page)
        src = self.config.get('source_lang', 'en')
        tgt = self.config.get('target_lang', 'vi')
        for prefix in ('text_', 'file_'):
            src_combo = getattr(self, f"{prefix}src_combo")
            tgt_combo = getattr(self, f"{prefix}tgt_combo")
            i = src_combo.findData(src)
            if i >= 0:
                src_combo.setCurrentIndex(i)
            i = tgt_combo.findData(tgt)
            if i >= 0:
                tgt_combo.setCurrentIndex(i)

    def _save_settings(self):
        self.config['api_key'] = self.api_key_input.text().strip()
        self.config['model'] = self.model_combo.currentData()
        self.config['tone'] = self.tone_combo.currentData()
        terms_raw = self.preserve_terms_input.toPlainText()
        self.config['preserve_terms'] = [
            t.strip() for t in terms_raw.split('\n') if t.strip()
        ]
        save_config(self.config)
        QMessageBox.information(self, "Thành công", "Đã lưu cài đặt.")

    def _open_config_folder(self):
        """Mở thư mục chứa file config trong file explorer."""
        import subprocess, sys
        from pathlib import Path
        folder = str(Path(get_config_path()).parent)
        try:
            if sys.platform == 'win32':
                os.startfile(folder)
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', folder])
            else:
                subprocess.Popen(['xdg-open', folder])
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Không mở được thư mục: {e}")

    def _reset_settings(self):
        """Khôi phục cài đặt về mặc định (xóa file config)."""
        reply = QMessageBox.question(
            self, "Xác nhận",
            "Tất cả cài đặt (bao gồm API key) sẽ bị xóa.\n"
            "Bạn có chắc chắn muốn khôi phục về mặc định?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            reset_config()
            self.config = load_config()
            self._load_config_into_ui()
            QMessageBox.information(
                self, "Hoàn tất",
                "Đã khôi phục cài đặt mặc định. Vui lòng nhập lại API key."
            )

    def _toggle_api_visibility(self):
        if self.show_key_btn.isChecked():
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)

    def _test_api_connection(self):
        api_key = self.api_key_input.text().strip()
        if not api_key:
            self.test_status.setText("⚠️ Vui lòng nhập API key")
            self.test_status.setStyleSheet("color: #dc2626;")
            return

        self.test_btn.setEnabled(False)
        self.test_status.setText("Đang kiểm tra...")
        self.test_status.setStyleSheet("color: #64748b;")
        QApplication.processEvents()

        try:
            engine = TranslationEngine(api_key, self.model_combo.currentData())
            ok, msg = engine.test_connection()
            if ok:
                self.test_status.setText(f"✓ {msg}")
                self.test_status.setStyleSheet("color: #16a34a;")
            else:
                self.test_status.setText(f"✗ {msg}")
                self.test_status.setStyleSheet("color: #dc2626;")
        except Exception as e:
            self.test_status.setText(f"✗ {str(e)}")
            self.test_status.setStyleSheet("color: #dc2626;")
        finally:
            self.test_btn.setEnabled(True)

    # =========================================================================
    # TEXT TRANSLATION
    # =========================================================================
    def _on_translate_text(self):
        text = self.source_text.toPlainText()
        if not text.strip():
            QMessageBox.warning(self, "Thiếu nội dung",
                                "Vui lòng dán văn bản cần dịch.")
            return

        api_key = self.config.get('api_key', '').strip()
        if not api_key:
            QMessageBox.warning(
                self, "Chưa có API key",
                "Vui lòng cấu hình API key trong tab Cài đặt."
            )
            self.stack.setCurrentIndex(2)
            self.nav_buttons[2].setChecked(True)
            return

        src = self.text_src_combo.currentData()
        tgt = self.text_tgt_combo.currentData()

        # Lưu lang preference
        self.config['source_lang'] = src
        self.config['target_lang'] = tgt
        save_config(self.config)

        self.text_translate_btn.setEnabled(False)
        self.text_progress.setVisible(True)
        self.text_progress.setRange(0, 0)  # indeterminate ban đầu
        self.statusBar().showMessage("Đang dịch văn bản...")

        self.worker = TranslationWorker(
            mode='text',
            text=text,
            api_key=api_key,
            model=self.config.get('model', 'claude-sonnet-4-6'),
            source_lang=src,
            target_lang=tgt,
            tone=self.config.get('tone', 'business'),
            preserve_terms=self.config.get('preserve_terms', []),
            max_chunk_size=self.config.get('max_chunk_size', 3000),
        )
        self.worker.progress.connect(self._on_text_progress)
        self.worker.finished_ok.connect(self._on_text_done)
        self.worker.error.connect(self._on_text_error)
        self.worker.start()

    def _on_text_progress(self, current, total):
        self.text_progress.setRange(0, total)
        self.text_progress.setValue(current)
        self.statusBar().showMessage(f"Đang dịch... {current}/{total} đoạn")

    def _on_text_done(self, translated):
        self.target_text.setPlainText(translated)
        self.text_progress.setVisible(False)
        self.text_translate_btn.setEnabled(True)
        self.statusBar().showMessage("Dịch hoàn tất ✓")

    def _on_text_error(self, msg):
        self.text_progress.setVisible(False)
        self.text_translate_btn.setEnabled(True)
        self.statusBar().showMessage("Lỗi dịch")
        QMessageBox.critical(self, "Lỗi dịch", msg)

    def _copy_translated_text(self):
        text = self.target_text.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.statusBar().showMessage("Đã sao chép vào clipboard", 3000)

    def _clear_text(self):
        self.source_text.clear()
        self.target_text.clear()

    # =========================================================================
    # FILE TRANSLATION
    # =========================================================================
    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn file cần dịch", "",
            "Tất cả file hỗ trợ (*.docx *.xlsx *.xlsm *.pptx *.pdf *.txt *.md);;"
            "Word (*.docx);;Excel (*.xlsx *.xlsm);;PowerPoint (*.pptx);;"
            "PDF (*.pdf);;Text (*.txt *.md);;Tất cả file (*.*)"
        )
        if file_path:
            self._on_file_selected(file_path)

    def _on_file_selected(self, file_path):
        if not is_supported(file_path):
            QMessageBox.warning(
                self, "Không hỗ trợ",
                f"Định dạng file '{Path(file_path).suffix}' không được hỗ trợ."
            )
            return

        self.current_input_file = file_path
        path_obj = Path(file_path)
        size_kb = path_obj.stat().st_size / 1024
        if size_kb > 1024:
            size_str = f"{size_kb / 1024:.1f} MB"
        else:
            size_str = f"{size_kb:.0f} KB"

        self.file_info_label.setText(
            f"📄  {path_obj.name}\n"
            f"     {size_str} · {path_obj.suffix.upper()}"
        )
        self.file_info_card.setVisible(True)
        self.file_translate_btn.setEnabled(True)

        # Hiện PDF mode group nếu là PDF
        is_pdf = file_path.lower().endswith('.pdf')
        self.pdf_mode_group.setVisible(is_pdf)

        self.drop_zone.text_label.setText(f"Đã chọn: {path_obj.name}")

    def _on_translate_file(self):
        if not self.current_input_file:
            return

        api_key = self.config.get('api_key', '').strip()
        if not api_key:
            QMessageBox.warning(
                self, "Chưa có API key",
                "Vui lòng cấu hình API key trong tab Cài đặt."
            )
            self.stack.setCurrentIndex(2)
            self.nav_buttons[2].setChecked(True)
            return

        # Tạo đường dẫn output gợi ý
        input_path = Path(self.current_input_file)
        pdf_mode = 'docx' if self.pdf_to_docx.isChecked() else 'pdf'
        out_ext = get_output_extension(str(input_path), pdf_mode)
        suggested_name = f"{input_path.stem}_translated{out_ext}"
        suggested_path = str(input_path.parent / suggested_name)

        ext_filter_map = {
            '.docx': "Word (*.docx)",
            '.xlsx': "Excel (*.xlsx)",
            '.xlsm': "Excel Macro (*.xlsm)",
            '.pptx': "PowerPoint (*.pptx)",
            '.pdf': "PDF (*.pdf)",
            '.txt': "Text (*.txt)",
            '.md': "Markdown (*.md)",
        }

        output_path, _ = QFileDialog.getSaveFileName(
            self, "Lưu file dịch", suggested_path,
            ext_filter_map.get(out_ext, "Tất cả file (*.*)")
        )
        if not output_path:
            return

        src = self.file_src_combo.currentData()
        tgt = self.file_tgt_combo.currentData()
        self.config['source_lang'] = src
        self.config['target_lang'] = tgt
        save_config(self.config)

        self.file_translate_btn.setEnabled(False)
        self.file_progress.setVisible(True)
        self.file_progress.setRange(0, 0)
        self.statusBar().showMessage("Đang dịch file...")

        self.worker = TranslationWorker(
            mode='file',
            input_path=self.current_input_file,
            output_path=output_path,
            api_key=api_key,
            model=self.config.get('model', 'claude-sonnet-4-6'),
            source_lang=src,
            target_lang=tgt,
            tone=self.config.get('tone', 'business'),
            preserve_terms=self.config.get('preserve_terms', []),
            pdf_output_mode=pdf_mode,
        )
        self.worker.progress.connect(self._on_file_progress)
        self.worker.finished_ok.connect(self._on_file_done)
        self.worker.error.connect(self._on_file_error)
        self.worker.start()

    def _on_file_progress(self, current, total):
        self.file_progress.setRange(0, total)
        self.file_progress.setValue(current)
        self.statusBar().showMessage(f"Đang dịch... {current}/{total}")

    def _on_file_done(self, output_path):
        self.file_progress.setVisible(False)
        self.file_translate_btn.setEnabled(True)
        self.statusBar().showMessage(f"✓ Đã lưu: {output_path}")
        reply = QMessageBox.information(
            self, "Hoàn tất",
            f"File đã được dịch và lưu tại:\n{output_path}\n\n"
            "Bạn có muốn mở thư mục chứa file không?",
            QMessageBox.StandardButton.Open | QMessageBox.StandardButton.Close,
        )
        if reply == QMessageBox.StandardButton.Open:
            # Mở Explorer trên Windows, Finder trên Mac, file manager trên Linux
            import subprocess, sys
            folder = str(Path(output_path).parent)
            if sys.platform == 'win32':
                subprocess.Popen(f'explorer /select,"{output_path}"')
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', folder])
            else:
                subprocess.Popen(['xdg-open', folder])

    def _on_file_error(self, msg):
        self.file_progress.setVisible(False)
        self.file_translate_btn.setEnabled(True)
        self.statusBar().showMessage("Lỗi dịch file")
        QMessageBox.critical(self, "Lỗi", msg)

    # =========================================================================
    # WINDOW EVENTS
    # =========================================================================
    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self, "Đang dịch",
                "Có tác vụ dịch đang chạy. Bạn có muốn thoát không?",
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.worker.cancel()
            self.worker.wait(2000)
        event.accept()
