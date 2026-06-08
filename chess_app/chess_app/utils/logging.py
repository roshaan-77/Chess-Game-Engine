"""Logging setup for desktop diagnostics."""

from __future__ import annotations

import logging
from pathlib import Path


def configure_logging() -> None:
    log_dir = Path.home() / ".grandmaster_desk"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "app.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def log_exception(message: str, exc: Exception) -> None:
    logging.getLogger("grandmaster_desk").exception("%s: %s", message, exc)
