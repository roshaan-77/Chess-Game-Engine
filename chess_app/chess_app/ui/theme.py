"""Modern visual design tokens for the application."""

BOARD_LIGHT = "#d9c39a"
BOARD_DARK = "#7f5539"
BOARD_LIGHT_ALT = "#e8d7b4"
ACCENT = "#2f80ed"
ACCENT_SOFT = "#b7d5ff"
CHECK = "#d94841"
LEGAL = "#2f9e44"
PANEL = "#15191f"
PANEL_2 = "#20262e"
TEXT = "#f4f1ea"
MUTED = "#aeb6c2"

APP_STYLESHEET = f"""
QMainWindow, QWidget {{
    background: #101318;
    color: {TEXT};
    font-family: Segoe UI, Inter, Arial;
    font-size: 14px;
}}
QPushButton {{
    background: #242b34;
    color: {TEXT};
    border: 1px solid #323b46;
    border-radius: 6px;
    padding: 10px 14px;
}}
QPushButton:hover {{
    background: #2f3945;
    border-color: {ACCENT};
}}
QPushButton:pressed {{
    background: #1b222b;
}}
QLabel#Title {{
    font-size: 34px;
    font-weight: 700;
}}
QLabel#Subtitle {{
    color: {MUTED};
    font-size: 15px;
}}
QListWidget, QTextEdit {{
    background: {PANEL_2};
    border: 1px solid #303946;
    border-radius: 6px;
    padding: 8px;
}}
QDialog {{
    background: {PANEL};
}}
"""
