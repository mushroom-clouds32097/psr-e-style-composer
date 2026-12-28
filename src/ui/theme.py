"""Dark studio theme stylesheet and channel colors for the Composer GUI."""

from __future__ import annotations

CHANNEL_COLORS: dict[int, str] = {
    8: "#e89f3c",   # Ch 9 Sub Rhythm (amber)
    9: "#f0883e",   # Ch 10 Main Drum (orange)
    10: "#58a6ff",  # Ch 11 Bass (sky blue)
    11: "#3fb950",  # Ch 12 Chord 1 (emerald)
    12: "#56d4dd",  # Ch 13 Chord 2 (teal)
    13: "#bc8cff",  # Ch 14 Pad (lavender)
    14: "#f778ba",  # Ch 15 Phrase 1 (rose)
    15: "#d29922",  # Ch 16 Phrase 2 (gold)
}

DARK_STYLESHEET = """
QMainWindow, QDialog, QWidget {
    background-color: #181a1f;
    color: #e6e9ef;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #131519;
    color: #e6e9ef;
    border-bottom: 1px solid #2b303a;
}
QMenuBar::item:selected, QMenu::item:selected {
    background-color: #2f3b52;
}
QMenu {
    background-color: #20232a;
    border: 1px solid #303642;
}
QToolBar {
    background-color: #1e2128;
    border-bottom: 1px solid #2d323d;
    spacing: 6px;
    padding: 4px 8px;
}
QFrame#panel, QGroupBox {
    background-color: #20232a;
    border: 1px solid #2f3542;
    border-radius: 6px;
}
QGroupBox {
    margin-top: 10px;
    padding-top: 10px;
    font-weight: 600;
    color: #a9b3c4;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QPushButton {
    background-color: #2a2f3a;
    color: #e6e9ef;
    border: 1px solid #3a4150;
    border-radius: 4px;
    padding: 4px 10px;
}
QPushButton:hover {
    background-color: #343b49;
    border-color: #4d586c;
}
QPushButton:pressed {
    background-color: #232833;
}
QPushButton:checked {
    background-color: #1f6feb;
    border-color: #58a6ff;
    color: #ffffff;
    font-weight: 600;
}
QPushButton#playBtn:checked {
    background-color: #2ea043;
    border-color: #3fb950;
    color: #ffffff;
}
QPushButton#exportBtn {
    background-color: #238636;
    border-color: #3fb950;
    color: #ffffff;
    font-weight: 600;
}
QPushButton#exportBtn:hover {
    background-color: #2ea043;
}
QPushButton#randomBtn {
    background-color: #6e40c9;
    border-color: #a371f7;
    color: #ffffff;
    font-weight: 600;
}
QPushButton#randomBtn:hover {
    background-color: #8957e5;
}
QPushButton#muteBtn:checked {
    background-color: #b62324;
    border-color: #f85149;
}
QPushButton#soloBtn:checked {
    background-color: #9e6a03;
    border-color: #e3b341;
}
QPushButton#chordBtn:checked {
    background-color: #8957e5;
    border-color: #bc8cff;
}
QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit, QTextEdit {
    background-color: #15171c;
    color: #e6e9ef;
    border: 1px solid #353b48;
    border-radius: 4px;
    padding: 3px 6px;
}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {
    border-color: #58a6ff;
}
QSlider::groove:horizontal {
    height: 4px;
    background: #303642;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #58a6ff;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
QScrollBar:horizontal, QScrollBar:vertical {
    background: #181a1f;
    border: none;
}
QScrollBar::handle:horizontal, QScrollBar::handle:vertical {
    background: #353b48;
    border-radius: 4px;
    min-width: 24px;
    min-height: 24px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QTabWidget::pane {
    border: 1px solid #2f3542;
    border-radius: 4px;
    background: #20232a;
}
QTabBar::tab {
    background: #1a1d24;
    color: #9aa4b6;
    border: 1px solid #2f3542;
    padding: 5px 12px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}
QTabBar::tab:selected {
    background: #20232a;
    color: #e6e9ef;
    border-bottom-color: #20232a;
    font-weight: 600;
}
QStatusBar {
    background-color: #131519;
    color: #9aa4b6;
    border-top: 1px solid #2b303a;
}
"""
