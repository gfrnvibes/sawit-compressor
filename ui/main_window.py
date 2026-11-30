"""
SawIt (Saw it) v2.0 — Main PySide6 Desktop Window (ArtCraft Studio UI Edition)
Inspired by https://app.getartcraft.com/:
- Left Vertical Sidebar (#131519) with categorized navigation (Home, Compress, Convert & Studio, System)
  and a high-contrast white CTA button at the bottom.
- Top Minimalist Header Bar with active page pill, GPU Acceleration badge, Lifetime Space Saved pill,
  About, Theme toggle, and 6-Language Live Switcher.
- Home Dashboard with Hero Headline ("What will you squeeze or convert today?") and a 3x2 Bento Grid
  of interactive tool cards (colored icon badges, uppercase Space Grotesk titles, [->] arrow boxes, and descriptions).
- Full Batch Compressor Queue (with Unified Drag & Drop, Left-Click to Browse, Header/Row Checkboxes,
  Right-Click Context Menu, and On-Demand Preview with Prev/Next).
- Full Universal Converter & PDF Studio (Video/Audio/GIF, Image/ICO, PDF Merge/Split/Img<->PDF, Office<->PDF).
"""
import os
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from PySide6.QtCore import QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import (
    QAction,
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QKeySequence,
    QMouseEvent,
    QPainter,
    QShortcut,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.config import (
    APP_NAME,
    APP_VERSION,
    ConfigManager,
    format_bytes,
    get_support_info,
)
from core.database import DatabaseManager
from core.hardware import detect_hardware
from core.i18n import SUPPORTED_LANGUAGES, I18nManager
from core.logger import get_logger, register_log_listener
from core.profiles import PROFILES, apply_profile_to_settings
from core.worker import BatchSummary, BatchWorker, scan_inputs_to_queue
from ui.confirm_dialog import OverwriteConfirmDialog
from ui.converter_panel import ConverterPanel
from ui.preview_dialog import FilePreviewDialog
from ui.settings_panel import SettingsPanel
from ui.summary_support import SummarySupportDialog
from ui.theme import (
    BODY_FONT_FAMILY,
    HEADING_FONT_FAMILY,
    ICONS_DIR,
    build_stylesheet,
    configure_combo_no_elide,
    fa_icon,
    load_custom_fonts,
)

logger = get_logger()


class ArtCraftBentoCard(QFrame):
    """
    ArtCraft-style Bento Grid Tool Card:
    - Top row: Colored icon box (left) | Uppercase Bold Title + optional Badge (center) | [->] Arrow Box (right)
    - Bottom row: Clean 2-line description
    - Clicking anywhere on the card launches the corresponding tool.
    """

    clicked = Signal()

    def __init__(
        self,
        icon_name: str,
        accent_hex: str,
        badge_text: str = "",
        badge_color: str = "#10b981",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("ArtCraftBentoCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(138)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        # Colored Icon Square Box (like ArtCraft's blue/purple/magenta/teal icon boxes)
        self.icon_box = QFrame()
        self.icon_box.setFixedSize(40, 40)
        self.icon_box.setStyleSheet(
            f"QFrame {{ background-color: {accent_hex}22; border: 1px solid {accent_hex}66; border-radius: 8px; }}"
        )
        ib_layout = QVBoxLayout(self.icon_box)
        ib_layout.setContentsMargins(0, 0, 0, 0)
        ib_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_ico = QLabel()
        lbl_ico.setPixmap(fa_icon(icon_name, accent_hex).pixmap(18, 18))
        lbl_ico.setStyleSheet("border: none; background: transparent;")
        ib_layout.addWidget(lbl_ico)
        top_row.addWidget(self.icon_box)

        # Title + Optional Badge (NEW / GPU / STUDIO)
        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        self.lbl_title = QLabel()
        self.lbl_title.setObjectName("BentoCardTitle")
        self.lbl_title.setWordWrap(True)
        title_row.addWidget(self.lbl_title)

        if badge_text:
            lbl_badge = QLabel(badge_text)
            lbl_badge.setStyleSheet(
                f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 10px; font-weight: 700; "
                f"color: {badge_color}; background-color: {badge_color}1f; "
                f"border: 1px solid {badge_color}66; border-radius: 4px; padding: 2px 6px;"
            )
            title_row.addWidget(lbl_badge)

        title_row.addStretch()
        top_row.addLayout(title_row, stretch=1)

        # Right Arrow Box [ -> ]
        arrow_box = QFrame()
        arrow_box.setObjectName("BentoArrowBox")
        arrow_box.setFixedSize(28, 28)
        ab_layout = QVBoxLayout(arrow_box)
        ab_layout.setContentsMargins(0, 0, 0, 0)
        ab_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_arr = QLabel()
        lbl_arr.setPixmap(fa_icon("fa6s.arrow-right", "#8e929f").pixmap(12, 12))
        lbl_arr.setStyleSheet("border: none; background: transparent;")
        ab_layout.addWidget(lbl_arr)
        top_row.addWidget(arrow_box)

        root.addLayout(top_row)

        # Description
        self.lbl_desc = QLabel()
        self.lbl_desc.setObjectName("BentoCardDesc")
        self.lbl_desc.setWordWrap(True)
        root.addWidget(self.lbl_desc)
        root.addStretch()

    def set_text(self, title: str, desc: str) -> None:
        self.lbl_title.setText(title)
        self.lbl_desc.setText(desc)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return
        super().mousePressEvent(event)


class CheckBoxHeaderView(QHeaderView):
    """Custom table header with an interactive 'Select All' checkbox in Column 0."""

    toggled = Signal(bool)

    def __init__(self, parent=None) -> None:
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.is_checked = False
        self.setSectionsClickable(True)

    def set_checked(self, checked: bool) -> None:
        if self.is_checked != checked:
            self.is_checked = checked
            self.viewport().update()

    def _checkbox_rect(self, section_rect: QRect) -> QRect:
        size = 18
        x = section_rect.x() + (section_rect.width() - size) // 2
        y = section_rect.y() + (section_rect.height() - size) // 2
        return QRect(x, y, size, size)

    def paintSection(self, painter: QPainter, rect: QRect, logicalIndex: int) -> None:
        painter.save()
        super().paintSection(painter, rect, logicalIndex)
        painter.restore()

        if logicalIndex == 0:
            cb_rect = self._checkbox_rect(rect)
            svg_name = "checkbox-checked.svg" if self.is_checked else "checkbox-unchecked-dark.svg"
            svg_path = ICONS_DIR / svg_name
            if svg_path.exists():
                renderer = QSvgRenderer(str(svg_path))
                renderer.render(painter, cb_rect)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            sec = self.logicalIndexAt(event.position().toPoint())
            if sec == 0:
                self.is_checked = not self.is_checked
                self.viewport().update()
                self.toggled.emit(self.is_checked)
                event.accept()
                return
        super().mousePressEvent(event)


class DropZoneFrame(QFrame):
    """
    Interactive Drag & Drop Zone (supports both Big Empty State and Compact Strip mode).
    Left-clicking anywhere on this frame opens the Windows File Explorer dialog.
    """

    files_dropped = Signal(list)
    clicked = Signal()

    def __init__(self, compact: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.compact = compact
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._set_normal_style()

        if self.compact:
            self.setFixedHeight(48)
            layout = QHBoxLayout(self)
            layout.setContentsMargins(16, 4, 16, 4)
            layout.setSpacing(10)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.lbl_icon = QLabel()
            self.lbl_icon.setPixmap(fa_icon("fa6s.cloud-arrow-up", "#10b981").pixmap(18, 18))
            self.lbl_icon.setStyleSheet("border: none; background: transparent;")
            layout.addWidget(self.lbl_icon)

            self.lbl_title = QLabel()
            self.lbl_title.setStyleSheet(
                f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 13px; font-weight: 700; "
                "color: #10b981; border: none; background: transparent;"
            )
            layout.addWidget(self.lbl_title)

            self.lbl_sub = QLabel()
            self.lbl_sub.setStyleSheet(
                f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #8e929f; "
                "border: none; background: transparent;"
            )
            layout.addWidget(self.lbl_sub)
        else:
            self.setMinimumHeight(210)
            layout = QVBoxLayout(self)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.setSpacing(10)

            self.lbl_icon = QLabel()
            self.lbl_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_icon.setPixmap(fa_icon("fa6s.cloud-arrow-up", "#10b981").pixmap(46, 46))
            self.lbl_icon.setStyleSheet("border: none; background: transparent;")
            layout.addWidget(self.lbl_icon)

            self.lbl_title = QLabel()
            self.lbl_title.setObjectName("DropTitle")
            self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_title.setStyleSheet("border: none; background: transparent;")
            layout.addWidget(self.lbl_title)

            self.lbl_sub = QLabel()
            self.lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_sub.setWordWrap(True)
            self.lbl_sub.setStyleSheet(
                f"font-family: '{BODY_FONT_FAMILY}'; font-size: 13px; color: #8e929f; "
                "border: none; background: transparent;"
            )
            layout.addWidget(self.lbl_sub)

            self.lbl_hint = QLabel()
            self.lbl_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_hint.setWordWrap(True)
            self.lbl_hint.setStyleSheet(
                f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #64748b; "
                "border: none; background: transparent; margin-top: 4px;"
            )
            layout.addWidget(self.lbl_hint)

    def _set_normal_style(self) -> None:
        radius = "8px" if self.compact else "12px"
        self.setStyleSheet(
            f"DropZoneFrame {{ border: 2px dashed #262934; border-radius: {radius}; "
            "background-color: rgba(23, 25, 31, 0.65); } "
            f"DropZoneFrame:hover {{ border: 2px solid #10b981; background-color: rgba(16, 185, 129, 0.08); }}"
        )

    def _set_hover_style(self) -> None:
        radius = "8px" if self.compact else "12px"
        self.setStyleSheet(
            f"DropZoneFrame {{ border: 2px solid #f59e0b; border-radius: {radius}; "
            "background-color: rgba(245, 158, 11, 0.14); }"
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return
        super().mousePressEvent(event)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            self._set_hover_style()
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, _event) -> None:
        self._set_normal_style()

    def dropEvent(self, event: QDropEvent) -> None:
        self._set_normal_style()
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.isLocalFile()]
        if paths:
            self.files_dropped.emit(paths)
        event.acceptProposedAction()


class SawItMainWindow(QMainWindow):
    """Main Desktop GUI Window for SawIt v2.0 with ArtCraft Studio Navigation & Bento Home."""

    sig_item_updated = Signal(dict)
    sig_progress = Signal(int, int)
    sig_finished = Signal(object)
    sig_log_line = Signal(str)

    def __init__(
        self,
        config: ConfigManager,
        i18n: I18nManager,
        db: DatabaseManager,
    ) -> None:
        super().__init__()
        load_custom_fonts()

        self.config = config
        self.i18n = i18n
        self.db = db
        self.caps = detect_hardware()
        self.worker: Optional[BatchWorker] = None
        self._is_paused = False
        self._row_map: Dict[int, int] = {}
        self._item_cache: Dict[int, Dict[str, Any]] = {}
        self._updating_controls = False
        self._syncing_check_selection = False
        self._nav_buttons: Dict[str, QPushButton] = {}

        self.setWindowTitle(f"{APP_NAME} Studio v{APP_VERSION}")
        self.setWindowIcon(fa_icon("fa6s.seedling", "#10b981"))
        self.resize(1240, 810)
        self.setAcceptDrops(True)

        # Ensure queue starts empty by default on fresh launch
        self.db.clear_queue()

        self._build_ui()
        self._setup_shortcuts()
        self._apply_theme()
        self._retranslate_ui()
        self._refresh_table_from_db()
        self._update_lifetime_footer()
        self._navigate_to("home")

        # Connect thread-safe signals
        self.sig_item_updated.connect(self._on_worker_item_updated)
        self.sig_progress.connect(self._on_worker_progress)
        self.sig_finished.connect(self._on_worker_finished)
        self.sig_log_line.connect(self._append_log_line)

        register_log_listener(lambda line: self.sig_log_line.emit(line))
        self.i18n.on_language_changed(self._retranslate_ui)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.isLocalFile()]
        if paths:
            # If user is currently in Converter Studio, drop into converter; otherwise into Batch Compressor
            if self.workspace_stack.currentIndex() == 2:
                self.converter_panel.add_paths(paths)
            else:
                self._handle_added_paths(paths)
        event.acceptProposedAction()

    def _create_sidebar_btn(
        self,
        nav_key: str,
        icon_name: str,
        icon_color: str = "#8e929f",
        badge_text: str = "",
        badge_color: str = "#10b981",
    ) -> QPushButton:
        btn = QPushButton()
        btn.setObjectName("SidebarNavBtn")
        btn.setIcon(fa_icon(icon_name, icon_color))
        btn.setIconSize(QSize(15, 15))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setProperty("active", "false")
        btn.clicked.connect(lambda: self._navigate_to(nav_key))
        self._nav_buttons[nav_key] = btn
        return btn

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        outer_h = QHBoxLayout(central)
        outer_h.setContentsMargins(0, 0, 0, 0)
        outer_h.setSpacing(0)

        # ======================================================================
        # 1. LEFT VERTICAL SIDEBAR (ArtCraft Style)
        # ======================================================================
        self.sidebar = QFrame()
        self.sidebar.setObjectName("ArtCraftSidebar")
        self.sidebar.setFixedWidth(220)
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(14, 16, 14, 16)
        sb_layout.setSpacing(4)

        # Brand Header inside Sidebar
        brand_row = QHBoxLayout()
        brand_row.setContentsMargins(6, 0, 6, 10)
        brand_row.setSpacing(10)
        lbl_logo = QLabel()
        lbl_logo.setPixmap(fa_icon("fa6s.seedling", "#10b981").pixmap(22, 22))
        brand_row.addWidget(lbl_logo)

        self.lbl_brand = QLabel(APP_NAME)
        self.lbl_brand.setObjectName("BrandTitle")
        brand_row.addWidget(self.lbl_brand)
        brand_row.addStretch()

        lbl_ver = QLabel(f"v{APP_VERSION}")
        lbl_ver.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 10px; font-weight: 700; "
            "color: #10b981; background-color: rgba(16, 185, 129, 0.14); "
            "border: 1px solid rgba(16, 185, 129, 0.35); border-radius: 4px; padding: 1px 5px;"
        )
        brand_row.addWidget(lbl_ver)
        sb_layout.addLayout(brand_row)

        # Home Button
        self.btn_nav_home = self._create_sidebar_btn("home", "fa6s.house", "#10b981")
        sb_layout.addWidget(self.btn_nav_home)

        # Section: COMPRESS
        self.lbl_sec_compress = QLabel()
        self.lbl_sec_compress.setObjectName("SidebarSectionLabel")
        sb_layout.addWidget(self.lbl_sec_compress)

        self.btn_nav_compress = self._create_sidebar_btn("compress", "fa6s.bolt", "#10b981")
        sb_layout.addWidget(self.btn_nav_compress)

        self.btn_nav_settings = self._create_sidebar_btn("settings", "fa6s.sliders", "#38bdf8")
        sb_layout.addWidget(self.btn_nav_settings)

        # Section: CONVERT & STUDIO
        self.lbl_sec_studio = QLabel()
        self.lbl_sec_studio.setObjectName("SidebarSectionLabel")
        sb_layout.addWidget(self.lbl_sec_studio)

        self.btn_nav_conv_video = self._create_sidebar_btn("conv_video", "fa6s.film", "#a855f7")
        sb_layout.addWidget(self.btn_nav_conv_video)

        self.btn_nav_conv_image = self._create_sidebar_btn("conv_image", "fa6s.image", "#38bdf8")
        sb_layout.addWidget(self.btn_nav_conv_image)

        self.btn_nav_conv_pdf = self._create_sidebar_btn("conv_pdf", "fa6s.file-pdf", "#ef4444")
        sb_layout.addWidget(self.btn_nav_conv_pdf)

        self.btn_nav_conv_office = self._create_sidebar_btn("conv_office", "fa6s.file-word", "#f59e0b")
        sb_layout.addWidget(self.btn_nav_conv_office)

        # Section: SYSTEM
        self.lbl_sec_system = QLabel()
        self.lbl_sec_system.setObjectName("SidebarSectionLabel")
        sb_layout.addWidget(self.lbl_sec_system)

        self.btn_nav_logs = self._create_sidebar_btn("logs", "fa6s.terminal", "#8e929f")
        sb_layout.addWidget(self.btn_nav_logs)

        sb_layout.addStretch()

        # Lifetime Space Saved Compact Card inside Sidebar Bottom
        self.life_pill = QFrame()
        self.life_pill.setStyleSheet(
            "QFrame { background-color: rgba(16, 185, 129, 0.08); "
            "border: 1px solid rgba(16, 185, 129, 0.30); border-radius: 8px; padding: 6px; }"
        )
        lp_layout = QVBoxLayout(self.life_pill)
        lp_layout.setContentsMargins(6, 4, 6, 4)
        lp_layout.setSpacing(2)
        self.lbl_lifetime = QLabel()
        self.lbl_lifetime.setWordWrap(True)
        self.lbl_lifetime.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; color: #10b981; font-weight: 700; font-size: 11px; border: none;"
        )
        lp_layout.addWidget(self.lbl_lifetime)

        self.lbl_session = QLabel()
        self.lbl_session.setWordWrap(True)
        self.lbl_session.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 11px; color: #f59e0b; font-weight: 600; border: none;"
        )
        lp_layout.addWidget(self.lbl_session)
        sb_layout.addWidget(self.life_pill)

        sb_layout.addSpacing(6)

        # High-Contrast White CTA Button at Bottom of Sidebar (like "DOWNLOAD ARTCRAFT")
        self.btn_footer_support = QPushButton()
        self.btn_footer_support.setObjectName("SidebarWhiteCTA")
        self.btn_footer_support.setIcon(fa_icon("fa6s.mug-hot", "#090a0f"))
        self.btn_footer_support.setIconSize(QSize(14, 14))
        self.btn_footer_support.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_footer_support.clicked.connect(self._open_direct_support_url)
        sb_layout.addWidget(self.btn_footer_support)

        outer_h.addWidget(self.sidebar)

        # ======================================================================
        # 2. RIGHT MAIN CONTENT AREA (Top Bar + Stacked Pages)
        # ======================================================================
        right_area = QWidget()
        right_v = QVBoxLayout(right_area)
        right_v.setContentsMargins(0, 0, 0, 0)
        right_v.setSpacing(0)

        # 2A. ArtCraft Minimalist Top Bar
        self.topbar = QFrame()
        self.topbar.setObjectName("ArtCraftTopBar")
        self.topbar.setFixedHeight(56)
        tb_layout = QHBoxLayout(self.topbar)
        tb_layout.setContentsMargins(22, 8, 22, 8)
        tb_layout.setSpacing(10)

        # Active Page Pill (like "HOME" badge in ArtCraft top-left)
        self.lbl_page_pill = QLabel("HOME")
        self.lbl_page_pill.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 11px; font-weight: 700; "
            "letter-spacing: 1.2px; background-color: #232731; color: #f4f4f6; "
            "border: 1px solid #323644; border-radius: 5px; padding: 5px 10px;"
        )
        tb_layout.addWidget(self.lbl_page_pill)

        self.lbl_tagline = QLabel()
        self.lbl_tagline.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #8e929f; padding-left: 6px;"
        )
        tb_layout.addWidget(self.lbl_tagline)

        tb_layout.addStretch()

        # Hardware Acceleration Badge
        self.hw_frame = QFrame()
        self.hw_frame.setStyleSheet(
            "QFrame { background-color: rgba(16, 185, 129, 0.10); "
            "border: 1px solid rgba(16, 185, 129, 0.35); border-radius: 6px; padding: 3px 8px; }"
        )
        hw_layout = QHBoxLayout(self.hw_frame)
        hw_layout.setContentsMargins(4, 2, 4, 2)
        hw_layout.setSpacing(6)
        hw_ico = QLabel()
        hw_ico.setPixmap(fa_icon("fa6s.microchip", "#10b981").pixmap(14, 14))
        hw_ico.setStyleSheet("border: none;")
        hw_layout.addWidget(hw_ico)

        self.lbl_hw_badge = QLabel()
        self.lbl_hw_badge.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; color: #10b981; font-weight: 700; font-size: 11px; border: none;"
        )
        hw_layout.addWidget(self.lbl_hw_badge)
        tb_layout.addWidget(self.hw_frame)

        # About Button
        self.btn_about = QPushButton()
        self.btn_about.setIcon(fa_icon("fa6s.gem", "#f59e0b"))
        self.btn_about.setIconSize(QSize(13, 13))
        self.btn_about.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_about.clicked.connect(self._open_about_support_dialog)
        tb_layout.addWidget(self.btn_about)

        # Theme Toggle Button
        self.btn_theme = QPushButton()
        self.btn_theme.setIcon(fa_icon("fa6s.circle-half-stroke", "#10b981"))
        self.btn_theme.setIconSize(QSize(13, 13))
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.clicked.connect(self._toggle_theme)
        tb_layout.addWidget(self.btn_theme)

        # Language Selector
        self.lbl_lang = QLabel()
        self.lbl_lang.setVisible(False)
        self.cmb_lang = QComboBox()
        globe_ico = fa_icon("fa6s.globe", "#10b981")
        for code, display in SUPPORTED_LANGUAGES.items():
            self.cmb_lang.addItem(globe_ico, display, code)
        idx_l = self.cmb_lang.findData(self.i18n.current_lang)
        if idx_l >= 0:
            self.cmb_lang.setCurrentIndex(idx_l)
        self.cmb_lang.currentIndexChanged.connect(self._on_language_selected)
        tb_layout.addWidget(self.cmb_lang)

        right_v.addWidget(self.topbar)

        # 2B. Workspace Stacked Pages:
        # Index 0: ArtCraft Home Dashboard (Hero + 6 Bento Tool Cards)
        # Index 1: Batch Compressor Page (Top Control Card + Queue Table)
        # Index 2: Universal Converter & PDF Studio Page (ConverterPanel)
        # Index 3: Advanced Settings Page (SettingsPanel)
        # Index 4: Activity Logs Page
        self.workspace_stack = QStackedWidget()
        self.tabs = self.workspace_stack  # Alias for backward compatibility

        # ---- PAGE 0: ARTCRAFT HOME DASHBOARD ----
        self.home_page = self._build_home_dashboard_page()
        self.workspace_stack.addWidget(self.home_page)

        # ---- PAGE 1: BATCH COMPRESSOR QUEUE ----
        self.compress_page = self._build_batch_compressor_page()
        self.workspace_stack.addWidget(self.compress_page)

        # ---- PAGE 2: UNIVERSAL CONVERTER & PDF STUDIO ----
        self.converter_panel = ConverterPanel(self.config, self.i18n, self)
        self.workspace_stack.addWidget(self.converter_panel)

        # ---- PAGE 3: ADVANCED SETTINGS ----
        self.settings_panel = SettingsPanel(self.config, self.i18n, self)
        self.workspace_stack.addWidget(self.settings_panel)

        # ---- PAGE 4: ACTIVITY LOGS ----
        log_page = QWidget()
        l_layout = QVBoxLayout(log_page)
        l_layout.setContentsMargins(20, 16, 20, 16)
        self.txt_logs = QPlainTextEdit()
        self.txt_logs.setReadOnly(True)
        l_layout.addWidget(self.txt_logs)
        self.workspace_stack.addWidget(log_page)

        right_v.addWidget(self.workspace_stack, stretch=1)
        outer_h.addWidget(right_area, stretch=1)

        # Sync initial profile & output mode selectors
        self._updating_controls = True
        act_prof = self.config.get("active_profile", "default_public")
        idx_p = self.cmb_profile.findData(act_prof)
        if idx_p >= 0:
            self.cmb_profile.setCurrentIndex(idx_p)
        idx_om = self.cmb_out_mode.findData(self.config.get("output_mode", "safe_copy"))
        if idx_om >= 0:
            self.cmb_out_mode.setCurrentIndex(idx_om)
        self._update_output_mode_highlight()
        self._updating_controls = False

    def _build_home_dashboard_page(self) -> QWidget:
        """Build the ArtCraft-inspired Hero + 3x2 Bento Grid Home Dashboard."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 26, 32, 26)
        layout.setSpacing(16)

        # Hero Headline & Subtitle
        self.lbl_hero_title = QLabel()
        self.lbl_hero_title.setObjectName("HeroHeadline")
        self.lbl_hero_title.setWordWrap(True)
        layout.addWidget(self.lbl_hero_title)

        self.lbl_hero_sub = QLabel()
        self.lbl_hero_sub.setObjectName("HeroSubtitle")
        self.lbl_hero_sub.setWordWrap(True)
        layout.addWidget(self.lbl_hero_sub)

        layout.addSpacing(6)

        # Section Divider Label (like "CREATE" in ArtCraft)
        self.lbl_bento_section = QLabel("COMPRESS & CONVERT STUDIO")
        self.lbl_bento_section.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 11px; font-weight: 700; "
            "color: #8e929f; letter-spacing: 1.5px; border-bottom: 1px solid #262934; padding-bottom: 8px;"
        )
        layout.addWidget(self.lbl_bento_section)

        # 3x2 Bento Grid of Tool Cards
        grid = QGridLayout()
        grid.setSpacing(16)

        # Card 1: Batch Compressor (Emerald)
        self.card_compress = ArtCraftBentoCard("fa6s.bolt", "#10b981", "CORE", "#10b981")
        self.card_compress.clicked.connect(lambda: self._navigate_to("compress"))
        grid.addWidget(self.card_compress, 0, 0)

        # Card 2: Video & Audio Converter (Purple)
        self.card_video = ArtCraftBentoCard("fa6s.film", "#a855f7", "GPU", "#a855f7")
        self.card_video.clicked.connect(lambda: self._navigate_to("conv_video"))
        grid.addWidget(self.card_video, 0, 1)

        # Card 3: Image & Icon Converter (Sky Blue)
        self.card_image = ArtCraftBentoCard("fa6s.image", "#38bdf8", "ICO", "#38bdf8")
        self.card_image.clicked.connect(lambda: self._navigate_to("conv_image"))
        grid.addWidget(self.card_image, 0, 2)

        # Card 4: Merge & Split PDF (Coral Red)
        self.card_pdf_merge = ArtCraftBentoCard("fa6s.file-pdf", "#f43f5e", "STUDIO", "#f43f5e")
        self.card_pdf_merge.clicked.connect(lambda: self._navigate_to("conv_pdf", "merge_pdf"))
        grid.addWidget(self.card_pdf_merge, 1, 0)

        # Card 5: Images <-> PDF Studio (Teal Cyan)
        self.card_pdf_img = ArtCraftBentoCard("fa6s.images", "#14b8a6", "NEW", "#14b8a6")
        self.card_pdf_img.clicked.connect(lambda: self._navigate_to("conv_pdf", "images_to_single_pdf"))
        grid.addWidget(self.card_pdf_img, 1, 1)

        # Card 6: Office <-> PDF Converter (Amber Gold)
        self.card_office = ArtCraftBentoCard("fa6s.file-word", "#f59e0b", "DOCX", "#f59e0b")
        self.card_office.clicked.connect(lambda: self._navigate_to("conv_office", "pdf_to_docx"))
        grid.addWidget(self.card_office, 1, 2)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _build_batch_compressor_page(self) -> QWidget:
        """Build the Batch Compressor Workspace Page."""
        page = QWidget()
        q_layout = QVBoxLayout(page)
        q_layout.setContentsMargins(18, 14, 18, 14)
        q_layout.setSpacing(10)

        # Top Control Card (Profile, Output Location, Custom Folder Picker, Category Filters)
        ctrl_frame = QFrame()
        ctrl_frame.setObjectName("ControlCard")
        ctrl_layout = QVBoxLayout(ctrl_frame)
        ctrl_layout.setContentsMargins(16, 10, 16, 10)
        ctrl_layout.setSpacing(10)

        row1 = QHBoxLayout()
        row1.setSpacing(10)

        self.lbl_profile = QLabel()
        self.lbl_profile.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_profile)

        self.cmb_profile = QComboBox()
        profile_icons = {
            "default_public": fa_icon("fa6s.shield-halved", "#10b981"),
            "high_quality": fa_icon("fa6s.gem", "#38bdf8"),
            "balanced": fa_icon("fa6s.scale-balanced", "#10b981"),
            "extreme": fa_icon("fa6s.compress", "#f59e0b"),
            "production": fa_icon("fa6s.fire", "#ef4444"),
        }
        for p_key in PROFILES:
            self.cmb_profile.addItem(
                profile_icons.get(p_key, fa_icon("fa6s.sliders", "#10b981")),
                p_key,
                p_key,
            )
        self.cmb_profile.currentIndexChanged.connect(self._on_profile_changed)
        row1.addWidget(self.cmb_profile)

        row1.addSpacing(8)
        self.lbl_out_mode = QLabel()
        self.lbl_out_mode.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_out_mode)

        self.cmb_out_mode = QComboBox()
        self.cmb_out_mode.addItem(fa_icon("fa6s.folder-tree", "#10b981"), "", "safe_copy")
        self.cmb_out_mode.addItem(fa_icon("fa6s.folder-open", "#38bdf8"), "", "custom_folder")
        self.cmb_out_mode.addItem(fa_icon("fa6s.triangle-exclamation", "#ef4444"), "", "overwrite")
        self.cmb_out_mode.currentIndexChanged.connect(self._on_output_mode_changed)
        row1.addWidget(self.cmb_out_mode)

        # Custom Output Directory Picker container
        self.custom_dir_widget = QWidget()
        self.custom_dir_widget.setStyleSheet("background: transparent;")
        cd_layout = QHBoxLayout(self.custom_dir_widget)
        cd_layout.setContentsMargins(0, 0, 0, 0)
        cd_layout.setSpacing(6)

        self.txt_custom_out = QLineEdit()
        self.txt_custom_out.setReadOnly(True)
        self.txt_custom_out.setMinimumWidth(150)
        self.txt_custom_out.setText(str(self.config.get("custom_output_dir", "")))
        cd_layout.addWidget(self.txt_custom_out, stretch=1)

        self.btn_browse_out = QPushButton()
        self.btn_browse_out.setIcon(fa_icon("fa6s.folder-plus", "#38bdf8"))
        self.btn_browse_out.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_browse_out.clicked.connect(self._browse_custom_output_dir)
        cd_layout.addWidget(self.btn_browse_out)

        self.btn_open_out = QPushButton()
        self.btn_open_out.setIcon(fa_icon("fa6s.arrow-up-right-from-square", "#10b981"))
        self.btn_open_out.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open_out.clicked.connect(self._open_configured_output_dir)
        cd_layout.addWidget(self.btn_open_out)

        row1.addWidget(self.custom_dir_widget, stretch=1)
        row1.addStretch()

        self.chk_skip_comp = QCheckBox()
        self.chk_skip_comp.setChecked(bool(self.config.get("skip_already_compressed", True)))
        self.chk_skip_comp.stateChanged.connect(self._on_filter_changed)
        row1.addWidget(self.chk_skip_comp)
        ctrl_layout.addLayout(row1)

        ctrl_div = QFrame()
        ctrl_div.setObjectName("CardDivider")
        ctrl_div.setFrameShape(QFrame.Shape.HLine)
        ctrl_layout.addWidget(ctrl_div)

        row2 = QHBoxLayout()
        row2.setSpacing(14)
        self.lbl_cats = QLabel()
        self.lbl_cats.setStyleSheet("font-weight: 600;")
        row2.addWidget(self.lbl_cats)

        cats_cfg = self.config.get("categories", {})
        self.chk_cat_video = QCheckBox()
        self.chk_cat_video.setChecked(cats_cfg.get("video", True))
        self.chk_cat_photo = QCheckBox()
        self.chk_cat_photo.setChecked(cats_cfg.get("photo", True))
        self.chk_cat_pdf = QCheckBox()
        self.chk_cat_pdf.setChecked(cats_cfg.get("pdf", True))
        self.chk_cat_office = QCheckBox()
        self.chk_cat_office.setChecked(cats_cfg.get("office", True))
        self.chk_cat_audio = QCheckBox()
        self.chk_cat_audio.setChecked(cats_cfg.get("audio_gif", True))

        for chk in (
            self.chk_cat_video,
            self.chk_cat_photo,
            self.chk_cat_pdf,
            self.chk_cat_office,
            self.chk_cat_audio,
        ):
            chk.stateChanged.connect(self._on_filter_changed)
            row2.addWidget(chk)

        row2.addStretch()
        self.lbl_min_size = QLabel()
        self.lbl_min_size.setStyleSheet("font-weight: 600;")
        row2.addWidget(self.lbl_min_size)

        self.spn_min_kb = QSpinBox()
        self.spn_min_kb.setFixedWidth(105)
        self.spn_min_kb.setRange(0, 102400)
        self.spn_min_kb.setSuffix(" KB")
        self.spn_min_kb.setValue(int(self.config.get("min_file_size_kb", 0)))
        self.spn_min_kb.valueChanged.connect(self._on_filter_changed)
        row2.addWidget(self.spn_min_kb)

        ctrl_layout.addLayout(row2)
        q_layout.addWidget(ctrl_frame)

        # Queue Toolbar
        q_toolbar = QHBoxLayout()
        q_toolbar.setSpacing(8)

        self.btn_add_files = QPushButton()
        self.btn_add_files.setIcon(fa_icon("fa6s.file-circle-plus", "#10b981"))
        self.btn_add_files.setIconSize(QSize(15, 15))
        self.btn_add_files.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_files.clicked.connect(self._browse_files)
        q_toolbar.addWidget(self.btn_add_files)

        self.btn_add_folder = QPushButton()
        self.btn_add_folder.setIcon(fa_icon("fa6s.folder-plus", "#f59e0b"))
        self.btn_add_folder.setIconSize(QSize(15, 15))
        self.btn_add_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_folder.clicked.connect(self._browse_folder)
        q_toolbar.addWidget(self.btn_add_folder)

        self.btn_remove_sel = QPushButton()
        self.btn_remove_sel.setIcon(fa_icon("fa6s.user-minus", "#f87171"))
        self.btn_remove_sel.setIconSize(QSize(14, 14))
        self.btn_remove_sel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_remove_sel.clicked.connect(self._remove_selected_rows)
        q_toolbar.addWidget(self.btn_remove_sel)

        self.btn_clear_queue = QPushButton()
        self.btn_clear_queue.setIcon(fa_icon("fa6s.trash-can", "#ef4444"))
        self.btn_clear_queue.setIconSize(QSize(14, 14))
        self.btn_clear_queue.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear_queue.clicked.connect(self._clear_queue)
        q_toolbar.addWidget(self.btn_clear_queue)

        self.lbl_sel_count = QLabel()
        self.lbl_sel_count.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 12px; color: #34d399; font-weight: 700; padding-left: 8px;"
        )
        q_toolbar.addWidget(self.lbl_sel_count)

        q_toolbar.addStretch()

        self.btn_start = QPushButton()
        self.btn_start.setObjectName("PrimaryStartButton")
        self.btn_start.setIcon(fa_icon("fa6s.bolt", "#06120e"))
        self.btn_start.setIconSize(QSize(15, 15))
        self.btn_start.setMinimumHeight(36)
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(lambda: self._start_batch(only_ids=None))
        q_toolbar.addWidget(self.btn_start)

        self.btn_pause = QPushButton()
        self.btn_pause.setIcon(fa_icon("fa6s.pause", "#f59e0b"))
        self.btn_pause.setIconSize(QSize(14, 14))
        self.btn_pause.setMinimumHeight(36)
        self.btn_pause.setEnabled(False)
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.clicked.connect(self._toggle_pause)
        q_toolbar.addWidget(self.btn_pause)

        self.btn_cancel = QPushButton()
        self.btn_cancel.setIcon(fa_icon("fa6s.stop", "#ef4444"))
        self.btn_cancel.setIconSize(QSize(14, 14))
        self.btn_cancel.setMinimumHeight(36)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.clicked.connect(self._cancel_batch)
        q_toolbar.addWidget(self.btn_cancel)

        q_layout.addLayout(q_toolbar)

        # Unified Drag & Drop Queue Stack
        self.queue_stack = QStackedWidget()

        self.empty_drop_zone = DropZoneFrame(compact=False)
        self.empty_drop_zone.files_dropped.connect(self._handle_added_paths)
        self.empty_drop_zone.clicked.connect(self._browse_files)
        self.queue_stack.addWidget(self.empty_drop_zone)

        active_queue_page = QWidget()
        aq_layout = QVBoxLayout(active_queue_page)
        aq_layout.setContentsMargins(0, 0, 0, 0)
        aq_layout.setSpacing(8)

        self.compact_drop_strip = DropZoneFrame(compact=True)
        self.compact_drop_strip.files_dropped.connect(self._handle_added_paths)
        self.compact_drop_strip.clicked.connect(self._browse_files)
        aq_layout.addWidget(self.compact_drop_strip)

        self.table = QTableWidget(0, 7)
        self.header_view = CheckBoxHeaderView(self.table)
        self.header_view.toggled.connect(self._on_header_checkbox_toggled)
        self.table.setHorizontalHeader(self.header_view)

        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_table_context_menu)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.table.itemChanged.connect(self._on_table_item_check_changed)
        self.table.cellDoubleClicked.connect(lambda r, _c: self._preview_row(r))

        self.header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 42)
        self.header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for col_idx in range(2, 7):
            self.header_view.setSectionResizeMode(col_idx, QHeaderView.ResizeMode.ResizeToContents)

        aq_layout.addWidget(self.table, stretch=1)
        self.queue_stack.addWidget(active_queue_page)

        q_layout.addWidget(self.queue_stack, stretch=1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(28)
        q_layout.addWidget(self.progress_bar)

        return page

    def _navigate_to(self, nav_key: str, sub_target: Optional[str] = None) -> None:
        """Switch active sidebar nav button and display the corresponding workspace page."""
        for k, btn in self._nav_buttons.items():
            btn.setProperty("active", "true" if k == nav_key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        t = self.i18n.t
        if nav_key == "home":
            self.workspace_stack.setCurrentIndex(0)
            self.lbl_page_pill.setText(t("nav_home").upper())
        elif nav_key == "compress":
            self.workspace_stack.setCurrentIndex(1)
            self.lbl_page_pill.setText(t("nav_batch_compress").upper())
        elif nav_key == "conv_video":
            self.converter_panel.set_studio_mode("video_audio", sub_target)
            self.workspace_stack.setCurrentIndex(2)
            self.lbl_page_pill.setText(t("nav_conv_video").upper())
        elif nav_key == "conv_image":
            self.converter_panel.set_studio_mode("image_icon", sub_target)
            self.workspace_stack.setCurrentIndex(2)
            self.lbl_page_pill.setText(t("nav_conv_image").upper())
        elif nav_key == "conv_pdf":
            self.converter_panel.set_studio_mode("pdf_toolkit", sub_target)
            self.workspace_stack.setCurrentIndex(2)
            self.lbl_page_pill.setText(t("nav_conv_pdf").upper())
        elif nav_key == "conv_office":
            self.converter_panel.set_studio_mode("office_pdf", sub_target)
            self.workspace_stack.setCurrentIndex(2)
            self.lbl_page_pill.setText(t("nav_conv_office").upper())
        elif nav_key == "settings":
            self.workspace_stack.setCurrentIndex(3)
            self.lbl_page_pill.setText(t("nav_settings").upper())
        elif nav_key == "logs":
            self.workspace_stack.setCurrentIndex(4)
            self.lbl_page_pill.setText(t("nav_logs").upper())

    def _setup_shortcuts(self) -> None:
        sc_del = QShortcut(QKeySequence(Qt.Key.Key_Delete), self.table)
        sc_del.activated.connect(self._remove_selected_rows)

        sc_space = QShortcut(QKeySequence(Qt.Key.Key_Space), self.table)
        sc_space.activated.connect(self._preview_selected)

    def _apply_theme(self) -> None:
        theme = self.config.get("theme", "dark")
        self.setStyleSheet(build_stylesheet(theme))

    def _toggle_theme(self) -> None:
        curr = self.config.get("theme", "dark")
        new_theme = "light" if curr == "dark" else "dark"
        self.config.set("theme", new_theme)
        self._apply_theme()

    def _on_language_selected(self) -> None:
        code = self.cmb_lang.currentData()
        if code:
            self.config.set("language", code)
            self.i18n.set_language(code)

    def _retranslate_ui(self, *_args) -> None:
        self._updating_controls = True
        t = self.i18n.t

        # Sidebar labels
        self.btn_nav_home.setText(t("nav_home"))
        self.lbl_sec_compress.setText(t("nav_sec_compress"))
        self.btn_nav_compress.setText(t("nav_batch_compress"))
        self.btn_nav_settings.setText(t("nav_settings"))
        self.lbl_sec_studio.setText(t("nav_sec_studio"))
        self.btn_nav_conv_video.setText(t("nav_conv_video"))
        self.btn_nav_conv_image.setText(t("nav_conv_image"))
        self.btn_nav_conv_pdf.setText(t("nav_conv_pdf"))
        self.btn_nav_conv_office.setText(t("nav_conv_office"))
        self.lbl_sec_system.setText(t("nav_sec_system"))
        self.btn_nav_logs.setText(t("nav_logs"))

        # Home Dashboard Hero & 6 Bento Cards
        self.lbl_hero_title.setText(t("hero_title"))
        self.lbl_hero_sub.setText(t("hero_subtitle"))
        self.card_compress.set_text(t("card_compress_title"), t("card_compress_desc"))
        self.card_video.set_text(t("card_video_title"), t("card_video_desc"))
        self.card_image.set_text(t("card_image_title"), t("card_image_desc"))
        self.card_pdf_merge.set_text(t("card_pdf_merge_title"), t("card_pdf_merge_desc"))
        self.card_pdf_img.set_text(t("card_pdf_img_title"), t("card_pdf_img_desc"))
        self.card_office.set_text(t("card_office_title"), t("card_office_desc"))

        # Topbar
        self.lbl_tagline.setText(t("app_tagline"))
        self.lbl_hw_badge.setText(t("hw_badge", hw=self.caps.badge_text))
        self.btn_about.setText(t("btn_about_support"))
        self.btn_theme.setText(t("btn_theme_toggle"))

        # Batch Compressor Page
        self.empty_drop_zone.lbl_title.setText(t("drop_title"))
        self.empty_drop_zone.lbl_sub.setText(t("drop_subtitle"))
        self.empty_drop_zone.lbl_hint.setText(t("empty_queue_hint"))
        self.compact_drop_strip.lbl_title.setText(t("drop_title"))
        self.compact_drop_strip.lbl_sub.setText("")

        self.lbl_profile.setText(t("lbl_profile"))
        for i, p_key in enumerate(PROFILES.keys()):
            name_key = PROFILES[p_key]["name_key"]
            self.cmb_profile.setItemText(i, t(name_key))

        self.lbl_out_mode.setText(t("lbl_output_mode"))
        self.cmb_out_mode.setItemText(0, t("mode_safe_copy"))
        self.cmb_out_mode.setItemText(1, t("mode_custom_folder"))
        self.cmb_out_mode.setItemText(2, t("mode_overwrite"))

        for cmb in (self.cmb_lang, self.cmb_profile, self.cmb_out_mode):
            configure_combo_no_elide(cmb)

        self.txt_custom_out.setPlaceholderText(t("placeholder_out_dir"))
        self.btn_browse_out.setText(t("btn_browse_out"))
        self.btn_open_out.setText(t("btn_open_out"))

        self.chk_skip_comp.setText(t("chk_skip_compressed"))
        self.lbl_cats.setText(t("lbl_categories"))
        self.chk_cat_video.setText(t("cat_video"))
        self.chk_cat_photo.setText(t("cat_photo"))
        self.chk_cat_pdf.setText(t("cat_pdf"))
        self.chk_cat_office.setText(t("cat_office"))
        self.chk_cat_audio.setText(t("cat_audio_gif"))
        self.lbl_min_size.setText(t("lbl_min_size"))

        self.btn_add_files.setText(t("btn_add_files"))
        self.btn_add_folder.setText(t("btn_add_folder"))
        self.btn_remove_sel.setText(t("btn_remove_selected"))
        self.btn_clear_queue.setText(t("btn_clear_queue"))
        self.btn_start.setText(t("btn_start"))
        self.btn_pause.setText(t("btn_resume") if self._is_paused else t("btn_pause"))
        self.btn_cancel.setText(t("btn_cancel"))

        self.table.setHorizontalHeaderLabels(
            [
                "",
                t("col_file"),
                t("col_category"),
                t("col_orig_size"),
                t("col_new_size"),
                t("col_saved"),
                t("col_status"),
            ]
        )

        self.btn_footer_support.setText(t("btn_support").upper())
        self._update_lifetime_footer()
        self._refresh_table_from_db()
        self._updating_controls = False

    def _on_profile_changed(self) -> None:
        if self._updating_controls:
            return
        p_key = self.cmb_profile.currentData()
        if p_key:
            apply_profile_to_settings(p_key, self.config.data)
            self.config.save()
            self.settings_panel.load_from_config()

            self._updating_controls = True
            idx_om = self.cmb_out_mode.findData(self.config.get("output_mode", "safe_copy"))
            if idx_om >= 0:
                self.cmb_out_mode.setCurrentIndex(idx_om)
            self._update_output_mode_highlight()
            self._updating_controls = False

    def _on_output_mode_changed(self) -> None:
        if self._updating_controls:
            return
        mode = self.cmb_out_mode.currentData()
        self.config.set("output_mode", mode)
        self._update_output_mode_highlight()
        if mode == "custom_folder" and not self.txt_custom_out.text().strip():
            self._browse_custom_output_dir()

    def _update_output_mode_highlight(self) -> None:
        mode = self.cmb_out_mode.currentData()
        is_overwrite = mode == "overwrite"
        is_custom = mode == "custom_folder"

        self.custom_dir_widget.setVisible(is_custom)

        if is_overwrite:
            self.cmb_out_mode.setStyleSheet(
                "QComboBox { background-color: rgba(220, 38, 38, 0.16); color: #ef4444; "
                "border: 1.5px solid #ef4444; border-radius: 7px; padding: 4px 30px 4px 10px; font-weight: 700; }"
            )
        else:
            self.cmb_out_mode.setStyleSheet("")

    def _browse_custom_output_dir(self) -> None:
        curr = self.config.get("custom_output_dir", "") or str(Path.home())
        folder = QFileDialog.getExistingDirectory(
            self, self.i18n.t("placeholder_out_dir"), curr
        )
        if folder:
            self.txt_custom_out.setText(folder)
            self.config.set("custom_output_dir", folder)

    def _open_configured_output_dir(self) -> None:
        folder = self.txt_custom_out.text().strip()
        if folder and Path(folder).exists():
            self._open_path_in_explorer(Path(folder), select_file=False)

    def _on_filter_changed(self) -> None:
        if self._updating_controls:
            return
        self.config.data["skip_already_compressed"] = self.chk_skip_comp.isChecked()
        self.config.data["min_file_size_kb"] = self.spn_min_kb.value()
        self.config.data["categories"] = {
            "video": self.chk_cat_video.isChecked(),
            "photo": self.chk_cat_photo.isChecked(),
            "pdf": self.chk_cat_pdf.isChecked(),
            "office": self.chk_cat_office.isChecked(),
            "audio_gif": self.chk_cat_audio.isChecked(),
        }
        self.config.save()

    def _browse_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, self.i18n.t("btn_add_files"))
        if files:
            self._handle_added_paths(files)

    def _browse_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, self.i18n.t("btn_add_folder"))
        if folder:
            self._handle_added_paths([folder])

    def _handle_added_paths(self, paths: List[str]) -> None:
        added = scan_inputs_to_queue(paths, self.config.data, self.db)
        self._refresh_table_from_db()
        if added > 0:
            self._navigate_to("compress")

    def _clear_queue(self) -> None:
        self.db.clear_queue()
        self._refresh_table_from_db()
        self.progress_bar.setValue(0)
        self.lbl_session.setText("")

    # ================= HEADER CHECKBOX, PER-ROW CHECKBOX & SELECTION SYNC =================

    def _on_header_checkbox_toggled(self, checked: bool) -> None:
        self._syncing_check_selection = True
        try:
            state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
            for r in range(self.table.rowCount()):
                cb_item = self.table.item(r, 0)
                if cb_item is not None:
                    cb_item.setCheckState(state)
            if checked:
                self.table.selectAll()
            else:
                self.table.clearSelection()
        finally:
            self._syncing_check_selection = False
        self._update_selection_label()

    def _on_table_item_check_changed(self, item: QTableWidgetItem) -> None:
        if self._syncing_check_selection or item.column() != 0:
            return
        self._syncing_check_selection = True
        try:
            row = item.row()
            is_checked = item.checkState() == Qt.CheckState.Checked
            for c in range(self.table.columnCount()):
                cell = self.table.item(row, c)
                if cell is not None:
                    cell.setSelected(is_checked)
        finally:
            self._syncing_check_selection = False
        self._update_selection_label()

    def _on_table_selection_changed(self) -> None:
        if self._syncing_check_selection:
            return
        self._syncing_check_selection = True
        try:
            sel_rows = {idx.row() for idx in self.table.selectionModel().selectedRows()}
            for r in range(self.table.rowCount()):
                cb_item = self.table.item(r, 0)
                if cb_item is not None:
                    cb_item.setCheckState(
                        Qt.CheckState.Checked if r in sel_rows else Qt.CheckState.Unchecked
                    )
        finally:
            self._syncing_check_selection = False
        self._update_selection_label()

    def _selected_rows_and_ids(self) -> tuple[List[int], List[int]]:
        sel_rows_set = {idx.row() for idx in self.table.selectionModel().selectedRows()}
        for r in range(self.table.rowCount()):
            cb_item = self.table.item(r, 0)
            if cb_item is not None and cb_item.checkState() == Qt.CheckState.Checked:
                sel_rows_set.add(r)

        sel_rows = sorted(sel_rows_set)
        sel_ids: List[int] = []
        for r in sel_rows:
            it = self.table.item(r, 1)
            if it is not None:
                item_id = it.data(Qt.ItemDataRole.UserRole)
                if item_id is not None:
                    sel_ids.append(int(item_id))
        return sel_rows, sel_ids

    def _update_selection_label(self) -> None:
        total = self.table.rowCount()
        sel_rows, _ = self._selected_rows_and_ids()
        if total == 0:
            self.lbl_sel_count.setText("")
            self.header_view.set_checked(False)
        else:
            self.lbl_sel_count.setText(
                self.i18n.t("lbl_selected_count", selected=len(sel_rows), total=total)
            )
            self.header_view.set_checked(len(sel_rows) == total and total > 0)
        self.btn_remove_sel.setEnabled(len(sel_rows) > 0)

    def _select_all_rows(self) -> None:
        if self.table.rowCount() > 0:
            self.header_view.set_checked(True)
            self._on_header_checkbox_toggled(True)

    def _remove_selected_rows(self) -> None:
        _, sel_ids = self._selected_rows_and_ids()
        if not sel_ids:
            return
        self.db.remove_items_by_ids(sel_ids)
        self._refresh_table_from_db()

    def _reset_selected_to_pending(self) -> None:
        _, sel_ids = self._selected_rows_and_ids()
        if not sel_ids:
            return
        self.db.reset_items_to_pending(sel_ids)
        self._refresh_table_from_db()

    def _preview_selected(self) -> None:
        sel_rows, _ = self._selected_rows_and_ids()
        if sel_rows:
            self._preview_row(sel_rows[0])

    def _preview_row(self, row_idx: int) -> None:
        it = self.table.item(row_idx, 1)
        if it is None:
            return
        clicked_id = int(it.data(Qt.ItemDataRole.UserRole))
        all_items = self.db.get_all_queue_items()
        if not all_items:
            return

        clicked_item = next((x for x in all_items if x["id"] == clicked_id), all_items[0])
        if clicked_item.get("category") in ("photo", "video"):
            nav_list = [x for x in all_items if x.get("category") in ("photo", "video")]
        else:
            nav_list = all_items

        start_idx = next((i for i, x in enumerate(nav_list) if x["id"] == clicked_id), 0)
        dlg = FilePreviewDialog(self.i18n, nav_list, current_index=start_idx, parent=self)
        dlg.exec()

    def _open_path_in_explorer(self, target_path: Path, select_file: bool = True) -> None:
        if not target_path.exists():
            return
        try:
            if sys.platform == "win32":
                if select_file and target_path.is_file():
                    subprocess.Popen(["explorer", f"/select,{os.path.normpath(str(target_path))}"])
                else:
                    os.startfile(str(target_path if target_path.is_dir() else target_path.parent))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", str(target_path)])
            else:
                subprocess.Popen(["xdg-open", str(target_path.parent)])
        except Exception:
            pass

    def _show_table_context_menu(self, pos: QPoint) -> None:
        sel_rows, sel_ids = self._selected_rows_and_ids()
        if not sel_ids:
            return

        t = self.i18n.t
        first_item = self._item_cache.get(sel_ids[0], {})
        orig_path = Path(first_item.get("file_path", ""))
        out_path_str = str(first_item.get("output_path", "")).strip()
        out_path = Path(out_path_str) if out_path_str else None

        menu = QMenu(self)

        act_preview = QAction(fa_icon("fa6s.eye", "#10b981"), t("ctx_preview"), self)
        act_preview.triggered.connect(lambda: self._preview_row(sel_rows[0]))
        menu.addAction(act_preview)

        act_comp_sel = QAction(
            fa_icon("fa6s.bolt", "#f59e0b"),
            t("ctx_compress_selected", count=len(sel_ids)),
            self,
        )
        act_comp_sel.triggered.connect(lambda: self._compress_selected_only(sel_ids))
        menu.addAction(act_comp_sel)

        act_reset = QAction(fa_icon("fa6s.rotate-left", "#38bdf8"), t("ctx_reset_pending"), self)
        act_reset.triggered.connect(self._reset_selected_to_pending)
        menu.addAction(act_reset)

        menu.addSeparator()

        act_open_orig = QAction(fa_icon("fa6s.folder-open", "#10b981"), t("ctx_open_source_dir"), self)
        act_open_orig.setEnabled(orig_path.exists())
        act_open_orig.triggered.connect(
            lambda: self._open_path_in_explorer(orig_path, select_file=True)
        )
        menu.addAction(act_open_orig)

        act_open_out = QAction(
            fa_icon("fa6s.file-circle-check", "#34d399"), t("ctx_open_output_dir"), self
        )
        act_open_out.setEnabled(bool(out_path and out_path.exists()))
        if out_path:
            act_open_out.triggered.connect(
                lambda: self._open_path_in_explorer(out_path, select_file=True)
            )
        menu.addAction(act_open_out)

        menu.addSeparator()

        act_sel_all = QAction(fa_icon("fa6s.check-double", "#94a3b8"), t("ctx_select_all"), self)
        act_sel_all.triggered.connect(self._select_all_rows)
        menu.addAction(act_sel_all)

        act_remove = QAction(fa_icon("fa6s.trash-can", "#ef4444"), t("ctx_remove_selected"), self)
        act_remove.triggered.connect(self._remove_selected_rows)
        menu.addAction(act_remove)

        menu.exec(self.table.viewport().mapToGlobal(pos))

    def _compress_selected_only(self, sel_ids: List[int]) -> None:
        if not sel_ids:
            return
        self.db.reset_items_to_pending(sel_ids)
        self._refresh_table_from_db()
        self._start_batch(only_ids=sel_ids)

    # ================= TABLE RENDERING & WORKER EXECUTION =================

    def _status_text_color_icon(self, raw_status: str, message: str = "") -> tuple[str, str, str]:
        t = self.i18n.t
        if raw_status == "PENDING":
            return t("status_pending"), "#94a3b8", "fa6s.clock"
        if raw_status == "PROCESSING":
            return t("status_processing"), "#38bdf8", "fa6s.spinner"
        if raw_status == "DONE":
            label = f"{t('status_done')} ({message})" if message else t("status_done")
            return label, "#10b981", "fa6s.circle-check"
        if raw_status == "SKIPPED":
            label = f"{t('status_skipped')} - {message}" if message else t("status_skipped")
            return label, "#f59e0b", "fa6s.forward-step"
        if raw_status == "FAILED":
            label = f"{t('status_failed')}: {message}" if message else t("status_failed")
            return label, "#ef4444", "fa6s.circle-xmark"
        return raw_status, "#94a3b8", "fa6s.circle-info"

    def _category_icon(self, cat: str) -> str:
        mapping = {
            "video": "fa6s.film",
            "photo": "fa6s.image",
            "pdf": "fa6s.file-pdf",
            "office": "fa6s.file-word",
            "audio_gif": "fa6s.music",
        }
        return mapping.get(cat.lower(), "fa6s.file")

    def _refresh_table_from_db(self) -> None:
        self._syncing_check_selection = True
        try:
            items = self.db.get_all_queue_items()
            self.table.setRowCount(len(items))
            self._row_map.clear()
            self._item_cache.clear()
            for row_idx, item in enumerate(items):
                item_id = int(item["id"])
                self._row_map[item_id] = row_idx
                self._item_cache[item_id] = item
                self._populate_row(row_idx, item)
            self.queue_stack.setCurrentIndex(1 if len(items) > 0 else 0)
        finally:
            self._syncing_check_selection = False
        self._update_selection_label()

    def _populate_row(self, row_idx: int, item: Dict[str, Any]) -> None:
        item_id = int(item["id"])
        self._item_cache[item_id] = item
        orig_sz = int(item.get("orig_size", 0))
        new_sz = int(item.get("new_size", 0))
        saved_sz = int(item.get("saved_bytes", 0))
        status = item.get("status", "PENDING")
        cat = item.get("category", "")

        existing_cb = self.table.item(row_idx, 0)
        prev_state = existing_cb.checkState() if existing_cb is not None else Qt.CheckState.Unchecked
        cb_item = QTableWidgetItem()
        cb_item.setFlags(
            Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsUserCheckable
        )
        cb_item.setCheckState(prev_state)
        self.table.setItem(row_idx, 0, cb_item)

        file_item = QTableWidgetItem(item.get("file_name", ""))
        file_item.setData(Qt.ItemDataRole.UserRole, item_id)
        file_item.setIcon(fa_icon(self._category_icon(cat), "#10b981"))
        self.table.setItem(row_idx, 1, file_item)

        self.table.setItem(row_idx, 2, QTableWidgetItem(cat.upper()))
        self.table.setItem(row_idx, 3, QTableWidgetItem(format_bytes(orig_sz)))
        self.table.setItem(
            row_idx, 4, QTableWidgetItem(format_bytes(new_sz) if new_sz > 0 else "—")
        )

        if saved_sz > 0 and orig_sz > 0:
            pct = (saved_sz / orig_sz) * 100.0
            saved_str = f"{format_bytes(saved_sz)} (-{pct:.1f}%)"
        else:
            saved_str = "—"
        self.table.setItem(row_idx, 5, QTableWidgetItem(saved_str))

        st_label, color_hex, st_icon = self._status_text_color_icon(status, item.get("message", ""))
        st_item = QTableWidgetItem(st_label)
        st_item.setIcon(fa_icon(st_icon, color_hex))
        st_item.setForeground(QColor(color_hex))
        self.table.setItem(row_idx, 6, st_item)

    def _start_batch(self, only_ids: Optional[List[int]] = None) -> None:
        pending = self.db.get_pending_items()
        if only_ids is not None:
            id_set = set(only_ids)
            pending = [it for it in pending if it["id"] in id_set]

        if not pending:
            QMessageBox.information(self, APP_NAME, self.i18n.t("msg_no_files"))
            return

        if self.config.get("output_mode") == "custom_folder":
            custom_dir = self.txt_custom_out.text().strip()
            if not custom_dir:
                self._browse_custom_output_dir()
                if not self.txt_custom_out.text().strip():
                    return

        if self.config.get("output_mode") == "overwrite":
            dlg = OverwriteConfirmDialog(self.i18n, self)
            if dlg.exec() != OverwriteConfirmDialog.DialogCode.Accepted:
                return

        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_cancel.setEnabled(True)
        self.btn_clear_queue.setEnabled(False)
        self.btn_remove_sel.setEnabled(False)
        self._is_paused = False
        self.btn_pause.setText(self.i18n.t("btn_pause"))
        self.btn_pause.setIcon(fa_icon("fa6s.pause", "#f59e0b"))
        self.progress_bar.setValue(0)

        self.worker = BatchWorker(
            db=self.db,
            settings=self.config.data,
            on_item_updated=lambda it: self.sig_item_updated.emit(it),
            on_progress=lambda cur, tot: self.sig_progress.emit(cur, tot),
            on_finished=lambda summ: self.sig_finished.emit(summ),
            only_item_ids=only_ids,
        )
        self.worker.start_async()

    def _toggle_pause(self) -> None:
        if not self.worker:
            return
        if not self._is_paused:
            self.worker.pause()
            self._is_paused = True
            self.btn_pause.setText(self.i18n.t("btn_resume"))
            self.btn_pause.setIcon(fa_icon("fa6s.play", "#10b981"))
        else:
            self.worker.resume()
            self._is_paused = False
            self.btn_pause.setText(self.i18n.t("btn_pause"))
            self.btn_pause.setIcon(fa_icon("fa6s.pause", "#f59e0b"))

    def _cancel_batch(self) -> None:
        if self.worker:
            self.worker.cancel()

    def _on_worker_item_updated(self, item: Dict[str, Any]) -> None:
        row_idx = self._row_map.get(int(item["id"]))
        if row_idx is not None:
            self._syncing_check_selection = True
            try:
                self._populate_row(row_idx, item)
            finally:
                self._syncing_check_selection = False
        self._update_lifetime_footer()

    def _on_worker_progress(self, current: int, total: int) -> None:
        if total > 0:
            self.progress_bar.setValue(int((current / total) * 100))

    def _on_worker_finished(self, summary: BatchSummary) -> None:
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_cancel.setEnabled(False)
        self.btn_clear_queue.setEnabled(True)
        self._update_selection_label()
        self._is_paused = False
        self.btn_pause.setText(self.i18n.t("btn_pause"))
        self.btn_pause.setIcon(fa_icon("fa6s.pause", "#f59e0b"))

        self._update_lifetime_footer()
        self.lbl_session.setText(
            self.i18n.t(
                "footer_session",
                saved=format_bytes(summary.total_saved_bytes),
                percent=f"{summary.saved_percent:.1f}",
            )
        )

        dlg = SummarySupportDialog(self.i18n, self.db, summary=summary, parent=self)
        dlg.exec()

    def _update_lifetime_footer(self) -> None:
        stats = self.db.get_lifetime_stats()
        self.lbl_lifetime.setText(
            self.i18n.t(
                "footer_lifetime",
                saved=format_bytes(stats.get("lifetime_bytes_saved", 0)),
                count=f"{stats.get('total_files_compressed', 0):,}",
            )
        )

    def _open_about_support_dialog(self) -> None:
        dlg = SummarySupportDialog(self.i18n, self.db, summary=None, parent=self)
        dlg.exec()

    def _open_direct_support_url(self) -> None:
        info = get_support_info(self.i18n.current_lang)
        webbrowser.open(info["primary_url"])

    def _append_log_line(self, line: str) -> None:
        self.txt_logs.appendPlainText(line)
