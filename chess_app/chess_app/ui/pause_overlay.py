"""Integrated pause overlay."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

from chess_app.ui import theme
from chess_app.ui.styled_widgets import PanelCard, StyledButton


class PauseOverlay(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setVisible(False)
        self.resume_button = StyledButton("Resume", primary=True)
        self.restart_button = StyledButton("Restart Game")
        self.menu_button = StyledButton("Main Menu")
        self.quit_button = StyledButton("Quit App", danger=True)
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card = PanelCard()
        card.setFixedWidth(360)
        title = QLabel("Game Paused")
        title.setObjectName("TurnLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("The clock is stopped until you resume.")
        subtitle.setObjectName("MutedLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card.layout.addWidget(title)
        card.layout.addWidget(subtitle)
        for button in (self.resume_button, self.restart_button, self.menu_button, self.quit_button):
            card.layout.addWidget(button)
        layout.addWidget(card)

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 165))
