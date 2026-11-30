"""
SawIt (Saw it) v2.0 — ArtCraft-Inspired Obsidian Design System & Typography
- Large / Heading Font: Space Grotesk (Static Regular, Medium, SemiBold, Bold TTFs)
- Small / Body & UI Controls Font: Bricolage Grotesque (Static Regular, Medium, SemiBold, Bold TTFs)
- Icons: FontAwesome 6 via qtawesome
- Aesthetic: Inspired by app.getartcraft.com (Deep Obsidian Charcoal #0e0f12, Left Sidebar #14161a,
  Bento Tool Cards #17191e with #262932 1px borders, colored icon badges, and high-contrast white CTA buttons)
"""
from pathlib import Path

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
    """
    Load static weight TTF files for Space Grotesk and Bricolage Grotesque into QFontDatabase.
    """
    global HEADING_FONT_FAMILY, BODY_FONT_FAMILY

    if FONTS_DIR.exists():
        for ttf_file in sorted(FONTS_DIR.glob("*.ttf")):
            font_id = QFontDatabase.addApplicationFont(str(ttf_file))
            if font_id != -1:
                fams = QFontDatabase.applicationFontFamilies(font_id)
                if fams:
                    fam_name = fams[0]
                    if "Space" in fam_name:
                        HEADING_FONT_FAMILY = fam_name
                    elif "Bricolage" in fam_name:
                        BODY_FONT_FAMILY = fam_name

    logger.info(
        f"Loaded Crisp Static Typography -> Heading: '{HEADING_FONT_FAMILY}', Body: '{BODY_FONT_FAMILY}'"
    )
    return HEADING_FONT_FAMILY, BODY_FONT_FAMILY


def apply_crisp_app_font(app) -> None:
    """Apply crisp antialiased base font to QApplication."""
    font = QFont(BODY_FONT_FAMILY, 10)
    font.setWeight(QFont.Weight.Medium)
    font.setStyleStrategy(
        QFont.StyleStrategy.PreferAntialias | QFont.StyleStrategy.PreferQuality
    )
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    app.setFont(font)


def fa_icon(name: str, color: str = "#10b981", scale_factor: float = 1.0) -> QIcon:
    """Safely return a crisp FontAwesome 6 / 5 vector icon via qtawesome."""
    try:
        return qta.icon(name, color=color, scale_factor=scale_factor)
    except Exception:
        try:
            fallback = name.replace("fa6s.", "fa5s.").replace("fa6b.", "fa5b.")
            return qta.icon(fallback, color=color, scale_factor=scale_factor)
        except Exception:
            return QIcon()


def configure_combo_no_elide(combo) -> None:
    """
    Ensure a QComboBox and its dropdown popup menu NEVER truncate or elide text with '...'.
    """
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QComboBox

    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    view = combo.view()
    if view is not None:
        view.setTextElideMode(Qt.TextElideMode.ElideNone)

    fm = combo.fontMetrics()
    max_text_w = 0
    for i in range(combo.count()):
        w = fm.horizontalAdvance(combo.itemText(i))
        if w > max_text_w:
            max_text_w = w

    if max_text_w > 0:
        total_w = max_text_w + 68
        if view is not None:
            view.setMinimumWidth(total_w)
        if combo.minimumWidth() < total_w:
            combo.setMinimumWidth(total_w)


def build_stylesheet(theme: str = "dark") -> str:
    """
    Generate ArtCraft-inspired Obsidian Charcoal / Light QSS with Left Sidebar,
    Bento Tool Cards, Space Grotesk headings, and Bricolage Grotesque body controls.
    """
    chev_down = (ICONS_DIR / "chevron-down.svg").as_posix()
    chev_up = (ICONS_DIR / "chevron-up.svg").as_posix()
    chk_checked = (ICONS_DIR / "checkbox-checked.svg").as_posix()
    chk_hover = (ICONS_DIR / "checkbox-hover.svg").as_posix()
    chk_unchecked = (
        ICONS_DIR / ("checkbox-unchecked-light.svg" if theme == "light" else "checkbox-unchecked-dark.svg")
    ).as_posix()

    if theme == "light":
        bg_main = "#f4f5f7"
        bg_sidebar = "#ffffff"
        bg_card = "#ffffff"
        bg_section = "#f8fafc"
        bg_alt = "#f1f5f9"
        bg_input = "#ffffff"
        bg_hover = "#eef2f6"
        nav_active_bg = "#e2e8f0"
        text_main = "#090a0f"
        text_muted = "#64748b"
        border_col = "#e2e8f0"
        border_subtle = "#f1f5f9"
        accent_green = "#059669"
        accent_amber = "#d97706"
        scroll_track = "#f1f5f9"
        scroll_thumb = "#cbd5e1"
        scroll_thumb_hover = "#059669"
        table_header_bg = "#f8fafc"
        table_header_fg = "#0f172a"
        sel_bg = "rgba(16, 185, 129, 0.14)"
        tab_active_bg = "#059669"
        cta_bg = "#090a0f"
        cta_fg = "#ffffff"
    else:
        # ArtCraft Obsidian Charcoal Dark Palette
        bg_main = "#0d0e11"
        bg_sidebar = "#131519"
        bg_card = "#17191f"
        bg_section = "#17191f"
        bg_alt = "#1b1e26"
        bg_input = "#1c1f27"
        bg_hover = "#232731"
        nav_active_bg = "#232731"
        text_main = "#f4f4f6"
        text_muted = "#8e929f"
        border_col = "#262934"
        border_subtle = "#1e2029"
        accent_green = "#10b981"
        accent_amber = "#f59e0b"
        scroll_track = "#131519"
        scroll_thumb = "#2e3240"
        scroll_thumb_hover = "#10b981"
        table_header_bg = "#17191f"
        table_header_fg = "#e4e4e7"
        sel_bg = "rgba(16, 185, 129, 0.22)"
        tab_active_bg = "#059669"
        cta_bg = "#ffffff"
        cta_fg = "#090a0f"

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
    font-size: 13px;
}}

/* ================= ARTCRAFT LEFT SIDEBAR ================= */
QFrame#ArtCraftSidebar {{
    background-color: {bg_sidebar};
    border-right: 1px solid {border_col};
}}

QFrame#ArtCraftTopBar {{
    background-color: {bg_main};
    border-bottom: 1px solid {border_col};
}}

QLabel#SidebarSectionLabel {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 11px;
    font-weight: 700;
    color: {text_muted};
    letter-spacing: 1.4px;
    padding: 10px 10px 3px 10px;
}}

QPushButton#SidebarNavBtn {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 500;
    color: {text_muted};
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 8px 12px;
    text-align: left;
}}
QPushButton#SidebarNavBtn:hover {{
    background-color: {bg_hover};
    color: {text_main};
}}
QPushButton#SidebarNavBtn[active="true"] {{
    background-color: {nav_active_bg};
    color: {text_main};
    font-weight: 700;
    border-left: 3px solid {accent_green};
}}

QPushButton#SidebarWhiteCTA {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.8px;
    background-color: {cta_bg};
    color: {cta_fg};
    border: none;
    border-radius: 7px;
    padding: 10px 14px;
}}
QPushButton#SidebarWhiteCTA:hover {{
    background-color: #10b981;
    color: #05110d;
}}

/* ================= ARTCRAFT HERO & BENTO CARDS ================= */
QLabel#HeroHeadline {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 30px;
    font-weight: 700;
    color: {text_main};
    letter-spacing: -0.6px;
}}

QLabel#HeroSubtitle {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 14px;
    color: {text_muted};
}}

QFrame#ArtCraftBentoCard {{
    background-color: {bg_card};
    border: 1px solid {border_col};
    border-radius: 10px;
}}
QFrame#ArtCraftBentoCard:hover {{
    background-color: {bg_hover};
    border: 1px solid {accent_green};
}}

QLabel#BentoCardTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 14px;
    font-weight: 700;
    color: {text_main};
    letter-spacing: 0.6px;
}}

QLabel#BentoCardDesc {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 12px;
    color: {text_muted};
    line-height: 1.4;
}}

QFrame#BentoArrowBox {{
    background-color: transparent;
    border: 1px solid {border_col};
    border-radius: 6px;
}}

/* ================= HEADINGS & MODERN CARDS ================= */
QLabel#BrandTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: {text_main};
}}

QLabel#DropTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 18px;
    font-weight: 700;
    color: {accent_green};
}}

QLabel#CardHeaderTitle {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: {text_main};
}}

QLabel#SectionHeading {{
    font-family: '{HEADING_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 16px;
    font-weight: 700;
}}

QFrame#ControlCard {{
    background-color: {bg_card};
    border: 1px solid {border_col};
    border-radius: 10px;
}}

QFrame#SettingsCard {{
    background-color: {bg_section};
    border: 1px solid {border_col};
    border-radius: 10px;
}}

QFrame#CardDivider {{
    background-color: {border_col};
    max-height: 1px;
    min-height: 1px;
    border: none;
}}

/* ================= BUTTONS ================= */
QPushButton {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 600;
    background-color: {bg_input};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 7px;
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
    font-size: 13px;
    font-weight: 700;
    background-color: #10b981;
    color: #04130e;
    border: none;
    border-radius: 7px;
    padding: 8px 20px;
}}
QPushButton#PrimaryStartButton:hover {{
    background-color: #34d399;
}}
QPushButton#PrimaryStartButton:disabled {{
    background-color: #262934;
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
    border-radius: 7px;
    padding: 4px 30px 4px 10px;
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
    width: 26px;
    border-left: 1px solid {border_subtle};
    border-top-right-radius: 7px;
    border-bottom-right-radius: 7px;
    background: transparent;
}}
QComboBox::down-arrow {{
    image: url({chev_down});
    width: 13px;
    height: 13px;
}}
QComboBox QAbstractItemView {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    background-color: {bg_card};
    color: {text_main};
    border: 1px solid {accent_green};
    border-radius: 7px;
    padding: 4px;
    selection-background-color: {tab_active_bg};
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
    border-radius: 7px;
    padding: 4px 26px 4px 10px;
    min-height: 22px;
}}
QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{
    border-color: {accent_green};
}}
QSpinBox:disabled, QDoubleSpinBox:disabled {{
    background-color: {bg_alt};
    color: {text_muted};
    border-color: {border_subtle};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid {border_subtle};
    border-bottom: 1px solid {border_subtle};
    border-top-right-radius: 7px;
    background: transparent;
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 24px;
    border-left: 1px solid {border_subtle};
    border-bottom-right-radius: 7px;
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

/* ================= CHECKBOX & TABLE INDICATORS ================= */
QCheckBox {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    font-weight: 500;
    spacing: 8px;
    color: {text_main};
    background: transparent;
    padding: 2px 4px;
}}
QCheckBox::indicator, QTableWidget::indicator {{
    width: 18px;
    height: 18px;
}}
QCheckBox::indicator:unchecked, QTableWidget::indicator:unchecked {{
    image: url({chk_unchecked});
}}
QCheckBox::indicator:unchecked:hover, QTableWidget::indicator:unchecked:hover {{
    image: url({chk_hover});
}}
QCheckBox::indicator:checked, QTableWidget::indicator:checked {{
    image: url({chk_checked});
}}

/* ================= TOOLTIP & CONTEXT MENU (QMenu) ================= */
QToolTip {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 12px;
    background-color: {bg_card};
    color: {text_main};
    border: 1px solid {accent_green};
    border-radius: 6px;
    padding: 7px 10px;
}}

QMenu {{
    font-family: '{BODY_FONT_FAMILY}', 'Segoe UI', sans-serif;
    font-size: 13px;
    background-color: {bg_card};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 6px;
}}
QMenu::item {{
    padding: 7px 24px 7px 12px;
    border-radius: 6px;
}}
QMenu::item:selected {{
    background-color: {tab_active_bg};
    color: #ffffff;
}}
QMenu::item:disabled {{
    color: {text_muted};
}}
QMenu::separator {{
    height: 1px;
    background: {border_col};
    margin: 5px 8px;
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
    selection-background-color: rgba(16, 185, 129, 0.28);
    selection-color: {text_main};
    outline: 0;
}}
QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid {border_subtle};
}}
QTableWidget::item:hover {{
    background-color: rgba(16, 185, 129, 0.12);
}}
QTableWidget::item:selected {{
    background-color: rgba(16, 185, 129, 0.30);
    color: {text_main};
    font-weight: 600;
    border-top: 1px solid #10b981;
    border-bottom: 1px solid #10b981;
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
    font-size: 13px;
    font-weight: 700;
    background-color: {bg_alt};
    color: {text_main};
    border: 1px solid {border_col};
    border-radius: 9px;
    text-align: center;
}}
QProgressBar::chunk {{
    background-color: {accent_green};
    border-radius: 8px;
}}

QPlainTextEdit {{
    background-color: #090b0e;
    color: #34d399;
    border: 1px solid {border_col};
    border-radius: 8px;
    padding: 10px;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 12px;
}}
"""
