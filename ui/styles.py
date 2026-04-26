DARK_THEME_QSS = """
QWidget {
    font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
    color: #ececf1;
    outline: none;
}

QMainWindow, QDialog, QFrame#MainWindow {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0f0f11,
        stop:1 #1a1a1e);
    border: 1px solid #2a2a2e;
    border-radius: 16px;
}

/* Custom Title Bar */
#TitleBar {
    background: transparent;
    min-height: 40px;
    max-height: 40px;
}
#TitleBar QLabel {
    color: #ffffff;
    font-size: 14px;
    font-weight: 600;
}
#TitleBar QPushButton {
    background: transparent;
    border: none;
    color: #888888;
    font-size: 16px;
    min-width: 36px;
    max-width: 36px;
    min-height: 36px;
    max-height: 36px;
    border-radius: 8px;
}
#TitleBar QPushButton:hover {
    background: #2a2a2e;
    color: #ffffff;
}
#TitleBar QPushButton#CloseBtn:hover {
    background: #e81123;
    color: #ffffff;
}

/* Text Area */
QTextEdit, QPlainTextEdit {
    background: #141416;
    border: 1px solid #2a2a2e;
    border-radius: 12px;
    padding: 12px;
    font-size: 14px;
    line-height: 1.5;
    color: #d1d5db;
    selection-background-color: #3b82f6;
    selection-color: #ffffff;
}
QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3b82f6;
}

/* Buttons */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #3b82f6,
        stop:1 #2563eb);
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 600;
    color: #ffffff;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #60a5fa,
        stop:1 #3b82f6);
}
QPushButton:pressed {
    background: #1d4ed8;
}
QPushButton:disabled {
    background: #2a2a2e;
    color: #666666;
}
QPushButton#DangerBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #ef4444,
        stop:1 #dc2626);
}
QPushButton#DangerBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #f87171,
        stop:1 #ef4444);
}
QPushButton#SecondaryBtn {
    background: #2a2a2e;
    color: #ececf1;
}
QPushButton#SecondaryBtn:hover {
    background: #3a3a3e;
}

/* SpinBox */
QDoubleSpinBox, QSpinBox {
    background: #141416;
    border: 1px solid #2a2a2e;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
    min-height: 24px;
}
QDoubleSpinBox:focus, QSpinBox:focus {
    border: 1px solid #3b82f6;
}
QDoubleSpinBox::up-button, QSpinBox::up-button,
QDoubleSpinBox::down-button, QSpinBox::down-button {
    background: transparent;
    border: none;
    width: 20px;
}

/* Slider */
QSlider::groove:horizontal {
    height: 4px;
    background: #2a2a2e;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #3b82f6;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #ffffff;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::handle:horizontal:hover {
    background: #dbeafe;
}

/* Labels */
QLabel#SectionLabel {
    color: #9ca3af;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QLabel#ValueLabel {
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    min-width: 40px;
}
QLabel#StatusLabel {
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 6px;
}
QLabel#StatusLabel[status="idle"] {
    color: #9ca3af;
    background: #2a2a2e;
}
QLabel#StatusLabel[status="counting"] {
    color: #fbbf24;
    background: rgba(251, 191, 36, 0.15);
}
QLabel#StatusLabel[status="typing"] {
    color: #34d399;
    background: rgba(52, 211, 153, 0.15);
}
QLabel#StatusLabel[status="paused"] {
    color: #f87171;
    background: rgba(248, 113, 113, 0.15);
}

/* Progress Bar */
QProgressBar {
    background: #2a2a2e;
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    font-size: 10px;
    color: transparent;
}
QProgressBar::chunk {
    background: #3b82f6;
    border-radius: 4px;
}

/* ScrollBar */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #3a3a3e;
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #4a4a4e;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


def apply_theme(app):
    app.setStyleSheet(DARK_THEME_QSS)
