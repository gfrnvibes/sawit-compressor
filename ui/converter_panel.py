"""
SawIt (Saw it) v2.0 — Universal Converter & PDF Studio Panel
Supports 4 Studio Modes:
1. 'video_audio': Video <-> Video (MP4, MKV, MOV, WEBM, AVI), Video -> GIF, Video/Audio -> MP3/WAV/FLAC/M4A
2. 'image_icon': Photo <-> WEBP/JPG/PNG/AVIF/TIFF/BMP & Multi-Size Windows .ICO Generator
3. 'pdf_toolkit': Merge PDFs (with Move Up/Down reordering), Split PDF, Images -> PDF (A4/Fit), PDF -> Images (JPG/PNG)
4. 'office_pdf': PDF -> Editable Word (.DOCX) & Office (.DOCX/.PPTX/.XLSX) -> PDF
"""
import os
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDropEvent, QMouseEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.config import APP_NAME, CATEGORY_EXTENSIONS, ConfigManager, format_bytes
from core.engines.converter import (
    convert_image_format,
    convert_video_or_audio,
    images_to_pdf,
    merge_pdfs,
    office_to_pdf,
    pdf_to_images,
    pdf_to_word_docx,
    split_pdf,
)
from core.i18n import I18nManager
from core.logger import get_logger
from ui.theme import (
    BODY_FONT_FAMILY,
    HEADING_FONT_FAMILY,
    configure_combo_no_elide,
    fa_icon,
)

logger = get_logger()


STUDIO_MODE_TARGETS: Dict[str, List[tuple[str, str]]] = {
    "video_audio": [
        ("MP4 Video (H.265 / H.264 Universal)", "mp4"),
        ("MKV Video (Matroska Container)", "mkv"),
        ("MOV Video (Apple QuickTime)", "mov"),
        ("WEBM Video (VP9 Web Video)", "webm"),
        ("AVI Video (Legacy Compatible)", "avi"),
        ("Animated GIF (2-Pass Palette Optimizer)", "gif"),
        ("MP3 Audio (Extract Audio / Music)", "mp3"),
        ("WAV Audio (Lossless 16-bit PCM)", "wav"),
        ("FLAC Audio (Lossless Compressed)", "flac"),
        ("M4A / AAC Audio", "m4a"),
        ("OGG Vorbis Audio", "ogg"),
    ],
    "image_icon": [
        ("WEBP Image (Modern Web & High Compression)", "webp"),
        ("JPG / JPEG Photo (Universal)", "jpg"),
        ("PNG Image (Lossless Transparency)", "png"),
        ("ICO App Icon (Multi-Size 16..256px)", "ico"),
        ("AVIF Image (Next-Gen Ultra Compression)", "avif"),
        ("TIFF Image (Print & Archival)", "tiff"),
        ("BMP Bitmap", "bmp"),
    ],
    "pdf_toolkit": [
        ("Merge PDFs (Gabungkan Banyak PDF Jadi 1 File)", "merge_pdf"),
        ("Images ➔ 1 Combined PDF (Gabung Foto ke 1 PDF)", "images_to_single_pdf"),
        ("Images ➔ Separate PDFs (Setiap Foto Jadi PDF)", "images_to_separate_pdfs"),
        ("PDF ➔ JPG Images (Ekstrak Halaman PDF ke Foto JPG)", "pdf_to_jpg"),
        ("PDF ➔ PNG Images (Ekstrak Halaman PDF ke PNG)", "pdf_to_png"),
        ("Split / Extract PDF Range (Ambil Halaman Tertentu)", "split_extract"),
        ("Split PDF into Single Pages (Pecah Semua Halaman)", "split_all"),
    ],
    "office_pdf": [
        ("PDF ➔ Microsoft Word (.DOCX Editable Document)", "pdf_to_docx"),
        ("Office (.DOCX / .PPTX / .XLSX) ➔ PDF Document", "office_to_pdf"),
    ],
}


class ConverterDropBanner(QFrame):
    """Interactive Drag & Drop Banner for the Converter Studio (Left-Click opens File Explorer)."""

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
        else:
            self.setMinimumHeight(210)
            layout = QVBoxLayout(self)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.setSpacing(10)

            self.lbl_icon = QLabel()
            self.lbl_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_icon.setPixmap(fa_icon("fa6s.arrows-rotate", "#10b981").pixmap(44, 44))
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

    def _set_normal_style(self) -> None:
        radius = "8px" if self.compact else "12px"
        self.setStyleSheet(
            f"ConverterDropBanner {{ border: 2px dashed #262934; border-radius: {radius}; "
            "background-color: rgba(23, 25, 31, 0.65); } "
            f"ConverterDropBanner:hover {{ border: 2px solid #10b981; background-color: rgba(16, 185, 129, 0.08); }}"
        )

    def _set_hover_style(self) -> None:
        radius = "8px" if self.compact else "12px"
        self.setStyleSheet(
            f"ConverterDropBanner {{ border: 2px solid #f59e0b; border-radius: {radius}; "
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


class ConverterPanel(QWidget):
    """
    Universal Converter & PDF Toolkit Studio Panel.
    Can be switched directly to 'video_audio', 'image_icon', 'pdf_toolkit', or 'office_pdf'.
    """

    sig_row_status = Signal(int, str, str, str)  # row, status_text, color_hex, out_path
    sig_progress = Signal(int, int)
    sig_finished = Signal(int, int)  # success_count, fail_count

    def __init__(self, config: ConfigManager, i18n: I18nManager, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.i18n = i18n
        self.active_mode = "video_audio"
        self.files_list: List[Dict[str, Any]] = []
        self._is_running = False

        self._build_ui()
        self.set_studio_mode("video_audio")

        self.sig_row_status.connect(self._on_row_status_updated)
        self.sig_progress.connect(self._on_progress_updated)
        self.sig_finished.connect(self._on_batch_finished)
        self.i18n.on_language_changed(self._retranslate_ui)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # 1. Top Configuration Card (Active Tool Mode | Target Format/Action | Dynamic Options)
        cfg_card = QFrame()
        cfg_card.setObjectName("ControlCard")
        cfg_layout = QVBoxLayout(cfg_card)
        cfg_layout.setContentsMargins(16, 12, 16, 12)
        cfg_layout.setSpacing(10)

        row1 = QHBoxLayout()
        row1.setSpacing(10)

        self.lbl_tool = QLabel()
        self.lbl_tool.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_tool)

        self.cmb_mode = QComboBox()
        self.cmb_mode.addItem(fa_icon("fa6s.film", "#a855f7"), "", "video_audio")
        self.cmb_mode.addItem(fa_icon("fa6s.image", "#38bdf8"), "", "image_icon")
        self.cmb_mode.addItem(fa_icon("fa6s.file-pdf", "#ef4444"), "", "pdf_toolkit")
        self.cmb_mode.addItem(fa_icon("fa6s.file-word", "#f59e0b"), "", "office_pdf")
        self.cmb_mode.currentIndexChanged.connect(self._on_mode_combo_changed)
        row1.addWidget(self.cmb_mode)

        row1.addSpacing(8)
        self.lbl_target = QLabel()
        self.lbl_target.setStyleSheet("font-weight: 600;")
        row1.addWidget(self.lbl_target)

        self.cmb_target = QComboBox()
        self.cmb_target.currentIndexChanged.connect(self._update_dynamic_fields_visibility)
        row1.addWidget(self.cmb_target)

        row1.addStretch()
        self.chk_also_compress = QCheckBox()
        self.chk_also_compress.setChecked(True)
        row1.addWidget(self.chk_also_compress)
        cfg_layout.addLayout(row1)

        # Row 2: Context-sensitive options (Page Range | Layout/DPI | Merged Filename)
        self.dynamic_row_widget = QWidget()
        self.dynamic_row_widget.setStyleSheet("background: transparent;")
        row2 = QHBoxLayout(self.dynamic_row_widget)
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(10)

        self.lbl_pages = QLabel()
        self.lbl_pages.setStyleSheet("font-weight: 600;")
        row2.addWidget(self.lbl_pages)

        self.txt_pages = QLineEdit("all")
        self.txt_pages.setFixedWidth(120)
        self.txt_pages.setPlaceholderText("all, 1-3, 5")
        row2.addWidget(self.txt_pages)

        self.lbl_dpi = QLabel()
        self.lbl_dpi.setStyleSheet("font-weight: 600;")
        row2.addWidget(self.lbl_dpi)

        self.cmb_layout_dpi = QComboBox()
        self.cmb_layout_dpi.addItem("Fit to Image Size / 150 DPI", "fit_150")
        self.cmb_layout_dpi.addItem("A4 Portrait / 300 DPI (High)", "a4_p_300")
        self.cmb_layout_dpi.addItem("A4 Landscape", "a4_l")
        configure_combo_no_elide(self.cmb_layout_dpi)
        row2.addWidget(self.cmb_layout_dpi)

        self.lbl_merged_name = QLabel()
        self.lbl_merged_name.setStyleSheet("font-weight: 600;")
        row2.addWidget(self.lbl_merged_name)

        self.txt_merged_name = QLineEdit("SawIt_Merged_Output.pdf")
        self.txt_merged_name.setMinimumWidth(190)
        row2.addWidget(self.txt_merged_name)

        row2.addStretch()
        cfg_layout.addWidget(self.dynamic_row_widget)
        root.addWidget(cfg_card)

        # 2. Action Toolbar (Add Files | Add Folder | Move Up | Move Down | Remove | Clear | Start Conversion)
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.btn_add_files = QPushButton()
        self.btn_add_files.setIcon(fa_icon("fa6s.file-circle-plus", "#10b981"))
        self.btn_add_files.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_files.clicked.connect(self._browse_files)
        toolbar.addWidget(self.btn_add_files)

        self.btn_add_folder = QPushButton()
        self.btn_add_folder.setIcon(fa_icon("fa6s.folder-plus", "#f59e0b"))
        self.btn_add_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_folder.clicked.connect(self._browse_folder)
        toolbar.addWidget(self.btn_add_folder)

        self.btn_up = QPushButton()
        self.btn_up.setIcon(fa_icon("fa6s.arrow-up", "#38bdf8"))
        self.btn_up.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_up.clicked.connect(self._move_selected_up)
        toolbar.addWidget(self.btn_up)

        self.btn_down = QPushButton()
        self.btn_down.setIcon(fa_icon("fa6s.arrow-down", "#38bdf8"))
        self.btn_down.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_down.clicked.connect(self._move_selected_down)
        toolbar.addWidget(self.btn_down)

        self.btn_remove = QPushButton()
        self.btn_remove.setIcon(fa_icon("fa6s.user-minus", "#f87171"))
        self.btn_remove.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_remove.clicked.connect(self._remove_selected)
        toolbar.addWidget(self.btn_remove)

        self.btn_clear = QPushButton()
        self.btn_clear.setIcon(fa_icon("fa6s.trash-can", "#ef4444"))
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.clicked.connect(self._clear_all)
        toolbar.addWidget(self.btn_clear)

        toolbar.addStretch()

        self.btn_run = QPushButton()
        self.btn_run.setObjectName("PrimaryStartButton")
        self.btn_run.setIcon(fa_icon("fa6s.wand-magic-sparkles", "#04130e"))
        self.btn_run.setIconSize(QSize(15, 15))
        self.btn_run.setMinimumHeight(36)
        self.btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run.clicked.connect(self._start_conversion_batch)
        toolbar.addWidget(self.btn_run)

        root.addLayout(toolbar)

        # 3. Stacked View: Page 0 = Empty Big Drop Banner, Page 1 = Compact Drop Banner + Table
        self.stack = QStackedWidget()

        self.empty_drop = ConverterDropBanner(compact=False)
        self.empty_drop.files_dropped.connect(self.add_paths)
        self.empty_drop.clicked.connect(self._browse_files)
        self.stack.addWidget(self.empty_drop)

        table_page = QWidget()
        tp_layout = QVBoxLayout(table_page)
        tp_layout.setContentsMargins(0, 0, 0, 0)
        tp_layout.setSpacing(8)

        self.compact_drop = ConverterDropBanner(compact=True)
        self.compact_drop.files_dropped.connect(self.add_paths)
        self.compact_drop.clicked.connect(self._browse_files)
        tp_layout.addWidget(self.compact_drop)

        self.table = QTableWidget(0, 5)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.verticalHeader().setVisible(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.cellDoubleClicked.connect(self._on_row_double_clicked)

        hv = self.table.horizontalHeader()
        hv.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hv.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hv.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hv.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hv.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        tp_layout.addWidget(self.table, stretch=1)
        self.stack.addWidget(table_page)

        root.addWidget(self.stack, stretch=1)

        # 4. Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(28)
        root.addWidget(self.progress_bar)

        self._retranslate_ui()

    def set_studio_mode(self, mode_key: str, sub_target: Optional[str] = None) -> None:
        """Programmatically switch converter studio mode (from Sidebar or Home Bento Card)."""
        if mode_key not in STUDIO_MODE_TARGETS:
            mode_key = "video_audio"
        self.active_mode = mode_key

        idx = self.cmb_mode.findData(mode_key)
        if idx >= 0 and self.cmb_mode.currentIndex() != idx:
            self.cmb_mode.blockSignals(True)
            self.cmb_mode.setCurrentIndex(idx)
            self.cmb_mode.blockSignals(False)

        self._populate_targets_for_mode(mode_key)
        if sub_target:
            t_idx = self.cmb_target.findData(sub_target)
            if t_idx >= 0:
                self.cmb_target.setCurrentIndex(t_idx)
        self._update_dynamic_fields_visibility()

    def _on_mode_combo_changed(self) -> None:
        mode_key = self.cmb_mode.currentData() or "video_audio"
        self.active_mode = mode_key
        self._populate_targets_for_mode(mode_key)
        self._update_dynamic_fields_visibility()

    def _populate_targets_for_mode(self, mode_key: str) -> None:
        self.cmb_target.blockSignals(True)
        self.cmb_target.clear()
        for label, code in STUDIO_MODE_TARGETS.get(mode_key, []):
            self.cmb_target.addItem(label, code)
        self.cmb_target.blockSignals(False)
        configure_combo_no_elide(self.cmb_target)

    def _update_dynamic_fields_visibility(self) -> None:
        target_code = str(self.cmb_target.currentData() or "")
        show_pages = target_code in ("pdf_to_jpg", "pdf_to_png", "split_extract", "pdf_to_docx")
        show_dpi = target_code in ("images_to_single_pdf", "images_to_separate_pdfs", "pdf_to_jpg", "pdf_to_png")
        show_merged_name = target_code in ("merge_pdf", "images_to_single_pdf")

        self.lbl_pages.setVisible(show_pages)
        self.txt_pages.setVisible(show_pages)
        self.lbl_dpi.setVisible(show_dpi)
        self.cmb_layout_dpi.setVisible(show_dpi)
        self.lbl_merged_name.setVisible(show_merged_name)
        self.txt_merged_name.setVisible(show_merged_name)
        self.dynamic_row_widget.setVisible(show_pages or show_dpi or show_merged_name)

    def _retranslate_ui(self, *_args) -> None:
        t = self.i18n.t
        self.lbl_tool.setText(t("conv_lbl_tool"))
        self.cmb_mode.setItemText(0, t("nav_conv_video"))
        self.cmb_mode.setItemText(1, t("nav_conv_image"))
        self.cmb_mode.setItemText(2, t("nav_conv_pdf"))
        self.cmb_mode.setItemText(3, t("nav_conv_office"))

        self.lbl_target.setText(t("conv_lbl_target"))
        self.chk_also_compress.setText(t("conv_chk_also_compress"))
        self.lbl_pages.setText(t("conv_lbl_pages"))
        self.lbl_dpi.setText(t("conv_lbl_dpi"))
        self.lbl_merged_name.setText(t("conv_out_filename"))

        self.btn_add_files.setText(t("btn_add_files"))
        self.btn_add_folder.setText(t("btn_add_folder"))
        self.btn_up.setText(t("conv_btn_up"))
        self.btn_down.setText(t("conv_btn_down"))
        self.btn_remove.setText(t("btn_remove_selected"))
        self.btn_clear.setText(t("btn_clear_queue"))
        self.btn_run.setText(t("conv_btn_run"))

        self.empty_drop.lbl_title.setText(t("drop_title"))
        self.empty_drop.lbl_sub.setText(t("drop_subtitle"))
        self.compact_drop.lbl_title.setText(t("drop_title"))

        self.table.setHorizontalHeaderLabels(
            [
                t("col_file"),
                t("col_category"),
                t("col_orig_size"),
                t("col_status"),
                t("lbl_output_mode").rstrip(":"),
            ]
        )

        for cmb in (self.cmb_mode, self.cmb_target, self.cmb_layout_dpi):
            configure_combo_no_elide(cmb)

    def _browse_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, self.i18n.t("btn_add_files"))
        if files:
            self.add_paths(files)

    def _browse_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, self.i18n.t("btn_add_folder"))
        if folder:
            self.add_paths([folder])

    def add_paths(self, raw_paths: List[str]) -> None:
        existing = {x["path"] for x in self.files_list}
        for rp in raw_paths:
            p = Path(rp).resolve()
            if p.is_file():
                if str(p) not in existing and ".sawit_" not in p.name:
                    self.files_list.append(
                        {
                            "path": str(p),
                            "name": p.name,
                            "ext": p.suffix.lower(),
                            "size": p.stat().st_size,
                            "status": self.i18n.t("conv_status_ready"),
                            "color": "#94a3b8",
                            "output": "—",
                        }
                    )
                    existing.add(str(p))
            elif p.is_dir():
                for root, _dirs, fnames in os.walk(p):
                    for fn in sorted(fnames):
                        fp = (Path(root) / fn).resolve()
                        if str(fp) not in existing and ".sawit_" not in fp.name:
                            self.files_list.append(
                                {
                                    "path": str(fp),
                                    "name": fp.name,
                                    "ext": fp.suffix.lower(),
                                    "size": fp.stat().st_size,
                                    "status": self.i18n.t("conv_status_ready"),
                                    "color": "#94a3b8",
                                    "output": "—",
                                }
                            )
                            existing.add(str(fp))
        self._refresh_table()

    def _refresh_table(self) -> None:
        self.table.setRowCount(len(self.files_list))
        for r, item in enumerate(self.files_list):
            f_it = QTableWidgetItem(item["name"])
            f_it.setIcon(fa_icon("fa6s.file", "#10b981"))
            self.table.setItem(r, 0, f_it)
            self.table.setItem(r, 1, QTableWidgetItem(item["ext"].upper().lstrip(".")))
            self.table.setItem(r, 2, QTableWidgetItem(format_bytes(item["size"])))

            st_it = QTableWidgetItem(item["status"])
            st_it.setForeground(QColor(item["color"]))
            self.table.setItem(r, 3, st_it)
            self.table.setItem(r, 4, QTableWidgetItem(item["output"]))

        self.stack.setCurrentIndex(1 if len(self.files_list) > 0 else 0)

    def _selected_rows(self) -> List[int]:
        return sorted({idx.row() for idx in self.table.selectionModel().selectedRows()})

    def _move_selected_up(self) -> None:
        rows = self._selected_rows()
        if not rows or rows[0] == 0:
            return
        for r in rows:
            self.files_list[r - 1], self.files_list[r] = self.files_list[r], self.files_list[r - 1]
        self._refresh_table()
        for r in rows:
            self.table.selectRow(r - 1)

    def _move_selected_down(self) -> None:
        rows = self._selected_rows()
        if not rows or rows[-1] >= len(self.files_list) - 1:
            return
        for r in reversed(rows):
            self.files_list[r + 1], self.files_list[r] = self.files_list[r], self.files_list[r + 1]
        self._refresh_table()
        for r in rows:
            self.table.selectRow(r + 1)

    def _remove_selected(self) -> None:
        rows = self._selected_rows()
        for r in reversed(rows):
            if 0 <= r < len(self.files_list):
                self.files_list.pop(r)
        self._refresh_table()

    def _clear_all(self) -> None:
        self.files_list.clear()
        self._refresh_table()
        self.progress_bar.setValue(0)

    def _on_row_double_clicked(self, row: int, _col: int) -> None:
        if 0 <= row < len(self.files_list):
            out = self.files_list[row].get("output", "")
            target = Path(out) if (out and out != "—" and Path(out).exists()) else Path(self.files_list[row]["path"])
            if target.exists():
                try:
                    if sys.platform == "win32":
                        if target.is_file():
                            subprocess.Popen(["explorer", f"/select,{os.path.normpath(str(target))}"])
                        else:
                            os.startfile(str(target))
                    elif sys.platform == "darwin":
                        subprocess.Popen(["open", "-R", str(target)])
                    else:
                        subprocess.Popen(["xdg-open", str(target.parent)])
                except Exception:
                    pass

    def _resolve_output_dir(self, source_path: Path) -> Path:
        mode = str(self.config.get("output_mode", "safe_copy")).lower()
        custom_dir = str(self.config.get("custom_output_dir", "")).strip()
        if mode == "custom_folder" and custom_dir:
            out_d = Path(custom_dir)
        else:
            sub = str(self.config.get("output_subfolder", "SawIt_Compressed")).strip() or "SawIt_Compressed"
            out_d = source_path.parent / sub
        out_d.mkdir(parents=True, exist_ok=True)
        return out_d

    def _start_conversion_batch(self) -> None:
        if self._is_running:
            return
        if not self.files_list:
            QMessageBox.information(self, APP_NAME, self.i18n.t("msg_no_files"))
            return

        target_code = str(self.cmb_target.currentData() or "mp4")
        also_compress = self.chk_also_compress.isChecked()
        page_range = self.txt_pages.text().strip() or "all"
        dpi_code = str(self.cmb_layout_dpi.currentData() or "fit_150")
        merged_name = self.txt_merged_name.text().strip() or "SawIt_Merged_Output.pdf"

        self._is_running = True
        self.btn_run.setEnabled(False)
        self.progress_bar.setValue(0)

        thread = threading.Thread(
            target=self._worker_run,
            args=(target_code, also_compress, page_range, dpi_code, merged_name),
            daemon=True,
        )
        thread.start()

    def _worker_run(
        self,
        target_code: str,
        also_compress: bool,
        page_range: str,
        dpi_code: str,
        merged_name: str,
    ) -> None:
        total = len(self.files_list)
        ok_count = 0
        fail_count = 0
        t = self.i18n.t

        video_cq = int(self.config.get("video_cq", 24))
        photo_q = int(self.config.get("photo_quality", 85)) if also_compress else 95
        eco_cpu = bool(self.config.get("eco_cpu_mode", False))

        # Special multi-file aggregation actions: Merge PDF & Images -> 1 Combined PDF
        if target_code in ("merge_pdf", "images_to_single_pdf"):
            first_path = Path(self.files_list[0]["path"])
            out_dir = self._resolve_output_dir(first_path)
            if not merged_name.lower().endswith(".pdf"):
                merged_name += ".pdf"
            out_pdf = out_dir / merged_name

            for idx in range(total):
                self.sig_row_status.emit(idx, t("conv_status_working"), "#38bdf8", "—")

            src_paths = [Path(x["path"]) for x in self.files_list]
            if target_code == "merge_pdf":
                ok, msg = merge_pdfs(src_paths, out_pdf)
            else:
                layout_map = {"fit_150": "fit", "a4_p_300": "a4_portrait", "a4_l": "a4_landscape"}
                ok, msg = images_to_pdf(
                    src_paths, out_pdf, page_layout=layout_map.get(dpi_code, "fit"), quality=photo_q
                )

            for idx in range(total):
                if ok:
                    self.sig_row_status.emit(idx, t("conv_status_done"), "#10b981", str(out_pdf))
                else:
                    self.sig_row_status.emit(idx, f"FAILED: {msg}", "#ef4444", "—")
            self.sig_progress.emit(total, total)
            self.sig_finished.emit(total if ok else 0, 0 if ok else total)
            return

        # Per-file conversion loop
        for idx, item in enumerate(self.files_list):
            src = Path(item["path"])
            out_dir = self._resolve_output_dir(src)
            self.sig_row_status.emit(idx, t("conv_status_working"), "#38bdf8", "—")

            ok = False
            msg = ""

            if self.active_mode == "video_audio":
                dst = out_dir / f"{src.stem}.{target_code}"
                ok, msg = convert_video_or_audio(
                    src,
                    dst,
                    target_format=target_code,
                    also_compress=also_compress,
                    video_cq=video_cq,
                    eco_cpu_mode=eco_cpu,
                )
            elif self.active_mode == "image_icon":
                dst = out_dir / f"{src.stem}.{target_code}"
                ok, msg = convert_image_format(src, dst, target_format=target_code, quality=photo_q)
            elif self.active_mode == "pdf_toolkit":
                dpi_val = 300 if "300" in dpi_code else 150
                if target_code == "images_to_separate_pdfs":
                    layout_map = {"fit_150": "fit", "a4_p_300": "a4_portrait", "a4_l": "a4_landscape"}
                    dst = out_dir / f"{src.stem}.pdf"
                    ok, msg = images_to_pdf(
                        [src], dst, page_layout=layout_map.get(dpi_code, "fit"), quality=photo_q
                    )
                elif target_code == "pdf_to_jpg":
                    ok, msg = pdf_to_images(
                        src, out_dir, image_format="jpg", dpi=dpi_val, page_range_str=page_range, quality=photo_q
                    )
                elif target_code == "pdf_to_png":
                    ok, msg = pdf_to_images(
                        src, out_dir, image_format="png", dpi=dpi_val, page_range_str=page_range
                    )
                elif target_code == "split_extract":
                    ok, msg = split_pdf(src, out_dir, page_range_str=page_range, single_file_extract=True)
                elif target_code == "split_all":
                    ok, msg = split_pdf(src, out_dir, page_range_str="all", single_file_extract=False)
            elif self.active_mode == "office_pdf":
                if target_code == "pdf_to_docx":
                    dst = out_dir / f"{src.stem}.docx"
                    ok, msg = pdf_to_word_docx(src, dst, page_range_str=page_range)
                else:
                    dst = out_dir / f"{src.stem}.pdf"
                    ok, msg = office_to_pdf(src, dst)

            if ok:
                ok_count += 1
                self.sig_row_status.emit(idx, t("conv_status_done"), "#10b981", msg)
                logger.info(f"[CONVERT DONE] {src.name} -> {msg}")
            else:
                fail_count += 1
                self.sig_row_status.emit(idx, f"FAILED: {msg}", "#ef4444", "—")
                logger.error(f"[CONVERT FAILED] {src.name}: {msg}")

            self.sig_progress.emit(idx + 1, total)

        self.sig_finished.emit(ok_count, fail_count)

    def _on_row_status_updated(self, row: int, status_text: str, color_hex: str, out_path: str) -> None:
        if 0 <= row < len(self.files_list):
            self.files_list[row]["status"] = status_text
            self.files_list[row]["color"] = color_hex
            self.files_list[row]["output"] = out_path

            st_it = QTableWidgetItem(status_text)
            st_it.setForeground(QColor(color_hex))
            self.table.setItem(row, 3, st_it)
            self.table.setItem(row, 4, QTableWidgetItem(out_path))

    def _on_progress_updated(self, current: int, total: int) -> None:
        if total > 0:
            self.progress_bar.setValue(int((current / total) * 100))

    def _on_batch_finished(self, ok_count: int, fail_count: int) -> None:
        self._is_running = False
        self.btn_run.setEnabled(True)
