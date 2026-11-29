"""
SawIt (Saw it) — Advanced Compression Settings Panel
Compact 3-Column Symmetrical Layout:
- Column 1: Video (Codec, CQ/CRF, Encoder Preset, Max Resolution 8K/4K/2K/1080p/720p/480p, Max FPS, Audio, Force MP4)
- Column 2: Photo & Images (Mode, Quality %, Target Min/Max MB, Auto HEIC->JPG, Smart PNG Quantization)
- Column 3: Documents, Audio & GIF (PDF DPI Preset, Office Media Quality %, Audio Bitrate kbps, GIF Max Width px)
Every input (Select / QComboBox and Number / QSpinBox / QDoubleSpinBox) in a card has identical width and alignment.
"""
from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from core.config import ConfigManager
from core.i18n import I18nManager
from ui.theme import HEADING_FONT_FAMILY, configure_combo_no_elide, fa_icon


class InfoLabel(QWidget):
    """Concise form label paired with a (?) hover/click tooltip badge and uniform width."""

    def __init__(self, min_width: int = 165, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumWidth(min_width)
        self.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 4, 0)
        layout.setSpacing(6)

        self.lbl_text = QLabel()
        self.lbl_text.setStyleSheet("font-weight: 500; background: transparent;")
        layout.addWidget(self.lbl_text)

        self.btn_tip = QPushButton("?")
        self.btn_tip.setFixedSize(17, 17)
        self.btn_tip.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.btn_tip.setStyleSheet(
            f"QPushButton {{ font-family: '{HEADING_FONT_FAMILY}'; font-size: 11px; font-weight: 700; "
            "color: #10b981; background-color: rgba(16, 185, 129, 0.14); "
            "border: 1px solid rgba(16, 185, 129, 0.45); border-radius: 8px; padding: 0px; } "
            "QPushButton:hover { background-color: #10b981; color: #04130e; }"
        )
        self.btn_tip.clicked.connect(self._show_tooltip_now)
        layout.addWidget(self.btn_tip)
        layout.addStretch()

        self._tooltip_str = ""

    def set_content(self, label_text: str, tooltip_text: str = "") -> None:
        self.lbl_text.setText(label_text)
        self._tooltip_str = tooltip_text
        self.setToolTip(tooltip_text)
        self.lbl_text.setToolTip(tooltip_text)
        self.btn_tip.setToolTip(tooltip_text)
        self.btn_tip.setVisible(bool(tooltip_text))

    def _show_tooltip_now(self) -> None:
        if self._tooltip_str:
            QToolTip.showText(QCursor.pos() + QPoint(10, 10), self._tooltip_str, self.btn_tip)


def _make_uniform_input(widget: QWidget) -> QWidget:
    """Ensure every QComboBox, QSpinBox, and QDoubleSpinBox expands to identical full column width."""
    widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    widget.setMinimumWidth(170)
    return widget


class SettingsCard(QFrame):
    """Compact modern card container with an icon + Space Grotesk header and divider line."""

    def __init__(self, icon_name: str, icon_color: str = "#10b981", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("SettingsCard")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(16, 14, 16, 16)
        self.root_layout.setSpacing(10)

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

        # Compact Form Layout inside the card where all fields expand uniformly
        self.form_layout = QFormLayout()
        self.form_layout.setContentsMargins(0, 4, 0, 0)
        self.form_layout.setVerticalSpacing(10)
        self.form_layout.setHorizontalSpacing(10)
        self.form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.root_layout.addLayout(self.form_layout)
        self.root_layout.addStretch(1)

    def setTitle(self, text: str) -> None:
        self.lbl_title.setText(text)


class SettingsPanel(QWidget):
    """3-Column symmetrical settings panel with equal-length inputs and tooltip badges."""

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
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        cols_layout = QHBoxLayout()
        cols_layout.setSpacing(14)

        # ================= COLUMN 1: VIDEO =================
        self.grp_video = SettingsCard("fa6s.film", "#10b981")
        v_form = self.grp_video.form_layout

        self.lbl_v_codec = InfoLabel(155)
        self.cmb_v_codec = QComboBox()
        _make_uniform_input(self.cmb_v_codec)
        self.cmb_v_codec.addItem("H.265 / HEVC (Best Size)", "hevc")
        self.cmb_v_codec.addItem("H.264 / AVC (Universal)", "h264")
        self.cmb_v_codec.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_codec, self.cmb_v_codec)

        self.lbl_v_cq = InfoLabel(155)
        self.spn_v_cq = QSpinBox()
        _make_uniform_input(self.spn_v_cq)
        self.spn_v_cq.setRange(18, 35)
        self.spn_v_cq.setValue(24)
        self.spn_v_cq.valueChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_cq, self.spn_v_cq)

        self.lbl_v_preset = InfoLabel(155)
        self.cmb_v_preset = QComboBox()
        _make_uniform_input(self.cmb_v_preset)
        self.cmb_v_preset.addItem("Fast (Cepat / p3)", "fast")
        self.cmb_v_preset.addItem("Balanced (Ideal / p5)", "balanced")
        self.cmb_v_preset.addItem("High Efficiency (Padat / p7)", "high_efficiency")
        self.cmb_v_preset.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_preset, self.cmb_v_preset)

        self.lbl_v_res = InfoLabel(155)
        self.cmb_v_res = QComboBox()
        _make_uniform_input(self.cmb_v_res)
        self.cmb_v_res.addItem("Original (Asli)", "original")
        self.cmb_v_res.addItem("Max 8K UHD (7680×4320)", "8k")
        self.cmb_v_res.addItem("Max 4K UHD (3840×2160)", "4k")
        self.cmb_v_res.addItem("Max 2K QHD (2560×1440)", "2k")
        self.cmb_v_res.addItem("Max 1080p Full HD", "1080p")
        self.cmb_v_res.addItem("Max 720p HD", "720p")
        self.cmb_v_res.addItem("Max 480p SD", "480p")
        self.cmb_v_res.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_res, self.cmb_v_res)

        self.lbl_v_fps = InfoLabel(155)
        self.cmb_v_fps = QComboBox()
        _make_uniform_input(self.cmb_v_fps)
        self.cmb_v_fps.addItem("Original FPS", "original")
        self.cmb_v_fps.addItem("Max 60 FPS", "60")
        self.cmb_v_fps.addItem("Max 30 FPS (Hemat)", "30")
        self.cmb_v_fps.addItem("Max 24 FPS (Cinema)", "24")
        self.cmb_v_fps.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_fps, self.cmb_v_fps)

        self.lbl_v_audio = InfoLabel(155)
        self.cmb_v_audio = QComboBox()
        _make_uniform_input(self.cmb_v_audio)
        self.cmb_v_audio.addItem("AAC 128 kbps (Ideal)", "aac_128k")
        self.cmb_v_audio.addItem("AAC 192 kbps (High)", "aac_192k")
        self.cmb_v_audio.addItem("Copy Original Audio", "copy")
        self.cmb_v_audio.addItem("Mute (Hapus Suara)", "mute")
        self.cmb_v_audio.currentIndexChanged.connect(self._on_field_edited)
        v_form.addRow(self.lbl_v_audio, self.cmb_v_audio)

        self.chk_v_mp4 = QCheckBox()
        self.chk_v_mp4.stateChanged.connect(self._on_field_edited)
        v_form.addRow(self.chk_v_mp4)

        self.chk_eco_cpu = QCheckBox()
        self.chk_eco_cpu.stateChanged.connect(self._on_field_edited)
        v_form.addRow(self.chk_eco_cpu)

        cols_layout.addWidget(self.grp_video, stretch=1)

        # ================= COLUMN 2: PHOTO & IMAGES =================
        self.grp_photo = SettingsCard("fa6s.image", "#38bdf8")
        p_form = self.grp_photo.form_layout

        self.lbl_p_mode = InfoLabel(155)
        self.cmb_p_mode = QComboBox()
        _make_uniform_input(self.cmb_p_mode)
        self.cmb_p_mode.addItem("", "quality")
        self.cmb_p_mode.addItem("", "target_range")
        self.cmb_p_mode.currentIndexChanged.connect(self._on_photo_mode_changed)
        p_form.addRow(self.lbl_p_mode, self.cmb_p_mode)

        self.lbl_p_quality = InfoLabel(155)
        self.spn_p_quality = QSpinBox()
        _make_uniform_input(self.spn_p_quality)
        self.spn_p_quality.setRange(1, 100)
        self.spn_p_quality.setSuffix(" %")
        self.spn_p_quality.setValue(80)
        self.spn_p_quality.valueChanged.connect(self._on_field_edited)
        p_form.addRow(self.lbl_p_quality, self.spn_p_quality)

        self.lbl_p_min = InfoLabel(155)
        self.spn_p_min = QDoubleSpinBox()
        _make_uniform_input(self.spn_p_min)
        self.spn_p_min.setRange(0.05, 50.0)
        self.spn_p_min.setSingleStep(0.1)
        self.spn_p_min.setSuffix(" MB")
        self.spn_p_min.setValue(1.0)
        self.spn_p_min.valueChanged.connect(self._on_field_edited)
        p_form.addRow(self.lbl_p_min, self.spn_p_min)

        self.lbl_p_max = InfoLabel(155)
        self.spn_p_max = QDoubleSpinBox()
        _make_uniform_input(self.spn_p_max)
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

        cols_layout.addWidget(self.grp_photo, stretch=1)

        # ================= COLUMN 3: DOCUMENTS, AUDIO & GIF =================
        self.grp_docs = SettingsCard("fa6s.file-pdf", "#f59e0b")
        d_form = self.grp_docs.form_layout

        self.lbl_pdf_preset = InfoLabel(165)
        self.cmb_pdf_preset = QComboBox()
        _make_uniform_input(self.cmb_pdf_preset)
        self.cmb_pdf_preset.addItem("", "high")
        self.cmb_pdf_preset.addItem("", "balanced")
        self.cmb_pdf_preset.addItem("", "extreme")
        self.cmb_pdf_preset.currentIndexChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_pdf_preset, self.cmb_pdf_preset)

        self.lbl_office_q = InfoLabel(165)
        self.spn_office_q = QSpinBox()
        _make_uniform_input(self.spn_office_q)
        self.spn_office_q.setRange(20, 95)
        self.spn_office_q.setSuffix(" %")
        self.spn_office_q.setValue(78)
        self.spn_office_q.valueChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_office_q, self.spn_office_q)

        self.lbl_audio_br = InfoLabel(165)
        self.spn_audio_br = QSpinBox()
        _make_uniform_input(self.spn_audio_br)
        self.spn_audio_br.setRange(64, 320)
        self.spn_audio_br.setSingleStep(32)
        self.spn_audio_br.setSuffix(" kbps")
        self.spn_audio_br.setValue(128)
        self.spn_audio_br.valueChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_audio_br, self.spn_audio_br)

        self.lbl_gif_w = InfoLabel(165)
        self.spn_gif_w = QSpinBox()
        _make_uniform_input(self.spn_gif_w)
        self.spn_gif_w.setRange(240, 1920)
        self.spn_gif_w.setSingleStep(80)
        self.spn_gif_w.setSuffix(" px")
        self.spn_gif_w.setValue(800)
        self.spn_gif_w.valueChanged.connect(self._on_field_edited)
        d_form.addRow(self.lbl_gif_w, self.spn_gif_w)

        cols_layout.addWidget(self.grp_docs, stretch=1)

        main_layout.addLayout(cols_layout)
        main_layout.addStretch()
        self._retranslate_ui()

    def _retranslate_ui(self, *_args) -> None:
        self._updating_ui = True
        t = self.i18n.t

        self.grp_video.setTitle(t("grp_video"))
        self.lbl_v_codec.set_content(t("lbl_video_codec"), t("tip_video_codec"))
        self.lbl_v_cq.set_content(t("lbl_video_cq"), t("tip_video_cq"))
        self.lbl_v_preset.set_content(t("lbl_video_preset"), t("tip_video_preset"))
        self.lbl_v_res.set_content(t("lbl_video_res"), t("tip_video_res"))
        self.lbl_v_fps.set_content(t("lbl_video_fps"), t("tip_video_fps"))
        self.lbl_v_audio.set_content(t("lbl_video_audio"), t("tip_video_audio"))
        self.chk_v_mp4.setText(t("chk_video_force_mp4"))
        self.chk_eco_cpu.setText(t("chk_eco_cpu"))
        self.chk_eco_cpu.setToolTip(t("tip_eco_cpu"))

        self.grp_photo.setTitle(t("grp_photo"))
        self.lbl_p_mode.set_content(t("lbl_photo_mode"), t("tip_photo_mode"))
        self.cmb_p_mode.setItemText(0, t("photo_mode_quality"))
        self.cmb_p_mode.setItemText(1, t("photo_mode_target"))
        self.lbl_p_quality.set_content(t("lbl_photo_quality"), t("tip_photo_quality"))
        self.lbl_p_min.set_content(t("lbl_photo_min_mb"), t("tip_photo_mode"))
        self.lbl_p_max.set_content(t("lbl_photo_max_mb"), t("tip_photo_mode"))
        self.chk_heic.setText(t("chk_heic_to_jpg"))
        self.chk_png_quant.setText(t("chk_png_quant"))
        self.chk_png_quant.setToolTip(t("tip_png_quant"))

        self.grp_docs.setTitle(t("grp_pdf_office"))
        self.lbl_pdf_preset.set_content(t("lbl_pdf_preset"), t("tip_pdf_preset"))
        self.cmb_pdf_preset.setItemText(0, t("pdf_high"))
        self.cmb_pdf_preset.setItemText(1, t("pdf_balanced"))
        self.cmb_pdf_preset.setItemText(2, t("pdf_extreme"))
        self.lbl_office_q.set_content(t("lbl_office_quality"), t("tip_office_quality"))
        self.lbl_audio_br.set_content(t("lbl_audio_bitrate"), t("tip_audio_gif"))
        self.lbl_gif_w.set_content(t("lbl_gif_width"), t("tip_audio_gif"))

        for cmb in (
            self.cmb_v_codec,
            self.cmb_v_preset,
            self.cmb_v_res,
            self.cmb_v_fps,
            self.cmb_v_audio,
            self.cmb_p_mode,
            self.cmb_pdf_preset,
        ):
            configure_combo_no_elide(cmb)

        self._updating_ui = False

    def load_from_config(self) -> None:
        self._updating_ui = True
        d = self.config.data

        idx = self.cmb_v_codec.findData(d.get("video_codec", "hevc"))
        if idx >= 0:
            self.cmb_v_codec.setCurrentIndex(idx)
        self.spn_v_cq.setValue(int(d.get("video_cq", 24)))

        idx_vp = self.cmb_v_preset.findData(d.get("video_preset", "balanced"))
        if idx_vp >= 0:
            self.cmb_v_preset.setCurrentIndex(idx_vp)

        idx_res = self.cmb_v_res.findData(d.get("video_max_res", "original"))
        if idx_res >= 0:
            self.cmb_v_res.setCurrentIndex(idx_res)

        idx_fps = self.cmb_v_fps.findData(str(d.get("video_max_fps", "original")))
        if idx_fps >= 0:
            self.cmb_v_fps.setCurrentIndex(idx_fps)

        idx_aud = self.cmb_v_audio.findData(d.get("video_audio_mode", "aac_128k"))
        if idx_aud >= 0:
            self.cmb_v_audio.setCurrentIndex(idx_aud)

        self.chk_v_mp4.setChecked(bool(d.get("video_force_mp4", False)))
        self.chk_eco_cpu.setChecked(bool(d.get("eco_cpu_mode", False)))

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
        self.spn_audio_br.setValue(int(d.get("audio_bitrate_kbps", 128)))
        self.spn_gif_w.setValue(int(d.get("gif_max_width", 800)))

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
        d["video_preset"] = self.cmb_v_preset.currentData()
        d["video_max_res"] = self.cmb_v_res.currentData()
        d["video_max_fps"] = self.cmb_v_fps.currentData()
        d["video_audio_mode"] = self.cmb_v_audio.currentData()
        d["video_force_mp4"] = self.chk_v_mp4.isChecked()
        d["eco_cpu_mode"] = self.chk_eco_cpu.isChecked()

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
        d["audio_bitrate_kbps"] = self.spn_audio_br.value()
        d["gif_max_width"] = self.spn_gif_w.value()
        self.config.save()
        self.settings_changed.emit()
