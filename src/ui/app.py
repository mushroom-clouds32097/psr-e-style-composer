"""Application launcher for the PySide6 PSR-E SFF1 Style Composer."""

from __future__ import annotations

from pathlib import Path
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .main_window import MainWindow
from .theme import DARK_STYLESHEET


def _app_icon_path() -> Path | None:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent.parent
    for rel in ("assets/app_icon.ico", "assets/app_icon.png"):
        candidate = base / rel
        if candidate.exists():
            return candidate
    return None


def launch_app(argv: list[str] | None = None) -> int:
    app = QApplication(argv if argv is not None else sys.argv)
    app.setApplicationName("Yamaha PSR-E SFF1 Style Composer")
    app.setStyleSheet(DARK_STYLESHEET)
    icon_path = _app_icon_path()
    if icon_path is not None:
        app.setWindowIcon(QIcon(str(icon_path)))
    window = MainWindow()
    if icon_path is not None:
        window.setWindowIcon(QIcon(str(icon_path)))
    window.show()
    return app.exec()
