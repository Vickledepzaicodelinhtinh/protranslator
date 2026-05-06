"""Stylesheet QSS cho giao diện - tone hiện đại, chuyên nghiệp."""

# Bảng màu doanh nghiệp - xanh navy + xám trung tính
APP_QSS = """
* {
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 10pt;
}

QMainWindow, QDialog {
    background-color: #f5f7fa;
}

QWidget#sidebar {
    background-color: #1e293b;
    color: #e2e8f0;
}

QLabel {
    color: #1e293b;
    background-color: transparent;
}

QLabel#title {
    font-size: 22pt;
    font-weight: 700;
    color: #0f172a;
    padding: 4px 0;
}

QLabel#subtitle {
    font-size: 10pt;
    color: #64748b;
    padding-bottom: 8px;
}

QLabel#sectionLabel {
    font-size: 9pt;
    font-weight: 600;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding-top: 6px;
}

QLabel#sidebarLabel {
    color: #94a3b8;
    font-size: 9pt;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 12px 16px 4px 16px;
}

QPushButton {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 16px;
    color: #1e293b;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #f1f5f9;
    border-color: #94a3b8;
}

QPushButton:pressed {
    background-color: #e2e8f0;
}

QPushButton#primaryButton {
    background-color: #2563eb;
    color: white;
    border: none;
    font-weight: 600;
    padding: 10px 20px;
}

QPushButton#primaryButton:hover {
    background-color: #1d4ed8;
}

QPushButton#primaryButton:pressed {
    background-color: #1e40af;
}

QPushButton#primaryButton:disabled {
    background-color: #94a3b8;
    color: #e2e8f0;
}

QPushButton#dangerButton {
    background-color: #dc2626;
    color: white;
    border: none;
}

QPushButton#dangerButton:hover {
    background-color: #b91c1c;
}

QPushButton#sidebarButton {
    background-color: transparent;
    color: #cbd5e1;
    border: none;
    border-radius: 0;
    padding: 12px 20px;
    text-align: left;
    font-weight: 500;
}

QPushButton#sidebarButton:hover {
    background-color: #334155;
    color: white;
}

QPushButton#sidebarButton:checked {
    background-color: #2563eb;
    color: white;
    font-weight: 600;
}

QComboBox, QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox {
    background-color: white;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 10px;
    color: #1e293b;
    selection-background-color: #2563eb;
    selection-color: white;
}

QComboBox:focus, QLineEdit:focus, QTextEdit:focus,
QPlainTextEdit:focus, QSpinBox:focus {
    border-color: #2563eb;
    outline: none;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #64748b;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: white;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px;
    selection-background-color: #2563eb;
    selection-color: white;
}

QProgressBar {
    background-color: #e2e8f0;
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 4px;
}

QFrame#card {
    background-color: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 4px;
}

QFrame#dropZone {
    background-color: #f8fafc;
    border: 2px dashed #cbd5e1;
    border-radius: 12px;
}

QFrame#dropZone[dragOver="true"] {
    background-color: #eff6ff;
    border-color: #2563eb;
}

QStatusBar {
    background-color: #1e293b;
    color: #cbd5e1;
}

QScrollBar:vertical {
    background: #f1f5f9;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 5px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QCheckBox {
    spacing: 8px;
    color: #1e293b;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    background: white;
}

QCheckBox::indicator:checked {
    background: #2563eb;
    border-color: #2563eb;
    image: none;
}

QRadioButton {
    spacing: 8px;
    color: #1e293b;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #cbd5e1;
    border-radius: 9px;
    background: white;
}

QRadioButton::indicator:checked {
    background: #2563eb;
    border-color: #2563eb;
}

QGroupBox {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 14px;
    font-weight: 600;
    color: #475569;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    background: #f5f7fa;
}
"""
