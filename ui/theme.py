"""
SawIt (Saw it) — Modern Design System, Typography & FontAwesome Icon Helper
- Large / Heading Font: Space Grotesk
- Small / Body & UI Controls Font: Bricolage Grotesque
- Icons: FontAwesome 6 via qtawesome
- Polished custom QSS for Dropdowns (QComboBox), ScrollBars, SpinBoxes, CheckBoxes, and Tables
"""
from pathlib import Path
from typing import Optional

import qtawesome as qta
from PySide6.QtGui import QFont, QFontDatabase, QIcon

from core.config import BASE_DIR
from core.logger import get_logger

logger = get_logger()

FONTS_DIR = BASE_DIR / "assets" / "fonts"
ICONS_DIR = BASE_DIR / "assets" / "icons"

HEADING_FONT_FAMILY = "Space Grotesk"
BODY_FONT_FAMILY = "Bricolage Grotesque"


def load_custom_fonts() -> tuple[str, str]:
    """Load Space Grotesk and Bricolage Grotesque TTF files into QFontDatabase."""
    global HEADING_FONT_FAMILY, BODY_FONT_FAMILY

    sg_path = FONTS_DIR / "SpaceGrotesk.ttf"
    bg_path = FONTS_DIR / "BricolageGrotesque.ttf"

    if sg_path.exists():
        font_id = QFontDatabase.addApplicationFont(str(sg_path))
        if font_id != -1:
            fams = QFontDatabase.applicationFontFamilies(font_id)
            if fams:
                HEADING_FONT_FAMILY = fams[0]

    if bg_path.exists():
        font_id = QFontDatabase.addApplicationFont(str(bg_path))
        if font_id != -1:
            fams = QFontDatabase.applicationFontFamilies(font_id)
            if fams:
                BODY_FONT_FAMILY = fams[0]

    logger.info(
        f"Loaded Typography -> Heading: '{HEADING_FONT_FAMILY}', Body: '{BODY_FONT_FAMILY}'"
    )
    return HEADING_FONT_FAMILY, BODY_FONT_FAMILY


def heading_font(size_px: int = 18, weight: QFont.Weight = QFont.Weight.Bold) -> QFont:
    font = QFont(HEADING_FONT_FAMILY)
    font.setPixelSize(size_px)
    font.setWeight(weight)
    return font


def body_font(size_px: int = 13, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    font = QFont(BODY_FONT_FAMILY)
    font.setPixelSize(size_px)
    font.setWeight(weight)
    return font


def fa_icon(name: str, color: str = "#10b981", scale_factor: float = 1.0) -> QIcon:
    """Safely return a FontAwesome 6 / 5 icon via qtawesome."""
    try:
        return qta.icon(name, color=color, scale_factor=scale_factor)
    except Exception:
        try:
            fallback = name.replace("fa6s.", "fa5s.").replace("fa6b.", "fa5b.")
            return qta.icon(fallback, color=color, scale_factor=scale_factor)
        except Exception:
            return QIcon()


def build_stylesheet(theme: str = "dark") -> str:
    """
    Generate complete modern QSS with Space Grotesk for large headings,
    Bricolage Grotesque for body/small text, and custom SVG dropdown/scrollbar/checkbox controls.
    """
    chev_down = (ICONS_DIR / "chevron-down.svg").as_posix()
    chev_up = (ICONS_DIR / "chevron-up.svg").as_posix()
    check_svg = (ICONS_DIR / "check.svg").as_posix()

    if theme == "light":
        bg_main = "#f4f7fb"
        bg_card = "#ffffff"
        bg_alt = "#f8fafc"
        bg_input = "#ffffff"
        bg_hover = "#eef2f6"
        text_main = "#0f172a"
        text_muted = "#64748b"
        border_col = "#cbd5e1"
        border_subtle = "#e2e8f0"
        accent_green = "#059669"
        accent_green_light = "#10b981"
        accent_amber = "#d97706"
        scroll_track = "#f1f5f9"
        scroll_thumb = "#cbd5e1"
        scroll_thumb_hover = "#94a3b8"
        table_header_bg = "#f1f5f9"
        table_header_fg = "#0f172a"
        sel_bg = "rgba(16, 185, 129, 0.14)"
    else:
        bg_main = "#0b1120"
        bg_card = "#131c31"
        bg_alt = "#17223b"
        bg_input = "#17223b"
        bg_hover = "#1e2d4d"
        text_main = "#f1f5f9"
        text_muted = "#94a3b8"
        border_col = "#293856"
        border_subtle = "#1e293b"
        accent_green = "#10b981"
        accent_green_light = "#34d399"
        accent_amber = "#f59e0b"
        scroll_track = "#0f172a"
        scroll_thumb = "#334155"
        scroll_thumb_hover = "#10b981"
        table_header_bg = "#17223b"
        table_header_fg = "#fbbf24"
        sel_bg = "rgba(16, 185, 129, 0.20)"

    return f"""
/* ================= BASE & TYPOGRAPHY ================= */
QMainWindow, QDialog, QWidget {{
    background-color: {bg_main};
    color: {text_main};
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
}}

QLabel {{
    background: transparent;
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
}}

/* Large Text / Headings use Space Grotesk */
QLabel#BrandTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 26px;
    font-weight: 700;
    color: {accent_green};
    letter-spacing: -0.5px;
}}

QLabel#DropTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 19px;
    font-weight: 700;
    color: {accent_green};
    letter-spacing: -0.3px;
}}

QLabel#SectionHeading {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 16px;
    font-weight: 700;
}}

/* ================= GROUPBOX & CARDS ================= */
QGroupBox {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 14px;
    font-weight: 700;
    background-color: {bg_card};
    border: 1px solid {border_col};
    border-radius: 10px;
    margin-top: 14px;
    padding: 16px 12px 12px 12px;
    color: {accent_green};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
}}

QFrame#ControlCard {{
    background-color: {bg_card};
    border: 1px solid {border_col};
    border-radius: 12px;
}}

/* ================= TABS ================= */
QTabWidget::pane {{
    border: 1px solid {border_col};
    border-radius: 10px;
    background-color: {bg_card};
    top: -1px;
}}
QTabBar::tab {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 600;
    background-color: {bg_alt};
    color: {text_muted};
    padding: 9px 18px;
    margin-right: 6px;
    border: 1px solid {border_col};
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}}
QTabBar::tab:hover {{
    color: {text_main};
    background-color: {bg_hover};
}}
QTabBar::tab:selected {{
    background-color: {accent_green};
    color: #ffffff;
    border-color: {accent_green};
}}

/* ================= BUTTONS ================= */
QPushButton {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 600;
    background-color: {bg_input};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 7px 14px;
}}
QPushButton:hover {{
    background-color: {bg_hover};
    border-color: {accent_green};
}}
QPushButton:pressed {{
    background-color: {sel_bg};
}}
QPushButton:disabled {{
    background-color: {bg_alt};
    color: {text_muted};
    border-color: {border_subtle};
}}

QPushButton#PrimaryStartButton {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 14px;
    font-weight: 700;
    background-color: #10b981;
    color: #06120e;
    border: none;
    border-radius: 8px;
    padding: 8px 22px;
}}
QPushButton#PrimaryStartButton:hover {{
    background-color: #34d399;
}}
QPushButton#PrimaryStartButton:disabled {{
    background-color: #334155;
    color: #64748b;
}}

/* ================= DROPDOWN (QComboBox) ================= */
QComboBox {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 500;
    background-color: {bg_input};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 6px 32px 6px 12px;
    min-height: 22px;
}}
QComboBox:hover {{
    border-color: {accent_green};
}}
QComboBox:focus {{
    border: 1.5px solid {accent_green};
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid {border_subtle};
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background: transparent;
}}
QComboBox::down-arrow {{
    image: url({chev_down});
    width: 14px;
    height: 14px;
}}
QComboBox QAbstractItemView {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    background-color: {bg_card};
    color: {text_main};
    border: 1px solid {accent_green};
    border-radius: 8px;
    padding: 4px;
    selection-background-color: {accent_green};
    selection-color: #ffffff;
    outline: 0px;
}}

/* ================= SPINBOX & LINEEDIT ================= */
QSpinBox, QDoubleSpinBox, QLineEdit {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 500;
    background-color: {bg_input};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 5px 28px 5px 10px;
    min-height: 22px;
}}
QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{
    border-color: {accent_green};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid {border_subtle};
    border-bottom: 1px solid {border_subtle};
    border-top-right-radius: 8px;
    background: transparent;
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 22px;
    border-left: 1px solid {border_subtle};
    border-bottom-right-radius: 8px;
    background: transparent;
}}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
    image: url({chev_up});
    width: 10px;
    height: 10px;
}}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    image: url({chev_down});
    width: 10px;
    height: 10px;
}}

/* ================= CHECKBOX ================= */
QCheckBox {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 500;
    spacing: 8px;
    color: {text_main};
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1.5px solid {border_col};
    background-color: {bg_input};
}}
QCheckBox::indicator:hover {{
    border-color: {accent_green};
}}
QCheckBox::indicator:checked {{
    background-color: {accent_green};
    border-color: {accent_green};
    image: url({check_svg});
}}

/* ================= TABLE & HEADERS ================= */
QTableWidget {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    background-color: {bg_card};
    alternate-background-color: {bg_alt};
    color: {text_main};
    gridline-color: {border_subtle};
    border: 1px solid {border_col};
    border-radius: 8px;
    selection-background-color: {sel_bg};
    selection-color: {text_main};
    outline: 0;
}}
QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid {border_subtle};
}}
QHeaderView::section {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 12px;
    font-weight: 700;
    background-color: {table_header_bg};
    color: {table_header_fg};
    padding: 9px 10px;
    border: none;
    border-right: 1px solid {border_subtle};
    border-bottom: 2px solid {border_col};
}}
QTableCornerButton::section {{
    background-color: {table_header_bg};
    border: none;
}}

/* ================= MODERN SLIM SCROLLBARS ================= */
QScrollBar:vertical {{
    background: {scroll_track};
    width: 10px;
    margin: 2px 2px 2px 0px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background: {scroll_thumb};
    min-height: 28px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{
    background: {scroll_thumb_hover};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
    background: none;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
}}

QScrollBar:horizontal {{
    background: {scroll_track};
    height: 10px;
    margin: 0px 2px 2px 2px;
    border-radius: 5px;
}}
QScrollBar::handle:horizontal {{
    background: {scroll_thumb};
    min-width: 28px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {scroll_thumb_hover};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
    background: none;
}}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: none;
}}

/* ================= PROGRESS BAR & LOGS ================= */
QProgressBar {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 11px;
    font-weight: 700;
    background-color: {bg_alt};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 7px;
    text-align: center;
}}
QProgressBar::chunk {{
    background-color: {accent_green};
    border-radius: 6px;
}}

QPlainTextEdit {{
    background-color: #090e1a;
    color: #34d399;
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 8px;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 12px;
}}
"""
