"""Application entry point for Grandmaster Desk."""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from chess_app.ui.main_window import MainWindow
from chess_app.utils.logging import configure_logging, log_exception


def main() -> int:
    configure_logging()
    app = QApplication(sys.argv)
    app.setApplicationName("Grandmaster Desk")
    app.setOrganizationName("OOP Chess Rebuild")
    try:
        window = MainWindow()
        window.show()
        return app.exec()
    except Exception as exc:  # pragma: no cover - final UI safety net
        log_exception("Fatal application error", exc)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
