"""Move history and captured piece widgets."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from chess_app.ui import theme


class MoveHistoryWidget(QTableWidget):
    def __init__(self) -> None:
        super().__init__(0, 3)
        self.setHorizontalHeaderLabels(["Move", "White", "Black"])
        self.verticalHeader().setVisible(False)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setMinimumHeight(38)
        self.horizontalHeader().resizeSection(0, 54)
        self.horizontalHeader().resizeSection(1, 120)
        self.setMinimumHeight(210)
        self.setStyleSheet("QTableWidget { font-size: 16px; }")

    def set_moves(self, san_history: list[str]) -> None:
        rows = (len(san_history) + 1) // 2
        self.clearContents()
        self.clearSpans()
        self.setRowCount(max(rows, 1))
        if not san_history:
            self.setSpan(0, 0, 1, 3)
            item = QTableWidgetItem("No moves yet")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setForeground(QColor(theme.COLORS["text_muted"]))
            self.setItem(0, 0, item)
            self.setRowHeight(0, 46)
            return
        for row in range(rows):
            white = san_history[row * 2] if row * 2 < len(san_history) else ""
            black = san_history[row * 2 + 1] if row * 2 + 1 < len(san_history) else ""
            values = [str(row + 1), white, black]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if row == rows - 1 and value:
                    item.setBackground(QColor(theme.COLORS["wood_dark"]))
                self.setItem(row, column, item)
            self.setRowHeight(row, 38)
        if rows:
            self.scrollToBottom()


PIECE_SYMBOLS = {
    "P": "♙",
    "N": "♘",
    "B": "♗",
    "R": "♖",
    "Q": "♕",
    "K": "♔",
    "p": "♟",
    "n": "♞",
    "b": "♝",
    "r": "♜",
    "q": "♛",
    "k": "♚",
}


class CapturedPiecesWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(12)
        self.white_line = _CaptureRow("White captured")
        self.black_line = _CaptureRow("Black captured")
        self.layout.addWidget(self.white_line)
        self.layout.addWidget(self.black_line)

    def set_captures(self, captures: dict[str, list[str]]) -> None:
        self.white_line.set_pieces(captures["black"])
        self.black_line.set_pieces(captures["white"])


class _CaptureRow(QWidget):
    def __init__(self, title: str) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel(title)
        self.title.setObjectName("MutedLabel")
        self.pieces = QLabel("No captures yet")
        self.pieces.setStyleSheet(f"color: {theme.COLORS['ivory']}; font-size: 22px;")
        self.pieces.setMinimumHeight(34)
        layout.addWidget(self.title)
        layout.addStretch(1)
        layout.addWidget(self.pieces)

    def set_pieces(self, pieces: list[str]) -> None:
        if not pieces:
            self.pieces.setText("No captures yet")
            self.pieces.setStyleSheet(f"color: {theme.COLORS['text_muted']}; font-size: 13px;")
            return
        self.pieces.setText(" ".join(PIECE_SYMBOLS[piece] for piece in pieces))
        self.pieces.setStyleSheet(f"color: {theme.COLORS['ivory']}; font-size: 22px;")
