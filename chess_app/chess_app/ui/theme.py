"""Visual design system for Grandmaster Desk."""

from __future__ import annotations

COLORS = {
    "bg_deep": "#120B07",
    "bg_panel": "#1B1009",
    "bg_panel_alt": "#25160D",
    "panel_brown": "#2B1A10",
    "wood_dark": "#6B4226",
    "wood_light": "#D7B98A",
    "wood_mid": "#A9784A",
    "ivory": "#F5E6C8",
    "text_main": "#F8EFD8",
    "text_muted": "#BFAE91",
    "gold": "#C89B3C",
    "gold_hover": "#E0B75A",
    "border": "#3A2A1E",
    "danger": "#B85C4A",
    "success": "#6FA36F",
}

BOARD_THEMES = {
    "Classic Wood": ("#D7B98A", "#6B4226"),
    "Walnut": ("#C6A06D", "#5A3521"),
    "Tournament": ("#E3D3B0", "#7C5A3A"),
    "Midnight": ("#B9A98D", "#2E3440"),
}

BOARD_LIGHT = COLORS["wood_light"]
BOARD_DARK = COLORS["wood_dark"]
CHECK = COLORS["danger"]
LEGAL = COLORS["success"]
TEXT = COLORS["text_main"]
MUTED = COLORS["text_muted"]


def app_stylesheet() -> str:
    c = COLORS
    return f"""
    QMainWindow, QWidget {{
        background-color: {c["bg_deep"]};
        color: {c["text_main"]};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 14px;
    }}
    QLabel {{
        background-color: transparent;
    }}
    QWidget#MenuScreen, QWidget#GameScreen {{
        background-color: {c["bg_deep"]};
    }}
    QWidget#PanelCard {{
        background-color: {c["bg_panel"]};
        border: 1px solid {c["border"]};
        border-radius: 12px;
    }}
    QWidget#Sidebar {{
        background-color: {c["bg_panel"]};
        border-left: 1px solid {c["border"]};
    }}
    QWidget#BoardFrame {{
        background-color: {c["bg_panel_alt"]};
        border: 2px solid {c["gold"]};
        border-radius: 14px;
    }}
    QLabel#TitleLabel {{
        color: {c["text_main"]};
        font-family: "Palatino Linotype", Georgia, serif;
        font-size: 58px;
        font-weight: 800;
    }}
    QLabel#SubtitleLabel {{
        color: {c["text_muted"]};
        font-size: 19px;
    }}
    QLabel#SectionHeader {{
        color: {c["gold"]};
        font-size: 20px;
        font-weight: 700;
    }}
    QLabel#MutedLabel {{
        color: {c["text_muted"]};
    }}
    QLabel#TurnLabel {{
        color: {c["text_main"]};
        font-family: "Palatino Linotype", Georgia, serif;
        font-size: 34px;
        font-weight: 800;
    }}
    QWidget#ClockActive {{
        background-color: {c["bg_panel_alt"]};
        border: 1px solid {c["gold"]};
        border-radius: 10px;
    }}
    QWidget#ClockInactive {{
        background-color: #120E0A;
        border: 1px solid {c["border"]};
        border-radius: 10px;
    }}
    QLabel#ClockName {{
        color: {c["text_main"]};
        font-size: 18px;
        font-weight: 800;
    }}
    QLabel#ClockValue {{
        color: {c["text_main"]};
        font-family: "Consolas", "Cascadia Mono", monospace;
        font-size: 25px;
        font-weight: 800;
    }}
    QWidget#ClockInactive QLabel#ClockName,
    QWidget#ClockInactive QLabel#ClockValue {{
        color: {c["text_muted"]};
    }}
    QPushButton {{
        background-color: {c["bg_panel_alt"]};
        color: {c["text_main"]};
        border: 1px solid {c["wood_dark"]};
        border-radius: 12px;
        padding: 14px 22px;
        font-size: 17px;
        font-weight: 600;
        min-height: 48px;
    }}
    QPushButton:hover {{
        background-color: #2A1E15;
        border-color: {c["gold"]};
        color: #FFFFFF;
    }}
    QPushButton:pressed {{
        background-color: #120D09;
        border-color: #8A6A2F;
    }}
    QPushButton:disabled {{
        background-color: #110D0A;
        border-color: {c["border"]};
        color: #6D6254;
    }}
    QPushButton#PrimaryButton {{
        background-color: {c["panel_brown"]};
        border: 1px solid {c["gold"]};
    }}
    QPushButton#MenuButton, QPushButton#PrimaryMenuButton {{
        min-height: 62px;
        font-size: 20px;
        border-radius: 14px;
    }}
    QPushButton#PrimaryMenuButton {{
        background-color: {c["panel_brown"]};
        border: 1px solid {c["gold"]};
    }}
    QPushButton#DangerButton:hover {{
        border-color: {c["danger"]};
        color: #FFE7DF;
    }}
    QTableWidget {{
        background-color: #120E0A;
        alternate-background-color: #1A130E;
        border: 1px solid {c["border"]};
        border-radius: 8px;
        gridline-color: {c["border"]};
        color: {c["text_main"]};
        font-size: 16px;
        selection-background-color: #3B2B19;
        selection-color: {c["text_main"]};
    }}
    QHeaderView::section {{
        background-color: {c["bg_panel_alt"]};
        color: {c["gold"]};
        border: 0px;
        border-bottom: 1px solid {c["border"]};
        padding: 7px;
        min-height: 32px;
        font-weight: 700;
    }}
    QComboBox {{
        background-color: {c["bg_panel_alt"]};
        border: 1px solid {c["wood_dark"]};
        border-radius: 8px;
        padding: 8px;
        color: {c["text_main"]};
    }}
    QCheckBox {{
        color: {c["text_main"]};
        spacing: 8px;
    }}
    QDialog {{
        background-color: {c["bg_panel"]};
    }}
    QScrollBar:vertical {{
        background: #100C09;
        width: 10px;
        margin: 0px;
    }}
    QScrollBar::handle:vertical {{
        background: {c["wood_dark"]};
        border-radius: 5px;
        min-height: 24px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {c["gold"]};
    }}
    QScrollArea {{
        background-color: transparent;
        border: 0px;
    }}
    """


APP_STYLESHEET = app_stylesheet()
