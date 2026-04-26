import time
import threading
from PyQt6.QtCore import QThread, pyqtSignal
from pynput.keyboard import Controller


class TyperWorker(QThread):
    char_typed = pyqtSignal(int)
    finished_signal = pyqtSignal()
    error_signal = pyqtSignal(str)

    def __init__(self, app_state):
        super().__init__()
        self.state = app_state
        self._keyboard = Controller()
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._pause_event.set()
        self._current_index = 0

    def run(self):
        text = self.state.text
        if not text:
            self.finished_signal.emit()
            return

        self._current_index = 0
        self._stop_event.clear()
        self._pause_event.set()
        total = len(text)

        try:
            for i, ch in enumerate(text):
                if self._stop_event.is_set():
                    break

                self._pause_event.wait()

                if self._stop_event.is_set():
                    break

                delay = self._calculate_delay(ch)
                time.sleep(delay)

                self._keyboard.type(ch)
                self._current_index = i + 1
                self.char_typed.emit(self._current_index)
                self.state.set_progress_percent(int((self._current_index / total) * 100))

        except Exception as e:
            self.error_signal.emit(str(e))
        finally:
            self.finished_signal.emit()

    def _calculate_delay(self, ch: str) -> float:
        speed = self.state.speed_wpm
        if speed <= 0:
            speed = 120

        base_cpm = speed * 5
        base_delay = 60.0 / base_cpm

        if ch == "\n":
            return base_delay * 3.0
        if ch in "。，；：？！、）】》》』」":
            return base_delay * 1.8
        if ch in "（【《『「":
            return base_delay * 0.6
        if ch == " ":
            return base_delay * 0.5

        if "一" <= ch <= "鿿":
            return base_delay * 1.2

        return base_delay

    def pause(self):
        self._pause_event.clear()

    def resume(self):
        self._pause_event.set()

    def stop(self):
        self._stop_event.set()
        self._pause_event.set()
