from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QSlider, QDoubleSpinBox, QProgressBar, QFrame,
    QSizePolicy
)
from PyQt6.QtCore import Qt, QPoint, pyqtSlot
from PyQt6.QtGui import QMouseEvent, QFont

from core.state import AppStatus


class MainWindow(QFrame):
    def __init__(self, app_state, parent=None):
        super().__init__(parent)
        self.state = app_state
        self._drag_pos = None

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setObjectName("MainWindow")
        self.setFixedSize(520, 720)

        self._setup_ui()
        self._connect_signals()
        self._update_ui_for_status(AppStatus.IDLE)

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Title Bar
        self.title_bar = QWidget()
        self.title_bar.setObjectName("TitleBar")
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(20, 0, 10, 0)
        title_layout.setSpacing(8)

        title_icon = QLabel("◈")
        title_icon.setStyleSheet("color: #3b82f6; font-size: 14px; background: transparent; border: none;")
        title_layout.addWidget(title_icon)

        title_label = QLabel("Auto Typer Pro")
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #ffffff; background: transparent; border: none;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        self.min_btn = QPushButton("−")
        self.min_btn.setObjectName("MinBtn")
        self.min_btn.setFixedSize(32, 32)
        self.min_btn.clicked.connect(self.showMinimized)
        title_layout.addWidget(self.min_btn)

        self.close_btn = QPushButton("✕")
        self.close_btn.setObjectName("CloseBtn")
        self.close_btn.setFixedSize(32, 32)
        self.close_btn.clicked.connect(self.close)
        title_layout.addWidget(self.close_btn)

        main_layout.addWidget(self.title_bar)

        # Content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 24)
        content_layout.setSpacing(20)

        # Text Area
        content_layout.addWidget(self._section_label("输入内容"))
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("在此输入要模拟键入的文本，支持中英文混合...")
        self.text_edit.setMinimumHeight(200)
        content_layout.addWidget(self.text_edit)

        # Countdown
        content_layout.addWidget(self._section_label("倒计时"))
        countdown_row = QHBoxLayout()
        countdown_row.setSpacing(12)
        countdown_row.addWidget(QLabel("等待时间"))
        self.countdown_spin = QDoubleSpinBox()
        self.countdown_spin.setRange(0, 60)
        self.countdown_spin.setDecimals(1)
        self.countdown_spin.setSingleStep(0.5)
        self.countdown_spin.setSuffix(" 秒")
        self.countdown_spin.setValue(self.state.countdown_seconds)
        self.countdown_spin.valueChanged.connect(lambda v: self.state.set_countdown_seconds(v))
        countdown_row.addWidget(self.countdown_spin)
        countdown_row.addStretch()
        content_layout.addLayout(countdown_row)

        # Speed
        content_layout.addWidget(self._section_label("输入速度"))
        speed_row = QHBoxLayout()
        speed_row.setSpacing(10)
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(10, 500)
        self.speed_slider.setValue(self.state.speed_wpm)
        self.speed_slider.valueChanged.connect(self._on_speed_slider_changed)
        speed_row.addWidget(self.speed_slider, stretch=1)
        self.speed_label = QLabel(f"{self.state.speed_wpm} WPM")
        self.speed_label.setObjectName("ValueLabel")
        speed_row.addWidget(self.speed_label)
        content_layout.addLayout(speed_row)

        # Presets
        presets = QHBoxLayout()
        presets.setSpacing(8)
        for label, val in [("慢速", 60), ("正常", 120), ("快速", 240), ("极速", 400)]:
            btn = QPushButton(label)
            btn.setObjectName("SecondaryBtn")
            btn.setFixedHeight(32)
            btn.clicked.connect(lambda checked, v=val: self._set_speed(v))
            presets.addWidget(btn)
        presets.addStretch()
        content_layout.addLayout(presets)

        # Progress
        content_layout.addWidget(self._section_label("进度"))
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        content_layout.addWidget(self.progress_bar)

        # Status & Controls
        status_row = QHBoxLayout()
        status_row.setSpacing(12)
        self.status_label = QLabel("就绪")
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setProperty("status", "idle")
        self.status_label.setStyleSheet(self.status_label.styleSheet())
        status_row.addWidget(self.status_label)
        status_row.addStretch()

        self.start_btn = QPushButton("▶ 开始")
        self.start_btn.setFixedHeight(40)
        self.start_btn.clicked.connect(self._on_start_clicked)
        status_row.addWidget(self.start_btn)

        self.stop_btn = QPushButton("■ 停止")
        self.stop_btn.setObjectName("DangerBtn")
        self.stop_btn.setFixedHeight(40)
        self.stop_btn.clicked.connect(self._on_stop_clicked)
        self.stop_btn.setEnabled(False)
        status_row.addWidget(self.stop_btn)

        content_layout.addLayout(status_row)

        # Shortcut hint
        hint = QLabel("快捷键: F6 开始/暂停  ·  F7/ESC 停止")
        hint.setStyleSheet("color: #6b7280; font-size: 11px; background: transparent; border: none;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(hint)

        main_layout.addWidget(content, stretch=1)

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("SectionLabel")
        return lbl

    def _connect_signals(self):
        self.state.status_changed.connect(self._update_ui_for_status)
        self.state.progress_changed.connect(self.progress_bar.setValue)
        self.state.speed_changed.connect(self._on_speed_changed)
        self.text_edit.textChanged.connect(lambda: self.state.set_text(self.text_edit.toPlainText()))

    def _on_speed_slider_changed(self, value):
        self.state.set_speed_wpm(value)

    def _set_speed(self, value: int):
        self.speed_slider.setValue(value)
        self.state.set_speed_wpm(value)

    @pyqtSlot(int)
    def _on_speed_changed(self, value: int):
        self.speed_label.setText(f"{value} WPM")
        if self.speed_slider.value() != value:
            self.speed_slider.setValue(value)

    @pyqtSlot(object)
    def _update_ui_for_status(self, status: AppStatus):
        self.status_label.setProperty("status", status.name.lower())
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.update()
        self.status_label.setText(self._status_text(status))

        if status == AppStatus.IDLE:
            self.start_btn.setText("▶ 开始")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.text_edit.setEnabled(True)
            self.countdown_spin.setEnabled(True)
            self.speed_slider.setEnabled(True)
        elif status == AppStatus.COUNTING:
            self.start_btn.setText("⏸ 暂停")
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.text_edit.setEnabled(False)
            self.countdown_spin.setEnabled(False)
            self.speed_slider.setEnabled(True)
        elif status == AppStatus.TYPING:
            self.start_btn.setText("⏸ 暂停")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(True)
            self.text_edit.setEnabled(False)
            self.countdown_spin.setEnabled(False)
            self.speed_slider.setEnabled(True)
        elif status == AppStatus.PAUSED:
            self.start_btn.setText("▶ 继续")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(True)
            self.text_edit.setEnabled(False)
            self.countdown_spin.setEnabled(False)
            self.speed_slider.setEnabled(True)

    def _status_text(self, status: AppStatus) -> str:
        return {
            AppStatus.IDLE: "就绪",
            AppStatus.COUNTING: "倒计时中",
            AppStatus.TYPING: "输入中",
            AppStatus.PAUSED: "已暂停",
        }.get(status, "未知")

    def _on_start_clicked(self):
        if self.state.status == AppStatus.TYPING:
            self.state.typing_paused.emit()
        elif self.state.status == AppStatus.PAUSED:
            self.state.typing_resumed.emit()
        elif self.state.status == AppStatus.IDLE:
            if not self.state.text.strip():
                return
            self.state.typing_started.emit()

    def _on_stop_clicked(self):
        self.state.typing_stopped.emit()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.title_bar.geometry().contains(event.pos()):
                self._drag_pos = event.globalPosition().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_pos is not None:
            delta = QPoint(event.globalPosition().toPoint() - self._drag_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self._drag_pos = event.globalPosition().toPoint()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def closeEvent(self, event):
        self.state.typing_stopped.emit()
        super().closeEvent(event)
