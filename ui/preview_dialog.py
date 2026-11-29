"""
SawIt (Saw it) — Lightweight On-Demand File Preview Dialog
Zero impact on compression speed or queue memory:
- Only loads the single active item on demand when opened
- Supports Prev / Next navigation (keyboard Left/Right arrows or buttons) across Photo & Video items
- Photo: renders via Pillow (supports HEIC/WEBP/PNG/JPG/TIFF)
- Video: extracts a fast single frame via FFmpeg in < 0.1s + probes resolution/codec/duration + 'Play in Media Player' button
- PDF: renders first page via PyMuPDF + page count
"""
import io
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageOps
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImage, QKeyEvent, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from core.config import format_bytes
from core.i18n import I18nManager
from ui.theme import BODY_FONT_FAMILY, HEADING_FONT_FAMILY, fa_icon


def _creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def _pil_to_qpixmap(pil_img: Image.Image, max_w: int = 860, max_h: int = 520) -> QPixmap:
    img = ImageOps.exif_transpose(pil_img) or pil_img
    img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    data = img.tobytes("raw", "RGBA")
    qimg = QImage(data, img.width, img.height, img.width * 4, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimg.copy())


def _extract_video_preview(video_path: Path) -> tuple[QPixmap | None, str]:
    """Extract 1 frame thumbnail via FFmpeg into memory pipe and probe video metadata."""
    meta_str = ""
    try:
        probe_cmd = [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration",
            "-of", "json",
            str(video_path),
        ]
        res_p = subprocess.run(
            probe_cmd, capture_output=True, text=True, timeout=4, creationflags=_creation_flags()
        )
        if res_p.returncode == 0:
            info = json.loads(res_p.stdout or "{}")
            streams = info.get("streams", [{}])
            st = streams[0] if streams else {}
            fmt = info.get("format", {})
            w = st.get("width", "?")
            h = st.get("height", "?")
            codec = str(st.get("codec_name", "?")).upper()
            dur = float(fmt.get("duration", 0.0) or 0.0)
            meta_str = f"{w}×{h} px, {codec}, {dur:.1f}s"
    except Exception:
        pass

    try:
        frame_cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", "00:00:00.500",
            "-i", str(video_path),
            "-frames:v", "1",
            "-vf", "scale='min(860,iw)':-2",
            "-f", "image2pipe",
            "-vcodec", "png",
            "-",
        ]
        res_f = subprocess.run(
            frame_cmd, capture_output=True, timeout=5, creationflags=_creation_flags()
        )
        if res_f.returncode == 0 and res_f.stdout:
            with Image.open(io.BytesIO(res_f.stdout)) as im:
                return _pil_to_qpixmap(im), meta_str
    except Exception:
        pass
    return None, meta_str


def _extract_pdf_preview(pdf_path: Path) -> tuple[QPixmap | None, str]:
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        with fitz.open(pdf_path) as doc:
            pages = doc.page_count
            if pages > 0:
                pix = doc[0].get_pixmap(dpi=110)
                png_bytes = pix.tobytes("png")
                with Image.open(io.BytesIO(png_bytes)) as im:
                    return _pil_to_qpixmap(im), f"{pages} Page(s)"
    except Exception:
        pass
    return None, ""


class FilePreviewDialog(QDialog):
    """
    Modal dialog to preview a file from the queue with Prev/Next navigation
    for Photo & Video items.
    """

    def __init__(
        self,
        i18n: I18nManager,
        items: List[Dict[str, Any]],
        current_index: int = 0,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.i18n = i18n
        self.items = items
        self.current_index = max(0, min(current_index, len(items) - 1))

        self.setMinimumSize(820, 620)
        self.resize(900, 660)
        self.setModal(True)
        self.setWindowIcon(fa_icon("fa6s.eye", "#10b981"))

        self._build_ui()
        self._render_current_item()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Header Bar: File Name + Position Counter
        header = QHBoxLayout()
        self.lbl_filename = QLabel()
        self.lbl_filename.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 17px; font-weight: 700; color: #10b981;"
        )
        header.addWidget(self.lbl_filename, stretch=1)

        self.lbl_counter = QLabel()
        self.lbl_counter.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 13px; font-weight: 700; color: #f59e0b; "
            "background-color: rgba(245, 158, 11, 0.14); border: 1px solid #f59e0b; "
            "border-radius: 6px; padding: 3px 10px;"
        )
        header.addWidget(self.lbl_counter)
        layout.addLayout(header)

        # Metadata Info Pill
        self.lbl_meta = QLabel()
        self.lbl_meta.setWordWrap(True)
        self.lbl_meta.setStyleSheet(
            f"font-family: '{BODY_FONT_FAMILY}'; font-size: 12px; color: #94a3b8; "
            "background-color: rgba(15, 23, 42, 0.45); border: 1px solid #2a3b5c; "
            "border-radius: 8px; padding: 7px 12px;"
        )
        layout.addWidget(self.lbl_meta)

        # Central Viewport Canvas
        self.canvas_frame = QFrame()
        self.canvas_frame.setStyleSheet(
            "QFrame { background-color: #070b14; border: 1px solid #2a3b5c; border-radius: 10px; }"
        )
        c_layout = QVBoxLayout(self.canvas_frame)
        c_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_image = QLabel()
        self.lbl_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_image.setStyleSheet("border: none; background: transparent;")
        c_layout.addWidget(self.lbl_image)

        self.btn_play_external = QPushButton(self.i18n.t("preview_play_video"))
        self.btn_play_external.setIcon(fa_icon("fa6s.circle-play", "#04130e"))
        self.btn_play_external.setIconSize(QSize(16, 16))
        self.btn_play_external.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_play_external.setStyleSheet(
            f"QPushButton {{ font-family: '{HEADING_FONT_FAMILY}'; background-color: #10b981; color: #04130e; "
            "font-weight: 700; padding: 8px 18px; border-radius: 8px; border: none; } "
            "QPushButton:hover { background-color: #34d399; }"
        )
        self.btn_play_external.clicked.connect(self._open_in_system_app)
        self.btn_play_external.setVisible(False)
        c_layout.addWidget(self.btn_play_external, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.canvas_frame, stretch=1)

        # Navigation Footer Bar (Prev | Next | Close)
        nav_row = QHBoxLayout()
        nav_row.setSpacing(10)

        self.btn_prev = QPushButton(self.i18n.t("preview_prev"))
        self.btn_prev.setMinimumHeight(36)
        self.btn_prev.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_prev.clicked.connect(self.go_prev)
        nav_row.addWidget(self.btn_prev)

        self.btn_next = QPushButton(self.i18n.t("preview_next"))
        self.btn_next.setMinimumHeight(36)
        self.btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_next.clicked.connect(self.go_next)
        nav_row.addWidget(self.btn_next)

        nav_row.addStretch()

        self.btn_close = QPushButton(self.i18n.t("btn_close"))
        self.btn_close.setIcon(fa_icon("fa6s.xmark", "#94a3b8"))
        self.btn_close.setMinimumHeight(36)
        self.btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_close.clicked.connect(self.accept)
        nav_row.addWidget(self.btn_close)

        layout.addLayout(nav_row)

    def _render_current_item(self) -> None:
        if not self.items:
            return
        item = self.items[self.current_index]
        fpath = Path(item.get("file_path", ""))
        out_path_str = str(item.get("output_path", "")).strip()
        # Show compressed output if it exists, otherwise original
        active_path = Path(out_path_str) if (out_path_str and Path(out_path_str).exists()) else fpath

        cat = str(item.get("category", "")).lower()
        orig_sz = int(item.get("orig_size", 0))
        new_sz = int(item.get("new_size", 0))
        saved_sz = int(item.get("saved_bytes", 0))

        self.setWindowTitle(self.i18n.t("preview_title", name=fpath.name))
        self.lbl_filename.setText(fpath.name)
        self.lbl_counter.setText(f"{self.current_index + 1} / {len(self.items)}")

        self.btn_prev.setEnabled(self.current_index > 0)
        self.btn_next.setEnabled(self.current_index < len(self.items) - 1)

        new_sz_str = "—"
        if new_sz > 0 and orig_sz > 0:
            pct = max(0.0, (saved_sz / orig_sz) * 100.0)
            new_sz_str = f"{format_bytes(new_sz)} (-{pct:.1f}%)"

        pixmap: QPixmap | None = None
        extra_info = active_path.suffix.upper()
        self.btn_play_external.setVisible(cat in ("video", "audio_gif", "office", "pdf"))

        if active_path.exists():
            if cat == "photo" or active_path.suffix.lower() == ".gif":
                try:
                    with Image.open(active_path) as im:
                        w, h = im.size
                        extra_info = f"{w}×{h} px ({im.format or active_path.suffix.upper()})"
                        pixmap = _pil_to_qpixmap(im)
                except Exception as exc:
                    extra_info = f"Preview error: {exc}"
            elif cat == "video":
                pixmap, v_meta = _extract_video_preview(active_path)
                if v_meta:
                    extra_info = v_meta
            elif cat == "pdf":
                pixmap, p_meta = _extract_pdf_preview(active_path)
                if p_meta:
                    extra_info = p_meta

        self.lbl_meta.setText(
            self.i18n.t(
                "preview_meta",
                cat=cat.upper(),
                orig=format_bytes(orig_sz),
                new_sz=new_sz_str,
                extra=extra_info,
            )
        )

        if pixmap is not None and not pixmap.isNull():
            self.lbl_image.setPixmap(pixmap)
            self.lbl_image.setText("")
        else:
            self.lbl_image.setPixmap(fa_icon("fa6s.file-lines", "#10b981").pixmap(72, 72))

    def _open_in_system_app(self) -> None:
        if not self.items:
            return
        item = self.items[self.current_index]
        out_p = str(item.get("output_path", "")).strip()
        target = Path(out_p) if (out_p and Path(out_p).exists()) else Path(item.get("file_path", ""))
        if target.exists():
            try:
                if sys.platform == "win32":
                    os.startfile(str(target))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(target)])
                else:
                    subprocess.Popen(["xdg-open", str(target)])
            except Exception:
                pass

    def go_prev(self) -> None:
        if self.current_index > 0:
            self.current_index -= 1
            self._render_current_item()

    def go_next(self) -> None:
        if self.current_index < len(self.items) - 1:
            self.current_index += 1
            self._render_current_item()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Left:
            self.go_prev()
            event.accept()
            return
        if event.key() == Qt.Key.Key_Right:
            self.go_next()
            event.accept()
            return
        super().keyPressEvent(event)
