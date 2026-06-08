"""Regression tests for official chess rules and game outcomes."""

import chess
import pytest

from chess_app.engine import ChessEngine
from chess_app.engine.game_engine import IllegalMoveError


def sq(name: str) -> int:
    return chess.parse_square(name)


def test_rejects_self_check_move() -> None:
    engine = ChessEngine("4k3/8/8/8/8/8/4r3/4K2R w K - 0 1")
    with pytest.raises(IllegalMoveError):
        engine.make_move(sq("h1"), sq("h8"))


def test_castling_kingside() -> None:
    engine = ChessEngine("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    result = engine.make_move(sq("e1"), sq("g1"))
    assert result.is_castling
    assert engine.board.piece_at(sq("g1")).symbol() == "K"
    assert engine.board.piece_at(sq("f1")).symbol() == "R"


def test_en_passant_capture() -> None:
    engine = ChessEngine()
    for uci in ["e2e4", "a7a6", "e4e5", "d7d5"]:
        engine.board.push_uci(uci)
        engine._san_history.append(uci)
    result = engine.make_move(sq("e5"), sq("d6"))
    assert result.is_en_passant
    assert engine.board.piece_at(sq("d5")) is None


def test_promotion_choice() -> None:
    engine = ChessEngine("4k3/P7/8/8/8/8/8/4K3 w - - 0 1")
    result = engine.make_move(sq("a7"), sq("a8"), "n")
    assert result.is_promotion
    assert engine.board.piece_at(sq("a8")).symbol() == "N"


def test_fools_mate_checkmate() -> None:
    engine = ChessEngine()
    for uci in ["f2f3", "e7e5", "g2g4"]:
        engine.board.push_uci(uci)
    result = engine.make_move(sq("d8"), sq("h4"))
    assert "Checkmate" in result.game_status
    assert engine.result() == "0-1"


def test_stalemate() -> None:
    engine = ChessEngine("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
    assert engine.is_game_over()
    assert engine.status_text() == "Draw - stalemate"


def test_insufficient_material() -> None:
    engine = ChessEngine("8/8/8/8/8/8/4k3/4K3 w - - 0 1")
    assert engine.is_game_over()
    assert engine.status_text() == "Draw - insufficient material"


def test_fifty_move_rule_claimable() -> None:
    engine = ChessEngine("8/8/8/8/8/8/4k3/R3K3 w Q - 100 80")
    assert "fifty-move" in engine.status_text()
