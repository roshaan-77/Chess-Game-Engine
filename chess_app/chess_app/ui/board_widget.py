"""Interactive chessboard widget with click and drag controls."""

from __future__ import annotations

import chess
from PyQt6.QtCore import QPoint, QRect, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QInputDialog, QWidget

from chess_app.controllers.game_controller import GameController
from chess_app.models.settings import AppSettings
from chess_app.ui.assets import AssetManager
from chess_app.ui import theme


class ChessBoardWidget(QWidget):
    """Renders board state and translates mouse gestures into moves."""

    move_requested = pyqtSignal(int, int, object)

    def __init__(self, controller: GameController, assets: AssetManager) -> None:
        super().__init__()
        self.controller = controller
        self.assets = assets
        self.selected_square: int | None = None
        self.legal_targets: list[int] = []
        self.drag_square: int | None = None
        self.drag_position: QPoint | None = None
        self.last_move: tuple[int, int] | None = None
        self.settings = AppSettings()
        self.setMouseTracking(True)
        self.setMinimumSize(420, 420)

    def sizeHint(self) -> QSize:
        return QSize(720, 720)

    def set_last_move(self, from_square: int, to_square: int) -> None:
        self.last_move = (from_square, to_square)
        self.update()

    def apply_settings(self, settings: AppSettings) -> None:
        self.settings = settings
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        board_rect = self._board_rect()
        cell = board_rect.width() / 8
        self._paint_frame(painter, board_rect)
        self._paint_squares(painter, board_rect, cell)
        self._paint_highlights(painter, board_rect, cell)
        if self.settings.show_coordinates:
            self._paint_coordinates(painter, board_rect, cell)
        self._paint_pieces(painter, board_rect, cell)

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() != Qt.MouseButton.LeftButton:
            return
        square = self._square_at(event.position().toPoint())
        if square is None:
            return
        piece = self.controller.engine.piece_at(square)
        if self.selected_square is not None and square in self.legal_targets:
            self._request_move(self.selected_square, square)
            return
        if piece and piece.color == self.controller.engine.board.turn:
            self.selected_square = square
            self.legal_targets = self.controller.legal_targets(square)
            self.drag_square = square
            self.drag_position = event.position().toPoint()
        else:
            self.selected_square = None
            self.legal_targets = []
        self.update()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 - Qt API
        if self.drag_square is not None:
            self.drag_position = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() != Qt.MouseButton.LeftButton or self.drag_square is None:
            return
        target = self._square_at(event.position().toPoint())
        source = self.drag_square
        self.drag_square = None
        self.drag_position = None
        if target is not None and target in self.legal_targets:
            self._request_move(source, target)
        self.update()

    def _request_move(self, source: int, target: int) -> None:
        promotion = None
        if self.controller.engine.is_promotion_move(source, target):
            choice, ok = QInputDialog.getItem(self, "Promote pawn", "Choose piece", ["Queen", "Rook", "Bishop", "Knight"], 0, False)
            if not ok:
                return
            promotion = choice[0].lower()
        self.move_requested.emit(source, target, promotion)
        self.selected_square = None
        self.legal_targets = []
        self.update()

    def _paint_squares(self, painter: QPainter, board_rect: QRect, cell: float) -> None:
        light, dark = theme.BOARD_THEMES.get(self.settings.board_theme, theme.BOARD_THEMES["Classic Wood"])
        for rank in range(8):
            for file in range(8):
                is_light = (rank + file) % 2 == 0
                color = QColor(light if is_light else dark)
                rect = QRect(
                    int(board_rect.left() + file * cell),
                    int(board_rect.top() + (7 - rank) * cell),
                    int(cell + 1),
                    int(cell + 1),
                )
                painter.fillRect(rect, color)

    def _paint_highlights(self, painter: QPainter, board_rect: QRect, cell: float) -> None:
        if self.last_move and self.settings.highlight_last_move:
            for square in self.last_move:
                painter.fillRect(self._rect_for_square(square, board_rect, cell), QColor(200, 155, 60, 78))
        if self.selected_square is not None:
            painter.fillRect(self._rect_for_square(self.selected_square, board_rect, cell), QColor(245, 230, 200, 96))
        for square in self.legal_targets if self.settings.show_legal_moves else []:
            rect = self._rect_for_square(square, board_rect, cell)
            piece = self.controller.engine.piece_at(square)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(111, 163, 111, 170))
            center = rect.center()
            radius = max(7, int(cell * (0.11 if piece is None else 0.38)))
            if piece is None:
                painter.drawEllipse(center, radius, radius)
            else:
                pen = QPen(QColor(theme.COLORS["danger"]), max(4, int(cell * 0.05)))
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(center, radius, radius)
        if self.controller.engine.board.is_check():
            king_square = self.controller.engine.board.king(self.controller.engine.board.turn)
            if king_square is not None:
                painter.fillRect(self._rect_for_square(king_square, board_rect, cell), QColor(184, 92, 74, 130))

    def _paint_coordinates(self, painter: QPainter, board_rect: QRect, cell: float) -> None:
        painter.setPen(QColor(34, 28, 21, 180))
        font = painter.font()
        font.setPointSize(max(8, int(cell * 0.12)))
        font.setBold(True)
        painter.setFont(font)
        for file in range(8):
            painter.drawText(int(board_rect.left() + file * cell + 6), int(board_rect.bottom() - 8), chess.FILE_NAMES[file])
        for rank in range(8):
            painter.drawText(int(board_rect.left() + 6), int(board_rect.top() + (7 - rank) * cell + 18), str(rank + 1))

    def _paint_frame(self, painter: QPainter, board_rect: QRect) -> None:
        frame = board_rect.adjusted(-12, -12, 12, 12)
        painter.fillRect(frame, QColor(theme.COLORS["bg_panel_alt"]))
        painter.setPen(QPen(QColor(theme.COLORS["gold"]), 2))
        painter.drawRoundedRect(frame, 10, 10)

    def _paint_pieces(self, painter: QPainter, board_rect: QRect, cell: float) -> None:
        for square, piece in self.controller.engine.board.piece_map().items():
            if square == self.drag_square:
                continue
            self._draw_piece(painter, piece.symbol(), self._rect_for_square(square, board_rect, cell), cell)
        if self.drag_square is not None and self.drag_position is not None:
            piece = self.controller.engine.piece_at(self.drag_square)
            if piece:
                size = int(cell * 0.92)
                rect = QRect(self.drag_position.x() - size // 2, self.drag_position.y() - size // 2, size, size)
                self._draw_piece(painter, piece.symbol(), rect, cell)

    def _draw_piece(self, painter: QPainter, symbol: str, rect: QRect, cell: float) -> None:
        path = self.assets.piece_path(symbol)
        renderer = QSvgRenderer(str(path))
        margin = int(cell * 0.08)
        renderer.render(
            painter,
            QRectF(
                rect.left() + margin,
                rect.top() + margin,
                rect.width() - margin * 2,
                rect.height() - margin * 2,
            ),
        )

    def _board_rect(self) -> QRect:
        side = min(self.width(), self.height()) - 20
        side -= side % 8
        return QRect((self.width() - side) // 2, (self.height() - side) // 2, side, side)

    def _square_at(self, point: QPoint) -> int | None:
        rect = self._board_rect()
        if not rect.contains(point):
            return None
        cell = rect.width() / 8
        file = int((point.x() - rect.left()) / cell)
        rank = 7 - int((point.y() - rect.top()) / cell)
        if 0 <= file < 8 and 0 <= rank < 8:
            return chess.square(file, rank)
        return None

    @staticmethod
    def _rect_for_square(square: int, board_rect: QRect, cell: float) -> QRect:
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        return QRect(
            int(board_rect.left() + file * cell),
            int(board_rect.top() + (7 - rank) * cell),
            int(cell + 1),
            int(cell + 1),
        )
