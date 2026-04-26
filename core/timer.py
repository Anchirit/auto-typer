import time
from PyQt6.QtCore import QThread, pyqtSignal


class CountdownWorker(QThread):
    tick = pyqtSignal(float, float)
    finished_signal = pyqtSignal()
    stopped_signal = pyqtSignal()

    def __init__(self, app_state):
        super().__init__()
        self.state = app_state
        self._running = False

    def run(self):
        total = self.state.countdown_seconds
        remaining = total
        self._running = True

        start_time = time.time()
        end_time = start_time + total

        try:
            while self._running and remaining > 0:
                now = time.time()
                remaining = max(0.0, end_time - now)
                self.tick.emit(remaining, total)
                self.state.countdown_tick.emit(remaining, total)
                time.sleep(0.05)

            if self._running:
                self.tick.emit(0.0, total)
                self.state.countdown_tick.emit(0.0, total)
                self.finished_signal.emit()
            else:
                self.stopped_signal.emit()
        except Exception:
            self.stopped_signal.emit()

    def stop(self):
        self._running = False
