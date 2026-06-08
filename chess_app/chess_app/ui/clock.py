"""Chess clock support for local play."""

from __future__ import annotations

from PyQt6.QtCore import QObject, QTimer, pyqtSignal


class ChessClock(QObject):
    """Two-sided countdown clock driven by a PyQt timer."""

    tick = pyqtSignal()
    timeout = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__()
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)
        self.enabled = True
        self.initial_seconds = 600
        self.remaining = {"White": 600, "Black": 600}
        self.active_player = "White"
        self.paused = True
        self.expired = False

    def configure(self, minutes: int) -> None:
        self.enabled = minutes > 0
        self.initial_seconds = minutes * 60 if self.enabled else 0
        self.reset()

    def reset(self) -> None:
        self._timer.stop()
        self.remaining = {"White": self.initial_seconds, "Black": self.initial_seconds}
        self.active_player = "White"
        self.paused = True
        self.expired = False
        self.tick.emit()

    def set_active(self, player: str) -> None:
        self.active_player = player
        self.tick.emit()

    def pause(self) -> None:
        self.paused = True
        self._timer.stop()
        self.tick.emit()

    def resume(self) -> None:
        if self.enabled and not self.expired:
            self.paused = False
            self._timer.start()
            self.tick.emit()

    def stop(self) -> None:
        self.paused = True
        self._timer.stop()

    def formatted(self, player: str) -> str:
        if not self.enabled:
            return "No timer"
        seconds = max(0, self.remaining[player])
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def _on_tick(self) -> None:
        if self.paused or not self.enabled or self.expired:
            return
        self.remaining[self.active_player] -= 1
        if self.remaining[self.active_player] <= 0:
            self.remaining[self.active_player] = 0
            self.expired = True
            self.stop()
            self.timeout.emit(self.active_player)
        self.tick.emit()
