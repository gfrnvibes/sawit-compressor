"""
SawIt (Saw it) — Localized Strict In-Place Overwrite Confirmation Modal
Uses Space Grotesk for headings, Bricolage Grotesque for body text, and FontAwesome icons.
"""
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from core.i18n import I18nManager
from ui.theme import HEADING_FONT_FAMILY, fa_icon


class OverwriteConfirmDialog(QDialog):
    """Strict 2-factor confirmation modal for In-Place Atomic Overwrite mode."""

    def __init__(self, i18n: I18nManager, parent=None) -> None:
        super().__init__(parent)
        self.i18n = i18n
        self.keyword = self.i18n.get_overwrite_keyword()
        self.setWindowTitle(self.i18n.t("confirm_title"))
        self.setWindowIcon(fa_icon("fa6s.triangle-exclamation", "#ef4444"))
        self.setMinimumWidth(500)
        self.setModal(True)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 22, 24, 22)

        # Warning Header Banner with FontAwesome icon
        banner_row = QHBoxLayout()
        icon_lbl = QLabel()
        icon_lbl.setPixmap(fa_icon("fa6s.triangle-exclamation", "#f87171").pixmap(24, 24))
        banner_row.addWidget(icon_lbl)

        banner = QLabel(self.i18n.t("confirm_title"))
        banner.setObjectName("SectionHeading")
        banner.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 16px; font-weight: 700; color: #f87171;"
        )
        banner.setWordWrap(True)
        banner_row.addWidget(banner, stretch=1)
        layout.addLayout(banner_row)

        # Detailed Message
        msg_label = QLabel(self.i18n.t("confirm_msg"))
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size: 13px; line-height: 1.5; padding: 6px 0;")
        layout.addWidget(msg_label)

        # Step 1: Checkbox
        self.chk_ack = QCheckBox(self.i18n.t("confirm_checkbox"))
        self.chk_ack.setStyleSheet("font-size: 13px; font-weight: 600; color: #f59e0b;")
        self.chk_ack.stateChanged.connect(self._validate_inputs)
        layout.addWidget(self.chk_ack)

        # Step 2: Keyword input
        lbl_input = QLabel(self.i18n.t("confirm_input_label", keyword=self.keyword))
        lbl_input.setWordWrap(True)
        lbl_input.setStyleSheet("font-size: 13px; font-weight: 600;")
        layout.addWidget(lbl_input)

        self.txt_keyword = QLineEdit()
        self.txt_keyword.setPlaceholderText(self.keyword)
        self.txt_keyword.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_keyword.setStyleSheet(
            f"font-family: '{HEADING_FONT_FAMILY}'; font-size: 16px; font-weight: 700; padding: 8px; "
            "border: 2px solid #ef4444; border-radius: 8px; letter-spacing: 2px;"
        )
        self.txt_keyword.textChanged.connect(self._validate_inputs)
        layout.addWidget(self.txt_keyword)

        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_cancel = QPushButton(self.i18n.t("confirm_btn_cancel"))
        self.btn_cancel.setIcon(fa_icon("fa6s.xmark", "#94a3b8"))
        self.btn_cancel.setIconSize(QSize(14, 14))
        self.btn_cancel.setMinimumHeight(38)
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_proceed = QPushButton(self.i18n.t("confirm_btn_proceed"))
        self.btn_proceed.setIcon(fa_icon("fa6s.fire", "#ffffff"))
        self.btn_proceed.setIconSize(QSize(15, 15))
        self.btn_proceed.setMinimumHeight(38)
        self.btn_proceed.setEnabled(False)
        self.btn_proceed.setStyleSheet(
            f"QPushButton {{ font-family: '{HEADING_FONT_FAMILY}'; background-color: #dc2626; color: #ffffff; "
            "font-weight: 700; padding: 7px 18px; border-radius: 8px; border: none; } "
            "QPushButton:disabled { background-color: #4b5563; color: #9ca3af; }"
        )
        self.btn_proceed.clicked.connect(self.accept)
        btn_layout.addWidget(self.btn_proceed)

        layout.addLayout(btn_layout)

    def _validate_inputs(self) -> None:
        checked = self.chk_ack.isChecked()
        valid_word = self.i18n.is_valid_overwrite_confirmation(self.txt_keyword.text())
        self.btn_proceed.setEnabled(checked and valid_word)
