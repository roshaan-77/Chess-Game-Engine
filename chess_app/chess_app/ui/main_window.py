"""Main application shell for Grandmaster Desk."""

from __future__ import annotations

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from chess_app.controllers.game_controller import GameController
from chess_app.models.settings import AppSettings
from chess_app.ui.assets import AssetManager
from chess_app.ui.board_widget import ChessBoardWidget
from chess_app.ui.clock import ChessClock
from chess_app.ui.main_menu import MainMenu
from chess_app.ui.move_history import CapturedPiecesWidget, MoveHistoryWidget
from chess_app.ui.pause_overlay import PauseOverlay
from chess_app.ui.settings_dialog import SettingsDialog
from chess_app.ui.styled_widgets import PanelCard, StyledButton, muted_label
from chess_app.ui.themed_dialog import ask_themed, inform_themed, ThemedDialog
from chess_app.ui.theme import APP_STYLESHEET


class MainWindow(QMainWindow):
    """Top-level application window with premium menu and game screens."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Grandmaster Desk")
        self.setMinimumSize(1260, 860)
        self.resize(1540, 960)
        self.controller = GameController()
        self.assets = AssetManager()
        self.settings = AppSettings.load()
        self.clock = ChessClock()
        self.session_store = QSettings("GrandmasterDesk", "GrandmasterDeskSession")

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.setStyleSheet(APP_STYLESHEET)

        self.menu_screen = MainMenu()
        self.game_screen = self._build_game_screen()
        self.pause_overlay = PauseOverlay(self.game_screen)
        self.stack.addWidget(self.menu_screen)
        self.stack.addWidget(self.game_screen)

        self._connect_signals()
        self._apply_settings(reset_clock=True)
        self._refresh_menu_state()

    def _connect_signals(self) -> None:
        self.menu_screen.continue_button.clicked.connect(self._continue_game)
        self.menu_screen.new_button.clicked.connect(self._new_game)
        self.menu_screen.settings_button.clicked.connect(self._settings_dialog)
        self.menu_screen.exit_button.clicked.connect(self.close)

        self.board.move_requested.connect(self.controller.try_move)
        self.controller.state_changed.connect(self.refresh_hud)
        self.controller.illegal_move.connect(self._show_status)
        self.controller.move_committed.connect(self._on_move_committed)
        self.controller.game_finished.connect(self._show_end_game)

        self.clock.tick.connect(self._refresh_clocks)
        self.clock.timeout.connect(self._on_timeout)
        self.pause_overlay.resume_button.clicked.connect(self._resume_from_pause)
        self.pause_overlay.restart_button.clicked.connect(self._confirm_restart)
        self.pause_overlay.menu_button.clicked.connect(self._main_menu)
        self.pause_overlay.quit_button.clicked.connect(self.close)

    def _build_game_screen(self) -> QWidget:
        root = QWidget()
        root.setObjectName("GameScreen")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(30, 28, 30, 28)
        layout.setSpacing(26)

        board_frame = QWidget()
        board_frame.setObjectName("BoardFrame")
        board_layout = QVBoxLayout(board_frame)
        board_layout.setContentsMargins(20, 20, 20, 20)
        self.board = ChessBoardWidget(self.controller, self.assets)
        board_layout.addWidget(self.board)
        layout.addWidget(board_frame, stretch=5)

        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setMinimumWidth(480)
        sidebar_scroll.setMaximumWidth(540)
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(26, 24, 26, 24)
        side_layout.setSpacing(18)

        self.status_label = QLabel("White to move")
        self.status_label.setObjectName("TurnLabel")
        self.turn_detail = muted_label("Local two-player match")
        side_layout.addWidget(self.status_label)
        side_layout.addWidget(self.turn_detail)

        clock_card = PanelCard("Player Clocks")
        self.white_clock_row, self.white_clock_name, self.white_clock_value = self._clock_row("White")
        self.black_clock_row, self.black_clock_name, self.black_clock_value = self._clock_row("Black")
        clock_card.layout.addWidget(self.white_clock_row)
        clock_card.layout.addWidget(self.black_clock_row)
        side_layout.addWidget(clock_card)

        history_card = PanelCard("Move History")
        self.history = MoveHistoryWidget()
        history_card.layout.addWidget(self.history, stretch=1)
        side_layout.addWidget(history_card, stretch=2)

        capture_card = PanelCard("Captured Pieces")
        self.captured = CapturedPiecesWidget()
        self.captured.setMinimumHeight(92)
        capture_card.layout.addWidget(self.captured)
        side_layout.addWidget(capture_card)

        controls = PanelCard("Game Controls")
        self.undo_button = StyledButton("Undo Move")
        pause_button = StyledButton("Pause")
        restart_button = StyledButton("Restart")
        menu_button = StyledButton("Main Menu")
        self.undo_button.clicked.connect(self._undo)
        pause_button.clicked.connect(self._pause)
        restart_button.clicked.connect(self._confirm_restart)
        menu_button.clicked.connect(self._main_menu)
        for button in (self.undo_button, pause_button, restart_button, menu_button):
            button.setMinimumHeight(54)
            controls.layout.addWidget(button)
        side_layout.addWidget(controls)

        sidebar_scroll.setWidget(sidebar)
        layout.addWidget(sidebar_scroll)
        return root

    def _clock_row(self, player: str) -> tuple[QWidget, QLabel, QLabel]:
        row = QWidget()
        row.setObjectName("ClockInactive")
        row.setMinimumHeight(66)
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(18, 8, 18, 8)
        row_layout.setSpacing(12)
        name = QLabel(player)
        name.setObjectName("ClockName")
        value = QLabel("10:00")
        value.setObjectName("ClockValue")
        value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        value.setMinimumWidth(118)
        row_layout.addWidget(name)
        row_layout.addStretch(1)
        row_layout.addWidget(value)
        return row, name, value

    def _new_game(self) -> None:
        self.controller.new_game()
        self.board.last_move = None
        self.clock.configure(self.settings.timer_minutes)
        self.clock.resume()
        self.stack.setCurrentWidget(self.game_screen)
        self._refresh_menu_state()
        self.refresh_hud()

    def _continue_game(self) -> None:
        if not self.controller.has_saved_game() and not self.controller.engine.board.move_stack:
            should_start = ask_themed(
                self,
                "No Saved Game",
                "No previous game found. Start a new game to begin your first match.",
                "New Game",
                "Close",
            )
            if should_start:
                self._new_game()
            self._refresh_menu_state()
            return
        loaded = self.controller.resume_game()
        if not loaded and not self.controller.engine.board.move_stack:
            self._show_status("No previous game found. Start a new game to begin your first match.")
            return
        self._restore_clock_state()
        self.clock.resume()
        self.stack.setCurrentWidget(self.game_screen)
        self.refresh_hud()

    def _main_menu(self) -> None:
        self.clock.pause()
        self.pause_overlay.hide()
        self.stack.setCurrentWidget(self.menu_screen)
        self._refresh_menu_state()

    def _undo(self) -> None:
        if not self.settings.undo_enabled:
            self._show_status("Undo is disabled in Settings.")
            return
        self.controller.undo()
        self.board.last_move = None
        self.clock.set_active(self.controller.engine.turn_name)
        self._save_clock_state()

    def refresh_hud(self) -> None:
        engine = self.controller.engine
        self.status_label.setText(engine.status_text())
        self.turn_detail.setText(f"Turn: {engine.turn_name}")
        self.history.set_moves(engine.san_history)
        self.captured.set_captures(engine.captured_pieces())
        self.undo_button.setEnabled(self.settings.undo_enabled)
        self.board.update()
        self._refresh_clocks()
        self._refresh_menu_state()

    def _on_move_committed(self, result) -> None:
        self.board.set_last_move(result.from_square, result.to_square)
        if result.captured_symbol:
            self.assets.play("capture", self.settings.capture_sounds)
        else:
            self.assets.play("move", self.settings.move_sounds)
        self.clock.set_active(self.controller.engine.turn_name)
        self._save_clock_state()

    def _refresh_clocks(self) -> None:
        active = self.clock.active_player
        self.white_clock_value.setText(self.clock.formatted("White"))
        self.black_clock_value.setText(self.clock.formatted("Black"))
        self.white_clock_row.setObjectName("ClockActive" if active == "White" else "ClockInactive")
        self.black_clock_row.setObjectName("ClockActive" if active == "Black" else "ClockInactive")
        for widget in (
            self.white_clock_row,
            self.black_clock_row,
            self.white_clock_name,
            self.black_clock_name,
            self.white_clock_value,
            self.black_clock_value,
        ):
            widget.style().unpolish(widget)
            widget.style().polish(widget)

    def _pause(self) -> None:
        self.clock.pause()
        self.pause_overlay.setGeometry(self.game_screen.rect())
        self.pause_overlay.show()
        self.pause_overlay.raise_()

    def _resume_from_pause(self) -> None:
        self.pause_overlay.hide()
        self.clock.resume()

    def _confirm_restart(self) -> None:
        self.clock.pause()
        confirmed = ask_themed(self, "Restart Game", "Start a new game and reset the current position?", "Restart", "Cancel")
        if confirmed:
            self.pause_overlay.hide()
            self._new_game()
        elif not self.pause_overlay.isVisible():
            self.clock.resume()

    def _settings_dialog(self) -> None:
        self.clock.pause()
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec():
            timer_changed = dialog.result_settings.timer_minutes != self.settings.timer_minutes
            self.settings = dialog.result_settings
            self._apply_settings(reset_clock=timer_changed and self.stack.currentWidget() == self.game_screen)
            self.refresh_hud()
        elif self.stack.currentWidget() == self.game_screen:
            self.clock.resume()

    def _apply_settings(self, reset_clock: bool = False) -> None:
        self.board.apply_settings(self.settings)
        self.undo_button.setEnabled(self.settings.undo_enabled)
        if reset_clock:
            self.clock.configure(self.settings.timer_minutes)
        if self.stack.currentWidget() == self.game_screen:
            self.clock.resume()

    def _on_timeout(self, player: str) -> None:
        winner = "Black" if player == "White" else "White"
        self._show_end_game(f"{winner} wins", f"{player} ran out of time")

    def _show_status(self, message: str) -> None:
        inform_themed(self, "Grandmaster Desk", message)

    def _show_end_game(self, result: str, reason: str) -> None:
        self.clock.stop()
        dialog = ThemedDialog("Game Over", f"{reason}\n\nResult: {result}", "New Game", "Main Menu", self)
        accepted = dialog.exec()
        if accepted == ThemedDialog.DialogCode.Accepted:
            self._new_game()
        else:
            self._main_menu()

    def _refresh_menu_state(self) -> None:
        has_active = bool(self.controller.engine.board.move_stack)
        has_saved = self.controller.has_saved_game()
        self.menu_screen.continue_button.setEnabled(has_active or has_saved)
        self.menu_screen.continue_button.setToolTip("" if has_active or has_saved else "No saved game available.")

    def _save_clock_state(self) -> None:
        self.session_store.setValue("clock/enabled", self.clock.enabled)
        self.session_store.setValue("clock/white", self.clock.remaining["White"])
        self.session_store.setValue("clock/black", self.clock.remaining["Black"])
        self.session_store.setValue("clock/active", self.clock.active_player)
        self.session_store.setValue("clock/minutes", self.settings.timer_minutes)

    def _restore_clock_state(self) -> None:
        saved_minutes = int(self.session_store.value("clock/minutes", self.settings.timer_minutes))
        if saved_minutes != self.settings.timer_minutes:
            self.clock.configure(self.settings.timer_minutes)
            return
        self.clock.configure(self.settings.timer_minutes)
        if self.clock.enabled:
            self.clock.remaining["White"] = int(self.session_store.value("clock/white", self.clock.initial_seconds))
            self.clock.remaining["Black"] = int(self.session_store.value("clock/black", self.clock.initial_seconds))
            self.clock.active_player = str(self.session_store.value("clock/active", self.controller.engine.turn_name))

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if hasattr(self, "pause_overlay"):
            self.pause_overlay.setGeometry(self.game_screen.rect())

    def closeEvent(self, event) -> None:  # noqa: N802
        if bool(self.controller.engine.board.move_stack):
            confirmed = ask_themed(self, "Quit Grandmaster Desk", "Your current game is saved. Quit the application?", "Quit", "Cancel")
            if not confirmed:
                event.ignore()
                if self.stack.currentWidget() == self.game_screen and not self.pause_overlay.isVisible():
                    self.clock.resume()
                return
        self._save_clock_state()
        event.accept()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        key = event.key()
        modifiers = event.modifiers()
        if key == Qt.Key.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
            return
        if key == Qt.Key.Key_Escape and self.stack.currentWidget() == self.game_screen:
            self._pause()
            return
        if modifiers == Qt.KeyboardModifier.ControlModifier and key == Qt.Key.Key_N:
            self._new_game()
            return
        if modifiers == Qt.KeyboardModifier.ControlModifier and key == Qt.Key.Key_Z:
            self._undo()
            return
        super().keyPressEvent(event)
