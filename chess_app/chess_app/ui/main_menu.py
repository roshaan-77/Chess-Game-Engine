"""Premium main menu screen."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

from chess_app.ui import theme
from chess_app.ui.styled_widgets import PanelCard, StyledButton


class MainMenu(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("MenuScreen")
        self.new_button = StyledButton("New Game", primary=True)
        self.continue_button = StyledButton("Continue Game")
        self.settings_button = StyledButton("Settings")
        self.exit_button = StyledButton("Exit")
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 34, 48, 28)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        motif = QLabel("♔")
        motif.setAlignment(Qt.AlignmentFlag.AlignCenter)
        motif.setStyleSheet(f"color: {theme.COLORS['gold']}; font-size: 76px;")
        title = QLabel("Grandmaster Desk")
        title.setObjectName("TitleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet('font-size: 56px;')
        subtitle = QLabel("Classical local chess for focused play.")
        subtitle.setObjectName("SubtitleLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        divider = QLabel("━━━━━━━━━━━━")
        divider.setAlignment(Qt.AlignmentFlag.AlignCenter)
        divider.setStyleSheet(f"color: {theme.COLORS['gold']}; letter-spacing: 2px;")

        layout.addStretch(1)
        layout.addWidget(motif)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(divider)
        button_card = PanelCard()
        button_card.setFixedSize(560, 350)
        button_card.layout.setContentsMargins(24, 24, 24, 24)
        button_card.layout.setSpacing(14)
        for button in (self.new_button, self.continue_button, self.settings_button, self.exit_button):
            button.setObjectName("PrimaryMenuButton" if button is self.new_button else "MenuButton")
            button.setFixedHeight(62)
            button.setFixedWidth(500)
            button_card.layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(button_card, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)
        footer = QLabel("Grandmaster Desk 1.0  |  Local classical chess")
        footer.setObjectName("MutedLabel")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(theme.COLORS["bg_deep"]))
        painter.fillRect(self.rect().adjusted(70, 38, -70, -38), QColor(37, 22, 13, 70))
        pen = QPen(QColor(107, 66, 38, 80), 1)
        painter.setPen(pen)
        size = 74
        for x in range(-size, self.width(), size):
            painter.drawLine(x, 0, x + self.height(), self.height())
        painter.setPen(QColor(200, 155, 60, 24))
        painter.setFont(self.font())
        painter.drawText(self.width() - 270, self.height() - 90, "♞")
