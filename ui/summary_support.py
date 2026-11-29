"""
SawIt (Saw it) — Batch Completion Summary Card & Smart Locale-Aware Support Dialog
Displays:
1. Batch Completion Summary (space saved, percentage, duration, counts)
2. Smart Locale-Aware Support Buttons:
   - Indonesian (id): Saweria / Trakteer
   - Malay (ms): Ko-fi / Saweria
   - Global (en, es, ru, zh): Ko-fi / Buy Me a Coffee & GitHub Sponsors
3. Personal Lifetime Space Saved Stats & Category Breakdown + Partner Tools
"""
import webbrowser
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from core.config import (
    APP_NAME,
    APP_VERSION,
    PARTNER_RECOMMENDATIONS,
    format_bytes,
    get_support_info,
)
from core.database import DatabaseManager
from core.i18n import I18nManager
from core.worker import BatchSummary


class SummarySupportDialog(QDialog):
    """
    Can be opened either right after a batch finishes (with summary != None)
    or anytime via the "🌴 About & Support SawIt" header button.
    """

    def __init__(
        self,
        i18n: I18nManager,
        db: DatabaseManager,
        summary: Optional[BatchSummary] = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.i18n = i18n
        self.db = db
        self.summary = summary
        self.support_info = get_support_info(self.i18n.current_lang)

        title = (
            self.i18n.t("summary_title")
            if self.summary is not None
            else f"🌴 {APP_NAME} v{APP_VERSION}"
        )
        self.setWindowTitle(title)
        self.setMinimumWidth(560)
        self.setModal(True)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 22, 24, 22)

        # 1. Batch Summary Card (if triggered after batch completion)
        if self.summary is not None:
            card = QFrame()
            card.setStyleSheet(
                "QFrame { background-color: rgba(16, 185, 129, 0.14); "
                "border: 1px solid #10b981; border-radius: 10px; padding: 12px; }"
            )
            c_layout = QVBoxLayout(card)

            headline = QLabel(
                self.i18n.t(
                    "summary_headline",
                    saved=format_bytes(self.summary.total_saved_bytes),
                    percent=f"{self.summary.saved_percent:.1f}",
                    seconds=f"{self.summary.elapsed_seconds:.1f}",
                )
            )
            headline.setWordWrap(True)
            headline.setStyleSheet("font-size: 16px; font-weight: bold; color: #10b981; border: none;")
            c_layout.addWidget(headline)

            details = QLabel(
                self.i18n.t(
                    "summary_details",
                    total=self.summary.total_files,
                    done=self.summary.done_count,
                    skipped=self.summary.skipped_count,
                    failed=self.summary.failed_count,
                    orig_size=format_bytes(self.summary.total_orig_bytes),
                    new_size=format_bytes(self.summary.total_new_bytes),
                )
            )
            details.setWordWrap(True)
            details.setStyleSheet("font-size: 13px; border: none;")
            c_layout.addWidget(details)
            layout.addWidget(card)

        # 2. Lifetime Space Saved & Category Breakdown Card
        stats = self.db.get_lifetime_stats()
        total_saved = stats.get("lifetime_bytes_saved", 0)
        total_files = stats.get("total_files_compressed", 0)

        life_frame = QFrame()
        life_frame.setStyleSheet(
            "QFrame { background-color: rgba(245, 158, 11, 0.10); "
            "border: 1px solid #f59e0b; border-radius: 10px; padding: 12px; }"
        )
        lf_layout = QVBoxLayout(life_frame)

        lbl_life = QLabel(
            self.i18n.t(
                "footer_lifetime",
                saved=format_bytes(total_saved),
                count=f"{total_files:,}",
            )
        )
        lbl_life.setStyleSheet("font-size: 15px; font-weight: bold; color: #f59e0b; border: none;")
        lf_layout.addWidget(lbl_life)

        # Category Breakdown Bars
        cat_rows = [
            (self.i18n.t("cat_video"), stats.get("video_saved_bytes", 0)),
            (self.i18n.t("cat_photo"), stats.get("photo_saved_bytes", 0)),
            (self.i18n.t("cat_pdf"), stats.get("pdf_saved_bytes", 0)),
            (self.i18n.t("cat_office"), stats.get("office_saved_bytes", 0)),
            (self.i18n.t("cat_audio_gif"), stats.get("audio_gif_saved_bytes", 0)),
        ]
        denom = max(1, total_saved)
        for label_txt, cat_bytes in cat_rows:
            row = QHBoxLayout()
            lbl_c = QLabel(f"{label_txt}: {format_bytes(cat_bytes)}")
            lbl_c.setMinimumWidth(210)
            lbl_c.setStyleSheet("font-size: 12px; border: none;")
            row.addWidget(lbl_c)

            bar = QProgressBar()
            bar.setRange(0, 100)
            pct = int(min(100, round((cat_bytes / denom) * 100))) if total_saved > 0 else 0
            bar.setValue(pct)
            bar.setFixedHeight(12)
            bar.setStyleSheet(
                "QProgressBar { border: 1px solid #374151; border-radius: 5px; text-align: center; font-size: 10px; } "
                "QProgressBar::chunk { background-color: #10b981; border-radius: 4px; }"
            )
            row.addWidget(bar)
            lf_layout.addLayout(row)

        layout.addWidget(life_frame)

        # 3. Community Appreciation Pitch & Smart Locale Support Buttons
        pitch = QLabel(self.i18n.t("summary_support_pitch"))
        pitch.setWordWrap(True)
        pitch.setStyleSheet("font-size: 13px; line-height: 1.4;")
        layout.addWidget(pitch)

        support_row = QHBoxLayout()
        btn_primary = QPushButton(self.i18n.t("btn_support"))
        btn_primary.setMinimumHeight(42)
        btn_primary.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_primary.setStyleSheet(
            "QPushButton { background-color: #f59e0b; color: #111827; font-size: 14px; "
            "font-weight: bold; padding: 8px 18px; border-radius: 8px; border: none; } "
            "QPushButton:hover { background-color: #fbbf24; }"
        )
        btn_primary.clicked.connect(
            lambda: webbrowser.open(self.support_info["primary_url"])
        )
        support_row.addWidget(btn_primary, stretch=2)

        btn_secondary = QPushButton(f"💖 {self.support_info['secondary_name']}")
        btn_secondary.setMinimumHeight(42)
        btn_secondary.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_secondary.setStyleSheet(
            "QPushButton { background-color: #059669; color: #ffffff; font-size: 13px; "
            "font-weight: bold; padding: 8px 14px; border-radius: 8px; border: none; } "
            "QPushButton:hover { background-color: #10b981; }"
        )
        btn_secondary.clicked.connect(
            lambda: webbrowser.open(self.support_info["secondary_url"])
        )
        support_row.addWidget(btn_secondary, stretch=1)

        btn_github = QPushButton("⭐ GitHub")
        btn_github.setMinimumHeight(42)
        btn_github.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_github.setStyleSheet(
            "QPushButton { font-size: 13px; font-weight: 600; padding: 8px 14px; border-radius: 8px; }"
        )
        btn_github.clicked.connect(
            lambda: webbrowser.open(self.support_info["github_url"])
        )
        support_row.addWidget(btn_github)
        layout.addLayout(support_row)

        # 4. Clean Partner / Recommended Tools Slot
        partner_box = QFrame()
        partner_box.setStyleSheet(
            "QFrame { border: 1px solid rgba(156, 163, 175, 0.3); border-radius: 8px; padding: 8px; }"
        )
        pb_layout = QVBoxLayout(partner_box)
        lbl_rec = QLabel("⚡ Recommended Ecosystem & Hardware:")
        lbl_rec.setStyleSheet("font-size: 11px; font-weight: bold; color: #9ca3af; border: none;")
        pb_layout.addWidget(lbl_rec)

        rec_btn_row = QHBoxLayout()
        for item in PARTNER_RECOMMENDATIONS:
            b = QPushButton(f"🔗 {item['title']}")
            b.setToolTip(item["desc"])
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet("font-size: 11px; padding: 4px 10px; border-radius: 5px;")
            url = item["url"]
            b.clicked.connect(lambda checked=False, u=url: webbrowser.open(u))
            rec_btn_row.addWidget(b)
        pb_layout.addLayout(rec_btn_row)
        layout.addWidget(partner_box)

        # Close button
        close_row = QHBoxLayout()
        close_row.addStretch()
        btn_close = QPushButton(self.i18n.t("btn_close"))
        btn_close.setMinimumHeight(36)
        btn_close.setStyleSheet("padding: 6px 24px; font-weight: 600; border-radius: 6px;")
        btn_close.clicked.connect(self.accept)
        close_row.addWidget(btn_close)
        layout.addLayout(close_row)
