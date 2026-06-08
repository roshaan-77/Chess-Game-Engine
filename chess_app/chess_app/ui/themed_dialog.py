"""Theme-consistent modal dialogs for Grandmaster Desk."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QLabel, QHBoxLayout, QVBoxLayout

from chess_app.ui import theme
from chess_app.ui.styled_widgets import PanelCard, StyledButton


class ThemedDialog(QDialog):
    """Small themed dialog with one or two actions."""

    def __init__(
        self,
        title: str,
        message: str,
        primary_text: str = "OK",
        secondary_text: str | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.primary_clicked = False
        self.secondary_clicked = False
        self.setStyleSheet(theme.APP_STYLESHEET)
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        card = PanelCard()
        card.layout.setContentsMargins(26, 24, 26, 24)
        card.layout.setSpacing(16)
        title_label = QLabel(title)
        title_label.setObjectName("TurnLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message_label.setStyleSheet(f"color: {theme.COLORS['text_main']}; font-size: 17px; line-height: 140%;")
        card.layout.addWidget(title_label)
        card.layout.addWidget(message_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        buttons.addStretch(1)
        if secondary_text:
            secondary = StyledButton(secondary_text)
            secondary.clicked.connect(self._secondary)
            buttons.addWidget(secondary)
        primary = StyledButton(primary_text, primary=True)
        primary.clicked.connect(self._primary)
        buttons.addWidget(primary)
        card.layout.addLayout(buttons)
        layout.addWidget(card)

    def _primary(self) -> None:
        self.primary_clicked = True
        self.accept()

    def _secondary(self) -> None:
        self.secondary_clicked = True
        self.reject()


def ask_themed(parent, title: str, message: str, primary: str, secondary: str = "Cancel") -> bool:
    dialog = ThemedDialog(title, message, primary, secondary, parent)
    return dialog.exec() == QDialog.DialogCode.Accepted and dialog.primary_clicked


def inform_themed(parent, title: str, message: str, primary: str = "OK") -> bool:
    dialog = ThemedDialog(title, message, primary, None, parent)
    return dialog.exec() == QDialog.DialogCode.Accepted
