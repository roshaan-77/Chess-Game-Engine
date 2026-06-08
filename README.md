# Grandmaster Desk

Grandmaster Desk is a full Python rebuild of the original C++ OOP chess project. The old project demonstrated classes, inheritance, board state, movement counters, and console rendering in one large source file. This version separates the chess engine, controller layer, UI, assets, configuration, logging, and tests into a maintainable desktop application.

## Features

- Local two-player chess on the same machine
- PyQt6 desktop interface with main menu, game screen, pause dialog, credits, settings, captured pieces, move history, and end-game dialog
- Click-to-move and drag-and-drop board interaction
- Legal move indicators, selected piece highlighting, last move highlighting, and check highlighting
- Rule-complete standard chess via `python-chess`: legal moves, turn enforcement, pins, king safety, castling, en passant, promotion, check, checkmate, stalemate, threefold repetition claim, fifty-move rule, and insufficient material
- Autosave and resume through a JSON game snapshot
- Logging to the user profile for runtime diagnostics
- Extensible architecture for AI, networking, clocks, PGN/FEN import/export, profiles, themes, and replay

## Project Structure

```text
chess_app/
  chess_app/
    assets/
      pieces/
      sounds/
      fonts/
      icons/
    config/
    controllers/
    engine/
    models/
    ui/
    utils/
  tests/
  main.py
  requirements.txt
  README.md
```

## Setup

```bash
cd chess_app
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

On macOS/Linux, activate with `source .venv/bin/activate`.

## Tests

```bash
python -m pytest
```

The test suite covers illegal self-check prevention, castling, en passant, promotion, checkmate, stalemate, insufficient material, and fifty-move draw handling.

## Architecture

- `engine`: Owns board state, legal move validation, draw/checkmate detection, history, statistics, and serialization.
- `controllers`: Converts UI requests into safe engine commands and emits state changes.
- `ui`: Contains PyQt6 screens, board rendering, menus, HUD panels, dialogs, effects, and asset lookups.
- `models`: Stores settings and future domain models.
- `utils`: Logging and cross-cutting helpers.
- `assets`: SVG pieces and sound/font/icon locations.

## Future Extensions

The controller and engine API are intentionally stable so future modules can add AI opponents, multiplayer networking, chess clocks, PGN/FEN import and export, replay browsing, player profiles, and downloadable themes without rewriting the UI or rules layer.
