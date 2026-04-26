import logging
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt, QPoint

from core.state import AppState, AppStatus
from core.typer import TyperWorker
from core.timer import CountdownWorker
from core.hotkey import HotkeyListener
from ui.main_window import MainWindow
from ui.float_window import FloatWindow
from ui.styles import apply_theme
from utils.config import load_config, save_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class AutoTyperApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(True)
        apply_theme(self.app)

        self.config = load_config()
        self.state = AppState()
        self._load_config_to_state()

        self.main_win = MainWindow(self.state)
        self.float_win = FloatWindow(self.state)

        self._restore_positions()

        self.typer = None
        self.timer = None
        self.hotkey = None

        self._connect_signals()
        self._ask_hotkey_permission()

    def _load_config_to_state(self):
        self.state.set_countdown_seconds(self.config.get("countdown_seconds", 3.0))
        self.state.set_speed_wpm(self.config.get("speed_wpm", 120))
        self.state.set_text(self.config.get("last_text", ""))

    def _restore_positions(self):
        fp = self.config.get("float_window_pos", [100, 100])
        self.float_win.move(QPoint(fp[0], fp[1]))
        mp = self.config.get("main_window_pos")
        if mp:
            self.main_win.move(QPoint(mp[0], mp[1]))
        else:
            screen = self.app.primaryScreen().availableGeometry()
            cx = (screen.width() - self.main_win.width()) // 2
            cy = (screen.height() - self.main_win.height()) // 2
            self.main_win.move(cx, cy)

    def _connect_signals(self):
        self.state.typing_started.connect(self._on_typing_started)
        self.state.typing_stopped.connect(self._on_typing_stopped)
        self.state.typing_paused.connect(self._on_typing_paused)
        self.state.typing_resumed.connect(self._on_typing_resumed)
        self.main_win.text_edit.setPlainText(self.state.text)
        self.main_win.speed_slider.setValue(self.state.speed_wpm)
        self.main_win.countdown_spin.setValue(self.state.countdown_seconds)

    def _ask_hotkey_permission(self):
        shown = self.config.get("hotkey_notice_shown", False)
        if not shown:
            box = QMessageBox(self.main_win)
            box.setWindowTitle("权限提示")
            box.setText("Auto Typer 需要注册全局快捷键 (F6 / F7 / Esc) 才能正常工作。")
            box.setInformativeText("部分安全软件可能会将此识别为键盘钩子行为，请允许通过。")
            box.setIcon(QMessageBox.Icon.Information)
            box.setStandardButtons(QMessageBox.StandardButton.Ok)
            box.exec()
            self.config["hotkey_notice_shown"] = True
        self.hotkey = HotkeyListener()
        self.hotkey.toggle_pause.connect(self._on_hotkey_toggle)
        self.hotkey.stop_all.connect(self._on_hotkey_stop)
        self.hotkey.start()

    def _on_typing_started(self):
        if self.state.status != AppStatus.IDLE:
            return
        self.state.set_progress_percent(0)
        if self.state.countdown_seconds > 0:
            self._start_countdown()
        else:
            self._start_typing()

    def _start_countdown(self):
        self.state.set_status(AppStatus.COUNTING)
        self.float_win.show()
        self.timer = CountdownWorker(self.state)
        self.timer.finished_signal.connect(self._on_countdown_finished)
        self.timer.stopped_signal.connect(self._on_countdown_stopped)
        self.timer.start()

    def _on_countdown_finished(self):
        self._cleanup_timer()
        self._start_typing()

    def _on_countdown_stopped(self):
        self._cleanup_timer()
        self.state.set_status(AppStatus.IDLE)
        self.state.set_progress_percent(0)

    def _start_typing(self):
        self.state.set_status(AppStatus.TYPING)
        self.float_win.show()
        self.typer = TyperWorker(self.state)
        self.typer.finished_signal.connect(self._on_typing_finished)
        self.typer.error_signal.connect(self._on_typing_error)
        self.typer.start()

    def _on_typing_finished(self):
        self._cleanup_typer()
        self.state.set_status(AppStatus.IDLE)
        self.state.set_progress_percent(0)

    def _on_typing_error(self, msg: str):
        logger.error("Typing error: %s", msg)
        self._cleanup_typer()
        self.state.set_status(AppStatus.IDLE)

    def _on_typing_paused(self):
        if self.state.status == AppStatus.TYPING:
            if self.typer:
                self.typer.pause()
            self.state.set_status(AppStatus.PAUSED)
        elif self.state.status == AppStatus.COUNTING:
            self._cleanup_timer()
            self.state.set_status(AppStatus.IDLE)

    def _on_typing_resumed(self):
        if self.state.status == AppStatus.PAUSED:
            if self.typer:
                self.typer.resume()
            self.state.set_status(AppStatus.TYPING)
        elif self.state.status == AppStatus.IDLE:
            self._on_typing_started()

    def _on_typing_stopped(self):
        if self.timer and self.timer.isRunning():
            self.timer.stop()
        self._cleanup_timer()
        if self.typer and self.typer.isRunning():
            self.typer.stop()
        self._cleanup_typer()
        self.state.set_status(AppStatus.IDLE)
        self.state.set_progress_percent(0)

    def _cleanup_timer(self):
        if self.timer:
            if self.timer.isRunning():
                self.timer.wait(2000)
            self.timer = None

    def _cleanup_typer(self):
        if self.typer:
            if self.typer.isRunning():
                self.typer.wait(2000)
            self.typer = None

    def _on_hotkey_toggle(self):
        if self.state.status == AppStatus.TYPING:
            self._on_typing_paused()
        elif self.state.status == AppStatus.PAUSED:
            self._on_typing_resumed()
        elif self.state.status == AppStatus.IDLE:
            self._on_typing_started()
        elif self.state.status == AppStatus.COUNTING:
            self._on_typing_paused()

    def _on_hotkey_stop(self):
        self._on_typing_stopped()

    def _save_config(self):
        self.config["countdown_seconds"] = self.state.countdown_seconds
        self.config["speed_wpm"] = self.state.speed_wpm
        self.config["last_text"] = self.state.text
        self.config["float_window_pos"] = [self.float_win.x(), self.float_win.y()]
        self.config["main_window_pos"] = [self.main_win.x(), self.main_win.y()]
        save_config(self.config)

    def run(self):
        self.main_win.show()
        try:
            code = self.app.exec()
        finally:
            self._save_config()
            if self.hotkey:
                self.hotkey.stop()
            self._on_typing_stopped()
        sys.exit(code)


def main():
    app = AutoTyperApp()
    app.run()


if __name__ == "__main__":
    main()
