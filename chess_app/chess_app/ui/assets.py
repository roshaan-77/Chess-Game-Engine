"""Asset lookup and lightweight sound management."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QSoundEffect


class AssetManager:
    """Centralizes piece, sound, font, theme, and icon paths."""

    def __init__(self) -> None:
        self.root = Path(__file__).resolve().parents[1] / "assets"
        self.pieces = self.root / "pieces"
        self.sounds = self.root / "sounds"
        self._effects: dict[str, QSoundEffect] = {}

    def piece_path(self, symbol: str) -> Path:
        color = "white" if symbol.isupper() else "black"
        names = {"p": "pawn", "n": "knight", "b": "bishop", "r": "rook", "q": "queen", "k": "king"}
        return self.pieces / f"{color}_{names[symbol.lower()]}.svg"

    def play(self, name: str, enabled: bool = True) -> None:
        if not enabled:
            return
        path = self.sounds / f"{name}.wav"
        if not path.exists():
            return
        effect = self._effects.get(name)
        if effect is None:
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(str(path)))
            effect.setVolume(0.35)
            self._effects[name] = effect
        effect.play()
