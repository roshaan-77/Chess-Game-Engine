"""Controller layer for chess interactions."""

from __future__ import annotations

from pathlib import Path

import chess
from PyQt6.QtCore import QObject, pyqtSignal

from chess_app.engine import ChessEngine, MoveResult
from chess_app.engine.game_engine import IllegalMoveError


class GameController(QObject):
    """Coordinates user input, persistence, and engine updates."""

    state_changed = pyqtSignal()
    illegal_move = pyqtSignal(str)
    move_committed = pyqtSignal(object)
    game_finished = pyqtSignal(str, str)

    def __init__(self) -> None:
        super().__init__()
        self.engine = ChessEngine()
        self.save_path = Path.home() / ".grandmaster_desk" / "autosave.json"

    def new_game(self) -> None:
        self.engine.reset()
        self.state_changed.emit()

    def resume_game(self) -> bool:
        if not self.save_path.exists():
            return False
        self.engine.load(self.save_path)
        self.state_changed.emit()
        return True

    def save_game(self) -> None:
        self.engine.save(self.save_path)

    def has_saved_game(self) -> bool:
        return self.save_path.exists()

    def square_name(self, square: int) -> str:
        return chess.square_name(square)

    def legal_targets(self, square: int) -> list[int]:
        return self.engine.legal_moves_from(square)

    def try_move(self, from_square: int, to_square: int, promotion: str | None = None) -> MoveResult | None:
        try:
            result = self.engine.make_move(from_square, to_square, promotion)
        except IllegalMoveError as exc:
            self.illegal_move.emit(str(exc))
            return None
        self.save_game()
        self.move_committed.emit(result)
        self.state_changed.emit()
        if self.engine.is_game_over():
            self.game_finished.emit(self.engine.result(), self.engine.status_text())
        return result

    def undo(self) -> None:
        self.engine.undo()
        self.save_game()
        self.state_changed.emit()
