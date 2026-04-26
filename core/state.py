import threading
from enum import Enum, auto
from PyQt6.QtCore import QObject, pyqtSignal


class AppStatus(Enum):
    IDLE = auto()
    COUNTING = auto()
    TYPING = auto()
    PAUSED = auto()


class AppState(QObject):
    status_changed = pyqtSignal(object)
    countdown_tick = pyqtSignal(float, float)
    progress_changed = pyqtSignal(int)
    speed_changed = pyqtSignal(int)
    text_changed = pyqtSignal(str)
    log_message = pyqtSignal(str)
    typing_started = pyqtSignal()
    typing_stopped = pyqtSignal()
    typing_paused = pyqtSignal()
    typing_resumed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()
        self._status = AppStatus.IDLE
        self._countdown_seconds = 3.0
        self._speed_wpm = 120
        self._text = ""
        self._progress_percent = 0

    @property
    def status(self):
        with self._lock:
            return self._status

    def set_status(self, value: AppStatus):
        with self._lock:
            if self._status == value:
                return
            self._status = value
        self.status_changed.emit(value)

    @property
    def countdown_seconds(self):
        with self._lock:
            return self._countdown_seconds

    def set_countdown_seconds(self, value: float):
        with self._lock:
            self._countdown_seconds = max(0.0, float(value))

    @property
    def speed_wpm(self):
        with self._lock:
            return self._speed_wpm

    def set_speed_wpm(self, value: int):
        with self._lock:
            self._speed_wpm = max(10, min(500, int(value)))
        self.speed_changed.emit(self._speed_wpm)

    @property
    def text(self):
        with self._lock:
            return self._text

    def set_text(self, value: str):
        with self._lock:
            self._text = value
        self.text_changed.emit(value)

    @property
    def progress_percent(self):
        with self._lock:
            return self._progress_percent

    def set_progress_percent(self, value: int):
        with self._lock:
            self._progress_percent = max(0, min(100, int(value)))
        self.progress_changed.emit(self._progress_percent)
