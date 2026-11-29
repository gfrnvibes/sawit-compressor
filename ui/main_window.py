"""
SawIt (Saw it) — Main PySide6 Desktop Window
Modern UI Upgrade:
- Heading Font: Space Grotesk (Google Fonts)
- Body & Small Text Font: Bricolage Grotesque (Google Fonts)
- Vector Icons: FontAwesome 6 via qtawesome
- Refined Dropdowns (QComboBox), Slim Scrollbars, Checkboxes, SpinBoxes, and Table Cards
"""
import webbrowser
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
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
from ui.settings_panel import SettingsPanel
from ui.summary_support import SummarySupportDialog
from ui.theme import (
    BODY_FONT_FAMILY,
    HEADING_FONT_FAMILY,
    build_stylesheet,
    fa_icon,
    load_custom_fonts,
)

logger = get_logger()


class DropZoneFrame(QFrame):
    """Interactive Drag & Drop Zone with FontAwesome Cloud-Arrow-Up icon & Space Grotesk heading."""

    files_dropped = Signal(list)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumHeight(112)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._set_normal_style()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)

        top_row = QHBoxLayout()
        top_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_row.setSpacing(10)

        self.lbl_icon = QLabel()
        self.lbl_icon.setPixmap(fa_icon("fa6s.cloud-arrow-up", "#10b981").pixmap(26, 26))
        self.lbl_icon.setStyleSheet("border: none; background: transparent;")
        top_row.addWidget(self.lbl_icon)

        self.lbl_title = QLabel()
        self.lbl_title.setObjectName("DropTitle")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_title.setStyleSheet("border: none; background: transparent;")
        top_row.addWidget(self.lbl_title)
        layout.addLayout(top_row)

        self.lbl_sub = QLabel()
        self.lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_sub.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #94a3b8; border: none; background: transparent;"
        )
        layout.addWidget(self.lbl_sub)

    def _set_normal_style(self) -> None:
        self.setStyleSheet(
            "DropZoneFrame { border: 2px dashed #10b981; border-radius: 14px; "
            "background-color: rgba(16, 185, 129, 0.05); }"
        )

    def _set_hover_style(self) -> None:
        self.setStyleSheet(
            "DropZoneFrame { border: 2px solid #f59e0b; border-radius: 14px; "
            "background-color: rgba(245, 158, 11, 0.12); }"
        )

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
    """Main Desktop GUI Window for SawIt with Space Grotesk, Bricolage Grotesque & FontAwesome."""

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
        self._updating_controls = False

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setWindowIcon(fa_icon("fa6s.seedling", "#10b981"))
        self.resize(1160, 780)

        # Ensure queue starts empty by default on fresh launch
        self.db.clear_queue()

        self._build_ui()
        self._apply_theme()
        self._retranslate_ui()
        self._refresh_table_from_db()
        self._update_lifetime_footer()

        # Connect thread-safe signals
        self.sig_item_updated.connect(self._on_worker_item_updated)
        self.sig_progress.connect(self._on_worker_progress)
        self.sig_finished.connect(self._on_worker_finished)
        self.sig_log_line.connect(self._append_log_line)

        register_log_listener(lambda line: self.sig_log_line.emit(line))
        self.i18n.on_language_changed(self._retranslate_ui)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(12)
        root.setContentsMargins(18, 14, 18, 14)

        # 1. Header Bar (Brand + Tagline + Hardware Badge + Theme + Live Language Switcher)
        header = QHBoxLayout()
        header.setSpacing(10)

        brand_col = QVBoxLayout()
        brand_col.setSpacing(2)
        brand_row = QHBoxLayout()
        brand_row.setSpacing(8)

        self.lbl_brand_icon = QLabel()
        self.lbl_brand_icon.setPixmap(fa_icon("fa6s.seedling", "#10b981").pixmap(26, 26))
        brand_row.addWidget(self.lbl_brand_icon)

        self.lbl_brand = QLabel(APP_NAME)
        self.lbl_brand.setObjectName("BrandTitle")
        brand_row.addWidget(self.lbl_brand)
        brand_row.addStretch()
        brand_col.addLayout(brand_row)

        self.lbl_tagline = QLabel()
        self.lbl_tagline.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #f59e0b; font-weight: 600;"
        )
        brand_col.addWidget(self.lbl_tagline)
        header.addLayout(brand_col)

        header.addStretch()

        # Hardware Acceleration Badge
        self.hw_frame = QFrame()
        self.hw_frame.setStyleSheet(
            "QFrame { background-color: rgba(16, 185, 129, 0.12); "
            "border: 1px solid #10b981; border-radius: 8px; padding: 4px 10px; }"
        )
        hw_layout = QHBoxLayout(self.hw_frame)
        hw_layout.setContentsMargins(6, 3, 6, 3)
        hw_layout.setSpacing(6)
        hw_ico = QLabel()
        hw_ico.setPixmap(fa_icon("fa6s.microchip", "#10b981").pixmap(15, 15))
        hw_ico.setStyleSheet("border: none;")
        hw_layout.addWidget(hw_ico)

        self.lbl_hw_badge = QLabel()
        self.lbl_hw_badge.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; color: #10b981; font-weight: 700; font-size: 12px; border: none;"
        )
        hw_layout.addWidget(self.lbl_hw_badge)
        header.addWidget(self.hw_frame)

        # About & Support Button
        self.btn_about = QPushButton()
        self.btn_about.setIcon(fa_icon("fa6s.heart", "#f59e0b"))
        self.btn_about.setIconSize(QSize(15, 15))
        self.btn_about.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_about.setStyleSheet(
            "QPushButton { background-color: rgba(245, 158, 11, 0.14); color: #f59e0b; "
            "border: 1px solid #f59e0b; border-radius: 8px; padding: 6px 12px; font-weight: 700; } "
            "QPushButton:hover { background-color: rgba(245, 158, 11, 0.24); }"
        )
        self.btn_about.clicked.connect(self._open_about_support_dialog)
        header.addWidget(self.btn_about)

        # Theme Toggle Button
        self.btn_theme = QPushButton()
        self.btn_theme.setIcon(fa_icon("fa6s.circle-half-stroke", "#10b981"))
        self.btn_theme.setIconSize(QSize(15, 15))
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.clicked.connect(self._toggle_theme)
        header.addWidget(self.btn_theme)

        # Language Selector with FontAwesome Globe Icon
        self.lbl_lang = QLabel()
        self.lbl_lang.setStyleSheet("font-weight: 600;")
        header.addWidget(self.lbl_lang)

        self.cmb_lang = QComboBox()
        self.cmb_lang.setMinimumWidth(175)
        globe_ico = fa_icon("fa6s.globe", "#10b981")
        for code, display in SUPPORTED_LANGUAGES.items():
            self.cmb_lang.addItem(globe_ico, display, code)
        idx_l = self.cmb_lang.findData(self.i18n.current_lang)
        if idx_l >= 0:
            self.cmb_lang.setCurrentIndex(idx_l)
        self.cmb_lang.currentIndexChanged.connect(self._on_language_selected)
        header.addWidget(self.cmb_lang)

        root.addLayout(header)

        # 2. Drag & Drop Zone
        self.drop_zone = DropZoneFrame()
        self.drop_zone.files_dropped.connect(self._handle_added_paths)
        root.addWidget(self.drop_zone)

        # 3. Quick Controls Bar (Profile, Output Mode, Category Filters)
        ctrl_frame = QFrame()
        ctrl_frame.setObjectName("ControlCard")
        ctrl_layout = QVBoxLayout(ctrl_frame)
        ctrl_layout.setContentsMargins(14, 10, 14, 10)
        ctrl_layout.setSpacing(10)

        row1 = QHBoxLayout()
        row1.setSpacing(10)
        self.lbl_profile = QLabel()
        self.lbl_profile.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_profile)

        self.cmb_profile = QComboBox()
        self.cmb_profile.setMinimumWidth(285)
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

        row1.addSpacing(12)
        self.lbl_out_mode = QLabel()
        self.lbl_out_mode.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_out_mode)

        self.cmb_out_mode = QComboBox()
        self.cmb_out_mode.setMinimumWidth(285)
        self.cmb_out_mode.addItem(fa_icon("fa6s.copy", "#10b981"), "", "safe_copy")
        self.cmb_out_mode.addItem(fa_icon("fa6s.triangle-exclamation", "#ef4444"), "", "overwrite")
        self.cmb_out_mode.currentIndexChanged.connect(self._on_output_mode_changed)
        row1.addWidget(self.cmb_out_mode)

        row1.addStretch()
        self.chk_skip_comp = QCheckBox()
        self.chk_skip_comp.setChecked(bool(self.config.get("skip_already_compressed", True)))
        self.chk_skip_comp.stateChanged.connect(self._on_filter_changed)
        row1.addWidget(self.chk_skip_comp)
        ctrl_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(12)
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
        self.spn_min_kb.setMinimumWidth(105)
        self.spn_min_kb.setRange(0, 102400)
        self.spn_min_kb.setSuffix(" KB")
        self.spn_min_kb.setValue(int(self.config.get("min_file_size_kb", 0)))
        self.spn_min_kb.valueChanged.connect(self._on_filter_changed)
        row2.addWidget(self.spn_min_kb)

        ctrl_layout.addLayout(row2)
        root.addWidget(ctrl_frame)

        # 4. Tabs: Queue Table | Advanced Settings | Live Logs
        self.tabs = QTabWidget()

        # Tab 1: Queue
        queue_tab = QWidget()
        q_layout = QVBoxLayout(queue_tab)
        q_layout.setContentsMargins(12, 12, 12, 12)
        q_layout.setSpacing(10)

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

        self.btn_clear_queue = QPushButton()
        self.btn_clear_queue.setIcon(fa_icon("fa6s.trash-can", "#ef4444"))
        self.btn_clear_queue.setIconSize(QSize(14, 14))
        self.btn_clear_queue.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear_queue.clicked.connect(self._clear_queue)
        q_toolbar.addWidget(self.btn_clear_queue)

        q_toolbar.addStretch()

        self.btn_start = QPushButton()
        self.btn_start.setObjectName("PrimaryStartButton")
        self.btn_start.setIcon(fa_icon("fa6s.bolt", "#06120e"))
        self.btn_start.setIconSize(QSize(15, 15))
        self.btn_start.setMinimumHeight(38)
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(self._start_batch)
        q_toolbar.addWidget(self.btn_start)

        self.btn_pause = QPushButton()
        self.btn_pause.setIcon(fa_icon("fa6s.pause", "#f59e0b"))
        self.btn_pause.setIconSize(QSize(14, 14))
        self.btn_pause.setMinimumHeight(38)
        self.btn_pause.setEnabled(False)
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.clicked.connect(self._toggle_pause)
        q_toolbar.addWidget(self.btn_pause)

        self.btn_cancel = QPushButton()
        self.btn_cancel.setIcon(fa_icon("fa6s.stop", "#ef4444"))
        self.btn_cancel.setIconSize(QSize(14, 14))
        self.btn_cancel.setMinimumHeight(38)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.clicked.connect(self._cancel_batch)
        q_toolbar.addWidget(self.btn_cancel)

        q_layout.addLayout(q_toolbar)

        # Stacked Widget: Page 0 = Empty Queue Hint Placeholder, Page 1 = Active Queue Table
        self.queue_stack = QStackedWidget()

        self.empty_placeholder = QFrame()
        self.empty_placeholder.setStyleSheet(
            "QFrame { border: 1px dashed rgba(148, 163, 184, 0.35); border-radius: 10px; "
            "background-color: rgba(15, 23, 42, 0.25); }"
        )
        ep_layout = QVBoxLayout(self.empty_placeholder)
        ep_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ep_layout.setSpacing(8)

        self.lbl_empty_icon = QLabel()
        self.lbl_empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty_icon.setPixmap(fa_icon("fa6s.layer-group", "#64748b").pixmap(36, 36))
        self.lbl_empty_icon.setStyleSheet("border: none; background: transparent;")
        ep_layout.addWidget(self.lbl_empty_icon)

        self.lbl_empty_title = QLabel()
        self.lbl_empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty_title.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 16px; font-weight: 700; "
            "color: #94a3b8; border: none; background: transparent;"
        )
        ep_layout.addWidget(self.lbl_empty_title)

        self.lbl_empty_hint = QLabel()
        self.lbl_empty_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty_hint.setWordWrap(True)
        self.lbl_empty_hint.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 13px; color: #64748b; "
            "border: none; background: transparent; max-width: 520px;"
        )
        ep_layout.addWidget(self.lbl_empty_hint)
        self.queue_stack.addWidget(self.empty_placeholder)

        self.table = QTableWidget(0, 6)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(34)
        self.table.verticalHeader().setVisible(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col_idx in range(1, 6):
            header_view.setSectionResizeMode(col_idx, QHeaderView.ResizeMode.ResizeToContents)
        self.queue_stack.addWidget(self.table)

        q_layout.addWidget(self.queue_stack, stretch=1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(18)
        q_layout.addWidget(self.progress_bar)
        self.tabs.addTab(queue_tab, fa_icon("fa6s.list-check", "#ffffff"), "")

        # Tab 2: Detailed Settings
        self.settings_panel = SettingsPanel(self.config, self.i18n, self)
        self.tabs.addTab(self.settings_panel, fa_icon("fa6s.sliders", "#10b981"), "")

        # Tab 3: Activity Logs
        log_tab = QWidget()
        l_layout = QVBoxLayout(log_tab)
        l_layout.setContentsMargins(12, 12, 12, 12)
        self.txt_logs = QPlainTextEdit()
        self.txt_logs.setReadOnly(True)
        l_layout.addWidget(self.txt_logs)
        self.tabs.addTab(log_tab, fa_icon("fa6s.terminal", "#10b981"), "")

        self.tabs.setIconSize(QSize(16, 16))
        self.tabs.currentChanged.connect(self._update_tab_icons)
        self._update_tab_icons(self.tabs.currentIndex())

        root.addWidget(self.tabs, stretch=1)

        # 5. Footer Status Bar (Lifetime Space Saved Counter + Session Stats + Smart Locale Support Button)
        footer = QHBoxLayout()
        footer.setSpacing(12)

        self.life_pill = QFrame()
        self.life_pill.setStyleSheet(
            "QFrame { background-color: rgba(245, 158, 11, 0.14); "
            "border: 1px solid #f59e0b; border-radius: 8px; padding: 4px 10px; }"
        )
        lp_layout = QHBoxLayout(self.life_pill)
        lp_layout.setContentsMargins(6, 3, 6, 3)
        lp_layout.setSpacing(6)
        lp_ico = QLabel()
        lp_ico.setPixmap(fa_icon("fa6s.award", "#f59e0b").pixmap(16, 16))
        lp_ico.setStyleSheet("border: none;")
        lp_layout.addWidget(lp_ico)

        self.lbl_lifetime = QLabel()
        self.lbl_lifetime.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; color: #f59e0b; font-weight: 700; font-size: 13px; border: none;"
        )
        lp_layout.addWidget(self.lbl_lifetime)
        footer.addWidget(self.life_pill)

        self.lbl_session = QLabel()
        self.lbl_session.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 13px; color: #10b981; font-weight: 700; padding: 0 6px;"
        )
        footer.addWidget(self.lbl_session)

        footer.addStretch()

        self.btn_footer_support = QPushButton()
        self.btn_footer_support.setIcon(fa_icon("fa6s.mug-hot", "#090d16"))
        self.btn_footer_support.setIconSize(QSize(15, 15))
        self.btn_footer_support.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_footer_support.setStyleSheet(
            f"QPushButton {{ font-family: '{HEADING_FONT_FAMILY}'; background-color: #f59e0b; color: #090d16; "
            "font-weight: 700; padding: 7px 16px; border-radius: 8px; border: none; } "
            "QPushButton:hover { background-color: #fbbf24; }"
        )
        self.btn_footer_support.clicked.connect(self._open_direct_support_url)
        footer.addWidget(self.btn_footer_support)

        root.addLayout(footer)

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

    def _update_tab_icons(self, active_idx: int) -> None:
        """Ensure active tab icon is pure white (#ffffff) for high contrast against emerald green tab."""
        tab_icons = ["fa6s.list-check", "fa6s.sliders", "fa6s.terminal"]
        for i, icon_name in enumerate(tab_icons):
            color = "#ffffff" if i == active_idx else "#10b981"
            self.tabs.setTabIcon(i, fa_icon(icon_name, color))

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

        self.lbl_tagline.setText(t("app_tagline"))
        self.lbl_hw_badge.setText(t("hw_badge", hw=self.caps.badge_text))
        self.btn_about.setText(t("btn_about_support"))
        self.btn_theme.setText(t("btn_theme_toggle"))
        self.lbl_lang.setText(t("lbl_language"))

        self.drop_zone.lbl_title.setText(t("drop_title"))
        self.drop_zone.lbl_sub.setText(t("drop_subtitle"))

        self.lbl_profile.setText(t("lbl_profile"))
        for i, p_key in enumerate(PROFILES.keys()):
            name_key = PROFILES[p_key]["name_key"]
            self.cmb_profile.setItemText(i, t(name_key))

        self.lbl_out_mode.setText(t("lbl_output_mode"))
        self.cmb_out_mode.setItemText(0, t("mode_safe_copy"))
        self.cmb_out_mode.setItemText(1, t("mode_overwrite"))

        self.chk_skip_comp.setText(t("chk_skip_compressed"))
        self.lbl_cats.setText(t("lbl_categories"))
        self.chk_cat_video.setText(t("cat_video"))
        self.chk_cat_photo.setText(t("cat_photo"))
        self.chk_cat_pdf.setText(t("cat_pdf"))
        self.chk_cat_office.setText(t("cat_office"))
        self.chk_cat_audio.setText(t("cat_audio_gif"))
        self.lbl_min_size.setText(t("lbl_min_size"))

        self.tabs.setTabText(0, t("tab_queue"))
        self.tabs.setTabText(1, t("tab_settings"))
        self.tabs.setTabText(2, t("tab_logs"))

        self.btn_add_files.setText(t("btn_add_files"))
        self.btn_add_folder.setText(t("btn_add_folder"))
        self.btn_clear_queue.setText(t("btn_clear_queue"))
        self.btn_start.setText(t("btn_start"))
        self.btn_pause.setText(t("btn_resume") if self._is_paused else t("btn_pause"))
        self.btn_cancel.setText(t("btn_cancel"))

        self.lbl_empty_title.setText(t("empty_queue_title"))
        self.lbl_empty_hint.setText(t("empty_queue_hint"))

        self.table.setHorizontalHeaderLabels(
            [
                t("col_file"),
                t("col_category"),
                t("col_orig_size"),
                t("col_new_size"),
                t("col_saved"),
                t("col_status"),
            ]
        )

        self.btn_footer_support.setText(t("btn_support"))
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

    def _update_output_mode_highlight(self) -> None:
        is_overwrite = self.cmb_out_mode.currentData() == "overwrite"
        if is_overwrite:
            self.cmb_out_mode.setStyleSheet(
                "QComboBox { background-color: rgba(220, 38, 38, 0.16); color: #ef4444; "
                "border: 1.5px solid #ef4444; border-radius: 8px; padding: 6px 32px 6px 12px; font-weight: 700; }"
            )
        else:
            self.cmb_out_mode.setStyleSheet("")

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
            self.tabs.setCurrentIndex(0)

    def _clear_queue(self) -> None:
        self.db.clear_queue()
        self._refresh_table_from_db()
        self.progress_bar.setValue(0)
        self.lbl_session.setText("")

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
        items = self.db.get_all_queue_items()
        self.table.setRowCount(len(items))
        self._row_map.clear()
        for row_idx, item in enumerate(items):
            self._row_map[item["id"]] = row_idx
            self._populate_row(row_idx, item)
        self.queue_stack.setCurrentIndex(1 if len(items) > 0 else 0)

    def _populate_row(self, row_idx: int, item: Dict[str, Any]) -> None:
        orig_sz = int(item.get("orig_size", 0))
        new_sz = int(item.get("new_size", 0))
        saved_sz = int(item.get("saved_bytes", 0))
        status = item.get("status", "PENDING")
        cat = item.get("category", "")

        file_item = QTableWidgetItem(item.get("file_name", ""))
        file_item.setIcon(fa_icon(self._category_icon(cat), "#10b981"))
        self.table.setItem(row_idx, 0, file_item)

        self.table.setItem(row_idx, 1, QTableWidgetItem(cat.upper()))
        self.table.setItem(row_idx, 2, QTableWidgetItem(format_bytes(orig_sz)))
        self.table.setItem(
            row_idx, 3, QTableWidgetItem(format_bytes(new_sz) if new_sz > 0 else "—")
        )

        if saved_sz > 0 and orig_sz > 0:
            pct = (saved_sz / orig_sz) * 100.0
            saved_str = f"{format_bytes(saved_sz)} (-{pct:.1f}%)"
        else:
            saved_str = "—"
        self.table.setItem(row_idx, 4, QTableWidgetItem(saved_str))

        st_label, color_hex, st_icon = self._status_text_color_icon(status, item.get("message", ""))
        st_item = QTableWidgetItem(st_label)
        st_item.setIcon(fa_icon(st_icon, color_hex))
        st_item.setForeground(QColor(color_hex))
        self.table.setItem(row_idx, 5, st_item)

    def _start_batch(self) -> None:
        pending = self.db.get_pending_items()
        if not pending:
            QMessageBox.information(self, APP_NAME, self.i18n.t("msg_no_files"))
            return

        # If In-Place Overwrite mode is active, enforce strict localized confirmation modal
        if self.config.get("output_mode") == "overwrite":
            dlg = OverwriteConfirmDialog(self.i18n, self)
            if dlg.exec() != OverwriteConfirmDialog.DialogCode.Accepted:
                return

        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_cancel.setEnabled(True)
        self.btn_clear_queue.setEnabled(False)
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
        row_idx = self._row_map.get(item["id"])
        if row_idx is not None:
            self._populate_row(row_idx, item)
        self._update_lifetime_footer()

    def _on_worker_progress(self, current: int, total: int) -> None:
        if total > 0:
            self.progress_bar.setValue(int((current / total) * 100))

    def _on_worker_finished(self, summary: BatchSummary) -> None:
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_cancel.setEnabled(False)
        self.btn_clear_queue.setEnabled(True)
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
