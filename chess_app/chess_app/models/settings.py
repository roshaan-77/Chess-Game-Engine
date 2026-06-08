"""Persistent user-adjustable application settings."""

from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtCore import QSettings


@dataclass
class AppSettings:
    board_theme: str = "Classic Wood"
    piece_style: str = "Unicode Classic"
    show_legal_moves: bool = True
    show_coordinates: bool = True
    highlight_last_move: bool = True
    undo_enabled: bool = True
    timer_minutes: int = 10
    move_sounds: bool = True
    capture_sounds: bool = True
    fullscreen: bool = False

    @classmethod
    def load(cls) -> "AppSettings":
        store = QSettings("GrandmasterDesk", "GrandmasterDesk")
        return cls(
            board_theme=str(store.value("appearance/board_theme", "Classic Wood")),
            piece_style=str(store.value("appearance/piece_style", "Unicode Classic")),
            show_legal_moves=_to_bool(store.value("gameplay/show_legal_moves", True)),
            show_coordinates=_to_bool(store.value("gameplay/show_coordinates", True)),
            highlight_last_move=_to_bool(store.value("gameplay/highlight_last_move", True)),
            undo_enabled=_to_bool(store.value("gameplay/undo_enabled", True)),
            timer_minutes=int(store.value("timer/minutes", 10)),
            move_sounds=_to_bool(store.value("sound/move_sounds", True)),
            capture_sounds=_to_bool(store.value("sound/capture_sounds", True)),
            fullscreen=_to_bool(store.value("window/fullscreen", False)),
        )

    def save(self) -> None:
        store = QSettings("GrandmasterDesk", "GrandmasterDesk")
        store.setValue("appearance/board_theme", self.board_theme)
        store.setValue("appearance/piece_style", self.piece_style)
        store.setValue("gameplay/show_legal_moves", self.show_legal_moves)
        store.setValue("gameplay/show_coordinates", self.show_coordinates)
        store.setValue("gameplay/highlight_last_move", self.highlight_last_move)
        store.setValue("gameplay/undo_enabled", self.undo_enabled)
        store.setValue("timer/minutes", self.timer_minutes)
        store.setValue("sound/move_sounds", self.move_sounds)
        store.setValue("sound/capture_sounds", self.capture_sounds)
        store.setValue("window/fullscreen", self.fullscreen)


def _to_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).lower() in {"1", "true", "yes", "on"}
