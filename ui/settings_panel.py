"""
SawIt (Saw it) — Advanced Compression Settings Panel
Compact, proportional Modern Section Cards (QFrame#SettingsCard) with bounded form controls.
"""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.config import ConfigManager
from core.i18n import I18nManager
from ui.theme import fa_icon


class SettingsCard(QFrame):
    """Compact modern card container with an icon + Space Grotesk header and divider line."""

    def __init__(self, icon_name: str, icon_color: str = "#10b981", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("SettingsCard")
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(14, 12, 14, 14)
        self.root_layout.setSpacing(8)

        # Compact Header Row
        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.setSpacing(8)

        self.lbl_icon = QLabel()
        self.lbl_icon.setPixmap(fa_icon(icon_name, icon_color).pixmap(16, 16))
        header_row.addWidget(self.lbl_icon)

        self.lbl_title = QLabel()
        self.lbl_title.setObjectName("CardHeaderTitle")
        header_row.addWidget(self.lbl_title)
        header_row.addStretch()
        self.root_layout.addLayout(header_row)

        # Subtle Divider Line
        divider = QFrame()
        divider.setObjectName("CardDivider")
        divider.setFrameShape(QFrame.Shape.HLine)
        self.root_layout.addWidget(divider)

        # Compact Form Layout inside the card (WrapLongRows / DontWrapRows with non-expanding fields)
        self.form_layout = QFormLayout()
        self.form_layout.setContentsMargins(0, 4, 0, 0)
        self.form_layout.setVerticalSpacing(8)
        self.form_layout.setHorizontalSpacing(14)
        self.form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint)
        self.form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.form_layout.setFormAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.root_layout.addLayout(self.form_layout)

    def setTitle(self, text: str) -> None:
        self.lbl_title.setText(text)


class SettingsPanel(QWidget):
    """Detailed per-engine configuration tab with compact, proportional cards."""

    settings_changed = Signal()

    def __init__(self, config: ConfigManager, i18n: I18nManager, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.i18n = i18n
        self._updating_ui = False

        self._build_ui()
        self.load_from_config()
        self.i18n.on_language_changed(self._retranslate_ui)

    def _build_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(14, 14, 14, 14)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        # 1. Video Card
        self.grp_video = SettingsCard("fa6s.film", "#10b981")
        v_form = self.grp_video.form_layout

        self.lbl_v_codec = QLabel()
        self.cmb_v_codec = QComboBox()
        self.cmb_v_codec.setFixedWidth(250)
        self.cmb_v_codec.addItem("H.265 / HEVC (Best Compression)", "hevc")
        self.cmb_v_codec.addItem("H.264 / AVC (Universal Compatibility)", "h264")
        self.cmb_v_codec.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_codec, self.cmb_v_codec)

        self.lbl_v_cq = QLabel()
        self.spn_v_cq = QSpinBox()
        self.spn_v_cq.setFixedWidth(95)
        self.spn_v_cq.setRange(18, 35)
        self.spn_v_cq.setValue(24)
        self.spn_v_cq.valueChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_cq, self.spn_v_cq)

        self.lbl_v_res = QLabel()
        self.cmb_v_res = QComboBox()
        self.cmb_v_res.setFixedWidth(250)
        self.cmb_v_res.addItem("Original Resolution", "original")
        self.cmb_v_res.addItem("Max 1080p (Full HD)", "1080p")
        self.cmb_v_res.addItem("Max 720p (HD)", "720p")
        self.cmb_v_res.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_res, self.cmb_v_res)

        self.lbl_v_audio = QLabel()
        self.cmb_v_audio = QComboBox()
        self.cmb_v_audio.setFixedWidth(250)
        self.cmb_v_audio.addItem("AAC 128 kbps (Recommended)", "aac_128k")
        self.cmb_v_audio.addItem("AAC 192 kbps (High)", "aac_192k")
        self.cmb_v_audio.addItem("Copy Original Audio Stream", "copy")
        self.cmb_v_audio.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_audio, self.cmb_v_audio)

        top_row.addWidget(self.grp_video, stretch=1)

        # 2. Photo Card
        self.grp_photo = SettingsCard("fa6s.image", "#38bdf8")
        p_form = self.grp_photo.form_layout

        self.lbl_p_mode = QLabel()
        self.cmb_p_mode = QComboBox()
        self.cmb_p_mode.setFixedWidth(250)
        self.cmb_p_mode.addItem("", "quality")
        self.cmb_p_mode.addItem("", "target_range")
        self.cmb_p_mode.currentIndexChanged.connect(self._on_photo_mode_changed)
        p_form.addRow(self.lbl_p_mode, self.cmb_p_mode)

        self.lbl_p_quality = QLabel()
        self.spn_p_quality = QSpinBox()
        self.spn_p_quality.setFixedWidth(105)
        self.spn_p_quality.setRange(1, 100)
        self.spn_p_quality.setSuffix(" %")
        self.spn_p_quality.setValue(80)
        self.spn_p_quality.valueChanged.connect(self._on_field_edited)
        p_form.addRow(self.lbl_p_quality, self.spn_p_quality)

        self.lbl_p_min = QLabel()
        self.spn_p_min = QDoubleSpinBox()
        self.spn_p_min.setFixedWidth(105)
        self.spn_p_min.setRange(0.05, 50.0)
        self.spn_p_min.setSingleStep(0.1)
        self.spn_p_min.setSuffix(" MB")
        self.spn_p_min.setValue(1.0)
        self.spn_p_min.valueChanged.connect(self._on_field_edited)
        p_form.addRow(self.lbl_p_min, self.spn_p_min)

        self.lbl_p_max = QLabel()
        self.spn_p_max = QDoubleSpinBox()
        self.spn_p_max.setFixedWidth(105)
        self.spn_p_max.setRange(0.1, 100.0)
        self.spn_p_max.setSingleStep(0.1)
        self.spn_p_max.setSuffix(" MB")
        self.spn_p_max.setValue(2.0)
        self.spn_p_max.valueChanged.connect(self._on_field_edited)
        p_form.addRow(self.lbl_p_max, self.spn_p_max)

        self.chk_heic = QCheckBox()
        self.chk_heic.stateChanged.connect(self._on_field_edited)
        p_form.addRow(self.chk_heic)

        self.chk_png_quant = QCheckBox()
        self.chk_png_quant.stateChanged.connect(self._on_field_edited)
        p_form.addRow(self.chk_png_quant)

        top_row.addWidget(self.grp_photo, stretch=1)
        main_layout.addLayout(top_row)

        # 3. PDF & Office Card
        self.grp_docs = SettingsCard("fa6s.file-pdf", "#f59e0b")
        d_form = self.grp_docs.form_layout

        self.lbl_pdf_preset = QLabel()
        self.cmb_pdf_preset = QComboBox()
        self.cmb_pdf_preset.setFixedWidth(250)
        self.cmb_pdf_preset.addItem("", "high")
        self.cmb_pdf_preset.addItem("", "balanced")
        self.cmb_pdf_preset.addItem("", "extreme")
        self.cmb_pdf_preset.currentIndexChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_pdf_preset, self.cmb_pdf_preset)

        self.lbl_office_q = QLabel()
        self.spn_office_q = QSpinBox()
        self.spn_office_q.setFixedWidth(105)
        self.spn_office_q.setRange(20, 95)
        self.spn_office_q.setSuffix(" %")
        self.spn_office_q.setValue(78)
        self.spn_office_q.valueChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_office_q, self.spn_office_q)

        main_layout.addWidget(self.grp_docs)
        main_layout.addStretch()

        self._retranslate_ui()

    def _retranslate_ui(self, *_args) -> None:
        self._updating_ui = True
        t = self.i18n.t
        self.grp_video.setTitle(t("grp_video"))
        self.lbl_v_codec.setText(t("lbl_video_codec"))
        self.lbl_v_cq.setText(t("lbl_video_cq"))
        self.lbl_v_res.setText(t("lbl_video_res"))
        self.lbl_v_audio.setText(t("lbl_video_audio"))

        self.grp_photo.setTitle(t("grp_photo"))
        self.lbl_p_mode.setText(t("lbl_photo_mode"))
        self.cmb_p_mode.setItemText(0, t("photo_mode_quality"))
        self.cmb_p_mode.setItemText(1, t("photo_mode_target"))
        self.lbl_p_quality.setText(t("lbl_photo_quality"))
        self.lbl_p_min.setText(t("lbl_photo_min_mb"))
        self.lbl_p_max.setText(t("lbl_photo_max_mb"))
        self.chk_heic.setText(t("chk_heic_to_jpg"))
        self.chk_png_quant.setText(t("chk_png_quant"))

        self.grp_docs.setTitle(t("grp_pdf_office"))
        self.lbl_pdf_preset.setText(t("lbl_pdf_preset"))
        self.cmb_pdf_preset.setItemText(0, t("pdf_high"))
        self.cmb_pdf_preset.setItemText(1, t("pdf_balanced"))
        self.cmb_pdf_preset.setItemText(2, t("pdf_extreme"))
        self.lbl_office_q.setText(t("lbl_office_quality"))
        self._updating_ui = False

    def load_from_config(self) -> None:
        self._updating_ui = True
        d = self.config.data

        idx = self.cmb_v_codec.findData(d.get("video_codec", "hevc"))
        if idx >= 0:
            self.cmb_v_codec.setCurrentIndex(idx)
        self.spn_v_cq.setValue(int(d.get("video_cq", 24)))

        idx_res = self.cmb_v_res.findData(d.get("video_max_res", "original"))
        if idx_res >= 0:
            self.cmb_v_res.setCurrentIndex(idx_res)

        idx_aud = self.cmb_v_audio.findData(d.get("video_audio_mode", "aac_128k"))
        if idx_aud >= 0:
            self.cmb_v_audio.setCurrentIndex(idx_aud)

        idx_pm = self.cmb_p_mode.findData(d.get("photo_mode", "quality"))
        if idx_pm >= 0:
            self.cmb_p_mode.setCurrentIndex(idx_pm)

        self.spn_p_quality.setValue(int(d.get("photo_quality", 80)))
        self.spn_p_min.setValue(float(d.get("photo_min_mb", 1.0)))
        self.spn_p_max.setValue(float(d.get("photo_max_mb", 2.0)))
        self.chk_heic.setChecked(bool(d.get("photo_convert_heic_to_jpg", True)))
        self.chk_png_quant.setChecked(bool(d.get("photo_smart_png_quant", True)))

        idx_pdf = self.cmb_pdf_preset.findData(d.get("pdf_preset", "balanced"))
        if idx_pdf >= 0:
            self.cmb_pdf_preset.setCurrentIndex(idx_pdf)
        self.spn_office_q.setValue(int(d.get("office_image_quality", 78)))

        self._toggle_photo_fields()
        self._updating_ui = False

    def _toggle_photo_fields(self) -> None:
        is_target = self.cmb_p_mode.currentData() == "target_range"
        self.spn_p_quality.setEnabled(not is_target)
        self.spn_p_min.setEnabled(is_target)
        self.spn_p_max.setEnabled(is_target)

    def _on_photo_mode_changed(self) -> None:
        self._toggle_photo_fields()
        self._on_field_edited()

    def _on_field_edited(self) -> None:
        if self._updating_ui:
            return
        d = self.config.data
        d["video_codec"] = self.cmb_v_codec.currentData()
        d["video_cq"] = self.spn_v_cq.value()
        d["video_max_res"] = self.cmb_v_res.currentData()
        d["video_audio_mode"] = self.cmb_v_audio.currentData()

        d["photo_mode"] = self.cmb_p_mode.currentData()
        d["photo_quality"] = self.spn_p_quality.value()
        min_v = self.spn_p_min.value()
        max_v = max(min_v + 0.1, self.spn_p_max.value())
        d["photo_min_mb"] = min_v
        d["photo_max_mb"] = max_v
        d["photo_convert_heic_to_jpg"] = self.chk_heic.isChecked()
        d["photo_smart_png_quant"] = self.chk_png_quant.isChecked()

        d["pdf_preset"] = self.cmb_pdf_preset.currentData()
        d["office_image_quality"] = self.spn_office_q.value()
        self.config.save()
        self.settings_changed.emit()
