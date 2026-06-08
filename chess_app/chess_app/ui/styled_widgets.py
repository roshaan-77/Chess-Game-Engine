"""Reusable premium UI widgets."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget


class StyledButton(QPushButton):
    def __init__(self, text: str, primary: bool = False, danger: bool = False) -> None:
        super().__init__(text)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMinimumHeight(52)
        if primary:
            self.setObjectName("PrimaryButton")
        if danger:
            self.setObjectName("DangerButton")


class PanelCard(QWidget):
    def __init__(self, title: str | None = None) -> None:
        super().__init__()
        self.setObjectName("PanelCard")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(16, 14, 16, 16)
        self.layout.setSpacing(10)
        if title:
            header = QLabel(title)
            header.setObjectName("SectionHeader")
            self.layout.addWidget(header)


def muted_label(text: str = "") -> QLabel:
    label = QLabel(text)
    label.setObjectName("MutedLabel")
    return label
