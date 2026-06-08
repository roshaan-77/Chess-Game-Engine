"""Main window, menus, HUD panels, and dialogs."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from chess_app.controllers.game_controller import GameController
from chess_app.models.settings import AppSettings
from chess_app.ui.assets import AssetManager
from chess_app.ui.board_widget import ChessBoardWidget
from chess_app.ui.theme import APP_STYLESHEET, MUTED


class MainWindow(QMainWindow):
    """Top-level application shell."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Grandmaster Desk")
        self.resize(1180, 820)
        self.controller = GameController()
        self.assets = AssetManager()
        self.settings = AppSettings()
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.setStyleSheet(APP_STYLESHEET)
        self.menu_screen = self._build_menu()
        self.game_screen = self._build_game()
        self.stack.addWidget(self.menu_screen)
        self.stack.addWidget(self.game_screen)
        self._connect_signals()

    def _connect_signals(self) -> None:
        self.controller.state_changed.connect(self.refresh_hud)
        self.controller.illegal_move.connect(self._show_status)
        self.controller.move_committed.connect(self._on_move_committed)
        self.controller.game_finished.connect(self._show_end_game)
        self.board.move_requested.connect(self.controller.try_move)

    def _build_menu(self) -> QWidget:
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(14)
        title = QLabel("Grandmaster Desk")
        title.setObjectName("Title")
        subtitle = QLabel("Local two-player chess with complete standard rules")
        subtitle.setObjectName("Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle, alignment=Qt.AlignmentFlag.AlignCenter)
        for text, handler in [
            ("Play Game", self._play_game),
            ("Resume Game", self._resume_game),
            ("New Game", self._new_game),
            ("Settings", self._settings_dialog),
            ("Credits", self._credits_dialog),
            ("Exit", self.close),
        ]:
            button = QPushButton(text)
            button.setFixedWidth(260)
            button.clicked.connect(handler)
            layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignCenter)
        return root

    def _build_game(self) -> QWidget:
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)
        self.board = ChessBoardWidget(self.controller, self.assets)
        layout.addWidget(self.board, stretch=4)

        side = QWidget()
        side.setFixedWidth(330)
        side_layout = QVBoxLayout(side)
        side_layout.setSpacing(10)
        self.status_label = QLabel()
        self.status_label.setObjectName("Title")
        self.turn_label = QLabel()
        self.turn_label.setStyleSheet(f"color: {MUTED};")
        self.timer_label = QLabel("White clock  --:--    Black clock  --:--")
        self.captured_label = QLabel()
        self.history = QListWidget()
        self.history.setAlternatingRowColors(True)

        side_layout.addWidget(self.status_label)
        side_layout.addWidget(self.turn_label)
        side_layout.addWidget(self.timer_label)
        side_layout.addWidget(QLabel("Move History"))
        side_layout.addWidget(self.history, stretch=1)
        side_layout.addWidget(QLabel("Captured Pieces"))
        side_layout.addWidget(self.captured_label)
        for text, handler in [
            ("Pause", self._pause_dialog),
            ("Undo Move", self.controller.undo),
            ("Restart", self._new_game),
            ("Main Menu", lambda: self.stack.setCurrentWidget(self.menu_screen)),
        ]:
            button = QPushButton(text)
            button.clicked.connect(handler)
            side_layout.addWidget(button)
        layout.addWidget(side)
        self.refresh_hud()
        return root

    def _play_game(self) -> None:
        self.stack.setCurrentWidget(self.game_screen)
        self.refresh_hud()

    def _new_game(self) -> None:
        self.controller.new_game()
        self.stack.setCurrentWidget(self.game_screen)

    def _resume_game(self) -> None:
        if not self.controller.resume_game():
            self._show_status("No saved game found.")
        self.stack.setCurrentWidget(self.game_screen)

    def refresh_hud(self) -> None:
        engine = self.controller.engine
        self.status_label.setText(engine.status_text())
        self.turn_label.setText(f"Turn: {engine.turn_name}")
        self.history.clear()
        for index, san in enumerate(engine.san_history, start=1):
            prefix = f"{(index + 1) // 2}." if index % 2 == 1 else "   "
            self.history.addItem(f"{prefix} {san}")
        captured = engine.captured_pieces()
        self.captured_label.setText(
            f"White captured: {' '.join(captured['black']) or 'None'}\n"
            f"Black captured: {' '.join(captured['white']) or 'None'}"
        )
        self.board.update()

    def _on_move_committed(self, result) -> None:
        self.board.set_last_move(result.from_square, result.to_square)
        self.assets.play("capture" if result.captured_symbol else "move", self.settings.sound_enabled)

    def _pause_dialog(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("Paused")
        layout = QVBoxLayout(dialog)
        for text, handler in [
            ("Resume", dialog.accept),
            ("Restart", lambda: (dialog.accept(), self._new_game())),
            ("Main Menu", lambda: (dialog.accept(), self.stack.setCurrentWidget(self.menu_screen))),
            ("Quit", self.close),
        ]:
            button = QPushButton(text)
            button.clicked.connect(handler)
            layout.addWidget(button)
        dialog.exec()

    def _settings_dialog(self) -> None:
        QMessageBox.information(
            self,
            "Settings",
            "Sound, board coordinates, fullscreen mode, and themes are wired through the settings model for future expansion.",
        )

    def _credits_dialog(self) -> None:
        QMessageBox.information(
            self,
            "Credits",
            "Grandmaster Desk\nPython/PyQt6 rebuild of the original OOP chess project.\nRules powered by python-chess.",
        )

    def _show_status(self, message: str) -> None:
        QMessageBox.information(self, "Grandmaster Desk", message)

    def _show_end_game(self, result: str, reason: str) -> None:
        stats = self.controller.engine.statistics()
        replay = QMessageBox.question(
            self,
            "Game Over",
            f"{reason}\nResult: {result}\nMoves: {stats['full_moves']}\n\nStart a new game?",
        )
        if replay == QMessageBox.StandardButton.Yes:
            self._new_game()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 - Qt API
        key = event.key()
        modifiers = event.modifiers()
        if key == Qt.Key.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
            return
        if key == Qt.Key.Key_Escape and self.stack.currentWidget() == self.game_screen:
            self._pause_dialog()
            return
        if modifiers == Qt.KeyboardModifier.ControlModifier and key == Qt.Key.Key_N:
            self._new_game()
            return
        if modifiers == Qt.KeyboardModifier.ControlModifier and key == Qt.Key.Key_Z:
            self.controller.undo()
            return
        super().keyPressEvent(event)
