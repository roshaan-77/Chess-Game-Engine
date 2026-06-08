"""Rule-complete chess engine facade.

The app owns serialization, move history, game statistics, and UI-facing
queries. Official move legality is delegated to python-chess, a mature rules
library that covers standard chess edge cases including pins, king safety,
castling, en passant, promotion, draw claims, and repetition.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Iterable

import chess


PIECE_NAMES = {
    chess.PAWN: "Pawn",
    chess.KNIGHT: "Knight",
    chess.BISHOP: "Bishop",
    chess.ROOK: "Rook",
    chess.QUEEN: "Queen",
    chess.KING: "King",
}


@dataclass(frozen=True)
class MoveResult:
    """Immutable description of an accepted move."""

    uci: str
    san: str
    from_square: int
    to_square: int
    piece_symbol: str
    captured_symbol: str | None
    is_castling: bool
    is_en_passant: bool
    is_promotion: bool
    promotion: str | None
    fen_after: str
    game_status: str


@dataclass(frozen=True)
class GameSnapshot:
    """Serializable state used by save/load and future replay support."""

    fen: str
    move_stack: list[str]
    san_history: list[str]
    created_at: str
    updated_at: str
    result: str
    status: str
    statistics: dict[str, int | str] = field(default_factory=dict)


class IllegalMoveError(ValueError):
    """Raised when a requested move is not legal in the current position."""


class ChessEngine:
    """Owns game state and exposes a stable API to controllers and UI."""

    def __init__(self, fen: str | None = None) -> None:
        self._board = chess.Board(fen) if fen else chess.Board()
        self._created_at = datetime.now(timezone.utc)
        self._san_history: list[str] = []

    @property
    def board(self) -> chess.Board:
        return self._board

    @property
    def turn_name(self) -> str:
        return "White" if self._board.turn == chess.WHITE else "Black"

    @property
    def san_history(self) -> list[str]:
        return list(self._san_history)

    def reset(self) -> None:
        self._board.reset()
        self._created_at = datetime.now(timezone.utc)
        self._san_history.clear()

    def load_fen(self, fen: str) -> None:
        self._board.set_fen(fen)
        self._san_history.clear()

    def piece_at(self, square: int) -> chess.Piece | None:
        return self._board.piece_at(square)

    def legal_moves_from(self, square: int) -> list[int]:
        return sorted(move.to_square for move in self._board.legal_moves if move.from_square == square)

    def legal_uci_moves_from(self, square: int) -> list[str]:
        return sorted(move.uci() for move in self._board.legal_moves if move.from_square == square)

    def is_promotion_move(self, from_square: int, to_square: int) -> bool:
        piece = self._board.piece_at(from_square)
        if piece is None or piece.piece_type != chess.PAWN:
            return False
        rank = chess.square_rank(to_square)
        return rank in (0, 7)

    def make_move(self, from_square: int, to_square: int, promotion: str | None = None) -> MoveResult:
        promotion_piece = self._promotion_value(promotion)
        move = chess.Move(from_square, to_square, promotion=promotion_piece)
        if move not in self._board.legal_moves:
            raise IllegalMoveError(f"Illegal move: {move.uci()}")

        moving_piece = self._board.piece_at(from_square)
        captured = self._captured_piece_for(move)
        san = self._board.san(move)
        is_castling = self._board.is_castling(move)
        is_en_passant = self._board.is_en_passant(move)
        self._board.push(move)
        self._san_history.append(san)
        return MoveResult(
            uci=move.uci(),
            san=san,
            from_square=from_square,
            to_square=to_square,
            piece_symbol=moving_piece.symbol() if moving_piece else "",
            captured_symbol=captured.symbol() if captured else None,
            is_castling=is_castling,
            is_en_passant=is_en_passant,
            is_promotion=move.promotion is not None,
            promotion=PIECE_NAMES.get(move.promotion, None) if move.promotion else None,
            fen_after=self._board.fen(),
            game_status=self.status_text(),
        )

    def undo(self) -> None:
        if self._board.move_stack:
            self._board.pop()
        if self._san_history:
            self._san_history.pop()

    def legal_moves(self) -> Iterable[chess.Move]:
        return self._board.legal_moves

    def is_game_over(self) -> bool:
        return self._board.is_game_over(claim_draw=True)

    def result(self) -> str:
        return self._board.result(claim_draw=True)

    def status_text(self) -> str:
        board = self._board
        if board.is_checkmate():
            winner = "Black" if board.turn == chess.WHITE else "White"
            return f"Checkmate - {winner} wins"
        if board.is_stalemate():
            return "Draw - stalemate"
        if board.is_insufficient_material():
            return "Draw - insufficient material"
        if board.is_fivefold_repetition() or board.can_claim_threefold_repetition():
            return "Draw - repetition"
        if board.is_seventyfive_moves() or board.can_claim_fifty_moves():
            return "Draw - fifty-move rule"
        if board.is_check():
            return f"{self.turn_name} is in check"
        return f"{self.turn_name} to move"

    def captured_pieces(self) -> dict[str, list[str]]:
        """Return captured pieces grouped by color captured."""

        starting = {"white": list("PPPPPPPPRNBQKBNR"), "black": list("pppppppprnbqkbnr")}
        current = {"white": [], "black": []}
        for piece in self._board.piece_map().values():
            current["white" if piece.color == chess.WHITE else "black"].append(piece.symbol())
        captured: dict[str, list[str]] = {"white": [], "black": []}
        for color in ("white", "black"):
            remaining = current[color][:]
            for symbol in starting[color]:
                if symbol in remaining:
                    remaining.remove(symbol)
                else:
                    captured[color].append(symbol)
        return captured

    def snapshot(self) -> GameSnapshot:
        now = datetime.now(timezone.utc).isoformat()
        return GameSnapshot(
            fen=self._board.fen(),
            move_stack=[move.uci() for move in self._board.move_stack],
            san_history=self.san_history,
            created_at=self._created_at.isoformat(),
            updated_at=now,
            result=self.result(),
            status=self.status_text(),
            statistics=self.statistics(),
        )

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.snapshot().__dict__, indent=2), encoding="utf-8")

    def load(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        self._board.reset()
        self._san_history = []
        for uci in data.get("move_stack", []):
            move = chess.Move.from_uci(uci)
            if move not in self._board.legal_moves:
                raise IllegalMoveError(f"Saved game contains illegal move: {uci}")
            self._san_history.append(self._board.san(move))
            self._board.push(move)

    def statistics(self) -> dict[str, int | str]:
        captures = self.captured_pieces()
        return {
            "plies": len(self._board.move_stack),
            "full_moves": self._board.fullmove_number,
            "white_captures": len(captures["black"]),
            "black_captures": len(captures["white"]),
            "status": self.status_text(),
            "result": self.result(),
        }

    def _captured_piece_for(self, move: chess.Move) -> chess.Piece | None:
        if self._board.is_en_passant(move):
            offset = -8 if self._board.turn == chess.WHITE else 8
            return self._board.piece_at(move.to_square + offset)
        return self._board.piece_at(move.to_square)

    @staticmethod
    def _promotion_value(promotion: str | None) -> int | None:
        if promotion is None:
            return None
        lookup = {"q": chess.QUEEN, "r": chess.ROOK, "b": chess.BISHOP, "n": chess.KNIGHT}
        try:
            return lookup[promotion.lower()[0]]
        except (KeyError, IndexError) as exc:
            raise IllegalMoveError(f"Invalid promotion piece: {promotion}") from exc
