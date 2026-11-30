#!/usr/bin/env python3
"""Entry point for Tree Traversal Lab — Class 12 CS Interactive Desktop Game."""

from __future__ import annotations

import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.app import TreeTraversalWindow
from src.resources import asset_path


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("Tree Traversal Lab")
    app.setWindowIcon(QIcon(asset_path("icons", "app_icon.png")))
    win = TreeTraversalWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
