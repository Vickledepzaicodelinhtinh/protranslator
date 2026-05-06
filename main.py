"""
ProTranslator - Ứng dụng dịch thuật chuyên nghiệp cho Windows.
Entry point chính - chạy file này để khởi động app.

Usage:
    python main.py
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from src.ui.main_window import MainWindow


def main():
    # Bật high-DPI support cho màn hình 4K
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("ProTranslator")
    app.setOrganizationName("ProTranslator")

    # Set default font - Segoe UI là font hệ thống của Windows 10/11
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
