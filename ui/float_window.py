from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, pyqtSlot
from PyQt6.QtGui import QColor, QFont, QMouseEvent


class FloatWindow(QWidget):
    def __init__(self, app_state, parent=None):
        super().__init__(parent)
        self.state = app_state
        self._drag_pos = None
        self._mouse_drag = False
        self._anim = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(180, 100)

        self._setup_ui()
        self._setup_shadow()
        self._connect_signals()

    def _setup_ui(self):
        self.container = QWidget(self)
        self.container.setGeometry(0, 0, self.width(), self.height())
        self.container.setStyleSheet(
            """
            QWidget {
                background: rgba(20, 20, 24, 0.88);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 20px;
            }
            """
        )

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(0, 12, 0, 10)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.time_label = QLabel("3.0")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setFont(QFont("Segoe UI", 36, QFont.Weight.Bold))
        self.time_label.setStyleSheet("color: #ffffff; background: transparent; border: none;")
        layout.addWidget(self.time_label)

        self.status_label = QLabel("准备就绪")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Microsoft YaHei", 10))
        self.status_label.setStyleSheet("color: #9ca3af; background: transparent; border: none;")
        layout.addWidget(self.status_label)

        self.progress_bar = QWidget(self.container)
        self.progress_bar.setFixedSize(140, 3)
        self.progress_bar.setStyleSheet(
            "background: #2a2a2e; border-radius: 2px; border: none;"
        )
        self.progress_fill = QWidget(self.progress_bar)
        self.progress_fill.setFixedSize(140, 3)
        self.progress_fill.setStyleSheet(
            "background: #3b82f6; border-radius: 2px; border: none;"
        )
        layout.addWidget(self.progress_bar)

    def _setup_shadow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 6)
        self.container.setGraphicsEffect(shadow)

    def _connect_signals(self):
        self.state.status_changed.connect(self._on_status_changed)
        self.state.countdown_tick.connect(self._on_countdown_tick)
        self.state.progress_changed.connect(self._on_progress_changed)

    def _on_status_changed(self, status):
        from core.state import AppStatus
        if status == AppStatus.IDLE:
            self.status_label.setText("准备就绪")
            self.time_label.setStyleSheet("color: #ffffff; background: transparent; border: none;")
        elif status == AppStatus.COUNTING:
            self.status_label.setText("即将开始")
            self.time_label.setStyleSheet("color: #fbbf24; background: transparent; border: none;")
        elif status == AppStatus.TYPING:
            self.status_label.setText("正在输入")
            self.time_label.setStyleSheet("color: #34d399; background: transparent; border: none;")
        elif status == AppStatus.PAUSED:
            self.status_label.setText("已暂停")
            self.time_label.setStyleSheet("color: #f87171; background: transparent; border: none;")

    @pyqtSlot(float, float)
    def _on_countdown_tick(self, remaining, total):
        self.time_label.setText(f"{remaining:.1f}")
        if total > 0:
            pct = (total - remaining) / total
            self._set_progress(pct)

    @pyqtSlot(int)
    def _on_progress_changed(self, value):
        self._set_progress(value / 100.0)
        self.time_label.setText(f"{value}%")

    def _set_progress(self, ratio: float):
        ratio = max(0.0, min(1.0, ratio))
        width = int(140 * ratio)
        self.progress_fill.setFixedWidth(width)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            self._mouse_drag = True

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._mouse_drag and self._drag_pos is not None:
            delta = QPoint(event.globalPosition().toPoint() - self._drag_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._mouse_drag = False
        self._drag_pos = None

    def showEvent(self, event):
        super().showEvent(event)
        if self._anim and self._anim.state() == QPropertyAnimation.State.Running:
            self._anim.stop()
        self._anim = QPropertyAnimation(self, b"windowOpacity")
        self._anim.setDuration(400)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._anim.start()
