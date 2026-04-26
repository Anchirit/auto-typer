import logging
from PyQt6.QtCore import QThread, pyqtSignal
from pynput import keyboard

logger = logging.getLogger(__name__)


class HotkeyListener(QThread):
    toggle_pause = pyqtSignal()
    stop_all = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._listener = None
        self._running = False

    def run(self):
        self._running = True

        def on_press(key):
            if not self._running:
                return False
            try:
                if key == keyboard.Key.f6:
                    self.toggle_pause.emit()
                elif key == keyboard.Key.f7:
                    self.stop_all.emit()
                elif key == keyboard.Key.esc:
                    self.stop_all.emit()
            except Exception as e:
                logger.warning("Hotkey processing error: %s", e)

        self._listener = keyboard.Listener(on_press=on_press)
        self._listener.start()
        self._listener.join()

    def stop(self):
        self._running = False
        if self._listener:
            self._listener.stop()
