"""User-adjustable presentation settings."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AppSettings:
    board_theme: str = "walnut"
    sound_enabled: bool = True
    show_coordinates: bool = True
    fullscreen: bool = False
