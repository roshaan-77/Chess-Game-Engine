"""Functional themed settings dialog."""

from __future__ import annotations

from PyQt6.QtWidgets import QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QVBoxLayout

from chess_app.models.settings import AppSettings
from chess_app.ui import theme
from chess_app.ui.styled_widgets import PanelCard, StyledButton


class SettingsDialog(QDialog):
    def __init__(self, settings: AppSettings, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.settings = settings
        self.result_settings = settings
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(14)
        title = QLabel("Settings")
        title.setObjectName("TurnLabel")
        layout.addWidget(title)

        appearance = PanelCard("Appearance")
        self.board_theme = QComboBox()
        self.board_theme.addItems(["Classic Wood", "Walnut", "Tournament", "Midnight"])
        self.board_theme.setCurrentText(self.settings.board_theme)
        self.piece_style = QComboBox()
        self.piece_style.addItems(["Unicode Classic", "Minimal", "High Contrast"])
        self.piece_style.setCurrentText(self.settings.piece_style)
        form = QFormLayout()
        form.addRow("Board theme", self.board_theme)
        form.addRow("Piece style", self.piece_style)
        appearance.layout.addLayout(form)
        layout.addWidget(appearance)

        gameplay = PanelCard("Gameplay")
        self.show_legal = QCheckBox("Show legal moves")
        self.coordinates = QCheckBox("Show board coordinates")
        self.last_move = QCheckBox("Highlight last move")
        self.undo = QCheckBox("Enable undo move")
        for checkbox, checked in [
            (self.show_legal, self.settings.show_legal_moves),
            (self.coordinates, self.settings.show_coordinates),
            (self.last_move, self.settings.highlight_last_move),
            (self.undo, self.settings.undo_enabled),
        ]:
            checkbox.setChecked(checked)
            gameplay.layout.addWidget(checkbox)
        layout.addWidget(gameplay)

        timer = PanelCard("Timer")
        self.timer_mode = QComboBox()
        self.timer_mode.addItems(["No timer", "5 minutes", "10 minutes", "15 minutes", "30 minutes"])
        self.timer_mode.setCurrentText("No timer" if self.settings.timer_minutes == 0 else f"{self.settings.timer_minutes} minutes")
        timer.layout.addWidget(self.timer_mode)
        layout.addWidget(timer)

        sound = PanelCard("Sound")
        self.move_sounds = QCheckBox("Move sounds")
        self.capture_sounds = QCheckBox("Capture sounds")
        self.move_sounds.setChecked(self.settings.move_sounds)
        self.capture_sounds.setChecked(self.settings.capture_sounds)
        sound.layout.addWidget(self.move_sounds)
        sound.layout.addWidget(self.capture_sounds)
        layout.addWidget(sound)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        cancel = StyledButton("Cancel")
        apply = StyledButton("Apply", primary=True)
        cancel.clicked.connect(self.reject)
        apply.clicked.connect(self._apply)
        buttons.addWidget(cancel)
        buttons.addWidget(apply)
        layout.addLayout(buttons)
        self.setMinimumWidth(520)
        self.setStyleSheet(theme.APP_STYLESHEET)

    def _apply(self) -> None:
        timer_text = self.timer_mode.currentText()
        minutes = 0 if timer_text == "No timer" else int(timer_text.split()[0])
        self.result_settings = AppSettings(
            board_theme=self.board_theme.currentText(),
            piece_style=self.piece_style.currentText(),
            show_legal_moves=self.show_legal.isChecked(),
            show_coordinates=self.coordinates.isChecked(),
            highlight_last_move=self.last_move.isChecked(),
            undo_enabled=self.undo.isChecked(),
            timer_minutes=minutes,
            move_sounds=self.move_sounds.isChecked(),
            capture_sounds=self.capture_sounds.isChecked(),
            fullscreen=self.settings.fullscreen,
        )
        self.result_settings.save()
        self.accept()
