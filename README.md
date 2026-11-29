# 🌴 SawIt (Saw it) — All-in-One Private Media & Document Compressor

> **"See bloated files? Saw It. Squeeze media & documents locally."**  
> *"Peras Ukuran File, Jaga Kualitasnya — 100% Lokal & Privat di PC Anda."*

**SawIt** (*Saw it* / *Sawit*) is a fast, 100% offline, privacy-first batch media and document compressor for desktop (**PySide6 GUI**) and automation workflows (**Headless CLI**). It squeezes bloated videos, photos, PDFs, Office documents, audio files, and animated GIFs down to a fraction of their size while preserving visual clarity.

---

## ✨ Key Advantages & Features

- 🔒 **100% Local & Private (Zero Cloud Upload)**  
  Every single byte is processed directly on your machine. Sensitive company documents, personal photos, and client videos never leave your disk.
- 🎨 **Modern Typography & Vector UI Design**  
  - Built with crisp static **Space Grotesk** headings, **Bricolage Grotesque** body/control typography, and **FontAwesome 6 (`qtawesome`)** vector icons.
  - Features an Emerald Green & Amber Gold **Dark / Light Theme Switcher**, custom SVG dropdowns, checkboxes, and slim scrollbars.
- ⚡ **Smart Hardware GPU Acceleration with Auto-Fallback**  
  Automatically probes and selects the fastest hardware encoder available on your system:
  1. **NVIDIA NVENC** (`hevc_nvenc` / `h264_nvenc`)
  2. **Intel QuickSync (QSV)** (`hevc_qsv` / `h264_qsv`)
  3. **AMD AMF** (`hevc_amf` / `h264_amf`)
  4. **Multi-Core CPU Fallback** (`libx265` / `libx264`)
- 🗂️ **5-in-1 Multi-Format Compression Engines**
  - **Video**: `.MP4`, `.MOV`, `.MKV`, `.AVI`, `.WEBM`, `.WMV`, `.FLV`, `.TS`, `.MTS`, `.M2TS`, `.3GP`
    - **Codec & Quality**: `H.265 (HEVC)` or `H.264 (AVC)`, Constant Quality `CQ / CRF` (`18–35`), and Encoder Speed Presets (`Fast / p3`, `Balanced / p5`, `High Efficiency / p7`).
    - **Resolution & FPS Limiters**: Cap resolution to **`8K UHD`**, **`4K UHD`**, **`2K QHD`**, **`1080p Full HD`**, **`720p HD`**, or **`480p SD`** (never upscales smaller videos) and limit frame rates (`Original`, `60 FPS`, `30 FPS`, `24 FPS`).
    - **Audio & Container**: `AAC 128k`, `AAC 192k`, `Copy Original Audio`, or `Mute (Remove Audio)`, plus optional `.MP4` container conversion.
  - **Photo / Image**: `.JPG`, `.JPEG`, `.PNG`, `.WEBP`, `.HEIC`, `.HEIF`, `.AVIF`, `.BMP`, `.TIFF`, `.ICO`
    - **Percentage Quality Mode** (`1–100%`) or **Exact Target Size Range Mode (Min–Max MB)** using Binary Search JPEG quality + Adaptive Lanczos Scaling.
    - **Smart PNG Quantization** (reduces PNG size by up to 70% while preserving full alpha transparency), EXIF rotation preservation, and automatic `.HEIC` to `.JPG` conversion.
  - **PDF Documents**: `.PDF` — downsamples and re-compresses internal raster images (`150 DPI High`, `120 DPI Balanced`, `72 DPI Extreme`) + stream deflate & level-4 garbage collection without harming vector text or bookmarks.
  - **Office Documents**: `.DOCX`, `.PPTX`, `.XLSX` — inspects internal OpenXML media (`word/media/`, `ppt/media/`, `xl/media/`) and compresses embedded images in-memory without altering document layout, formulas, or animations.
  - **Audio & Animated GIF**: `.WAV`, `.FLAC`, `.MP3`, `.M4A`, `.AAC`, `.OGG`, `.OPUS`, and `.GIF` (2-pass palette optimization + custom max width).
- 🖱️ **Interactive Compression Queue, On-Demand Preview & Rich Context Menu**
  - **Unified Smart Drag & Drop Zone**: Located right inside the Queue tab — drag & drop files/folders or **left-click anywhere on the drop zone** to open File Explorer.
  - **Header & Per-Row Checkboxes**: Click the table header checkbox to Select/Unselect All, or check individual rows with high-contrast Emerald selection highlighting.
  - **Zero-Overhead On-Demand File Preview (`Space` / `Double-Click`)**: Preview Photos, fast FFmpeg Video keyframes + stream metadata, and PDF first pages with **◀ Previous / Next ▶** navigation across photos and videos without slowing down batch compression.
  - **Right-Click Context Menu**: *Preview File*, *Compress Selected Only*, *Reset Status to Pending*, *Show Original File in Explorer*, *Show Compressed Output in Explorer*, *Select All (`Ctrl+A`)*, and *Remove Selected (`Del`)*.
- 📁 **Flexible Output Locations & Atomic Overwrite Protection**
  - Choose between **Auto Subfolder (`SawIt_Compressed/`)**, **Custom Output Folder** (with built-in folder picker & quick-open button), or **In-Place Atomic Overwrite**.
  - **Atomic Replacement & Smart Size Guard**: Writes to `<filename>.sawit_tmp.<ext>` first, verifies file integrity via `ffprobe` / `Pillow` / `PyMuPDF` / `zipfile`, automatically skips if output is not smaller than the original, and replaces atomically via `os.replace()`.
  - Protected by a **Strict 2-Factor Localized Confirmation Modal** (`OVERWRITE` / `TIMPA` / `SOBRESCRIBIR` / `ПЕРЕЗАПИСАТЬ` / `覆盖`).
- 🌍 **6-Language Auto-Locale Detection & Live Switcher**  
  Automatically detects your OS locale on startup and lets you switch languages in real time without restarting:
  - 🇺🇸 **English (US)** (`en`)
  - 🇮🇩 **Bahasa Indonesia** (`id`)
  - 🇲🇾 **Bahasa Melayu** (`ms`)
  - 🇪🇸 **Español** (`es`)
  - 🇷🇺 **Русский** (`ru`)
  - 🇨🇳 **中文 (简体)** (`zh`)
- 💾 **SQLite Queue Persistence & Lifetime Space Saved Tracker**  
  Remembers previously compressed files so you don't compress them twice, and tracks your cumulative **Lifetime Space Saved** with a per-category breakdown chart.

---

## 🚀 How to Use

### 1. Prerequisites
- **Python 3.11+**
- **FFmpeg & `ffprobe`** installed and available in your system `PATH` (recommended: [Gyan.dev Full Build](https://www.gyan.dev/ffmpeg/builds/) on Windows for NVENC/QSV/AMF hardware support).

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 2. Desktop GUI Mode
Launch the desktop interface:
```bash
python sawit.py
```
1. **Add Files**: Drag & drop files/folders into the Queue tab (or **left-click** the drop zone to browse in File Explorer).
2. **Choose Profile & Output Location**: Pick a preset (**Default Public**, **High Quality**, **Balanced**, **Extreme Squeeze**, or **Production Overwrite**) and choose **Auto Subfolder**, **Custom Output Folder**, or **In-Place Overwrite**.
3. **Preview & Manage Queue**: Double-click (or press `Space`) on any file to preview it with **◀ Prev / Next ▶** navigation, or right-click selected rows to **Compress Selected Only**, open in Explorer, or remove items.
4. **Squeeze**: Click **⚡ Start Squeezing (Saw It!)** and watch real-time progress and space saved.

### 3. Headless CLI Mode (Automation & AI Agents)
SawIt includes a full-featured headless CLI for scripting and automated batch workflows:

```bash
# Run the Production Overwrite profile (Video HEVC CQ24 + Photos strictly 1.0–2.0 MB)
python sawit.py --headless --profile production --input "D:\Media\ProductShoot" --overwrite-confirm

# Custom CLI compression (Safe Copy mode by default)
python sawit.py --headless --input "D:\DocumentsAndMedia" --types video,photo,pdf,office --video-cq 24 --photo-quality 80 --pdf-preset balanced

# Custom Target Size Range for photos with in-place atomic overwrite
python sawit.py --headless --input "D:\CatalogPhotos" --types photo --photo-min-mb 1.0 --photo-max-mb 2.0 --overwrite --overwrite-confirm --lang en
```

---

## 🛠️ How to Develop & Build

### Project Architecture
```text
sawit-compressor/
├── sawit.py                # Dual-mode entry point (PySide6 GUI & Headless CLI router)
├── requirements.txt        # Project dependencies (PySide6, qtawesome, Pillow, pillow-heif, PyMuPDF, pyinstaller)
├── build_exe.py            # PyInstaller standalone SawIt.exe builder
├── assets/
│   ├── fonts/              # Static TTF weights for Space Grotesk & Bricolage Grotesque
│   └── icons/              # Custom SVG indicators for dropdown chevrons & checkboxes
├── core/
│   ├── config.py           # Settings manager, file categories, & community support URLs
│   ├── i18n.py             # Auto-detect OS locale & 6-language translation catalog + tooltips
│   ├── hardware.py         # GPU encoder auto-detector (NVENC -> QSV -> AMF -> CPU)
│   ├── database.py         # SQLite queue manager, resume history, & lifetime stats
│   ├── logger.py           # Rotating file logger (sawit.log) & live GUI callback handler
│   ├── profiles.py         # Built-in presets & Production Overwrite profile
│   ├── worker.py           # Recursive scanner, batch worker, Atomic Overwrite & Smart Size Guard
│   └── engines/
│       ├── video_audio.py  # FFmpeg engine for Video (8K..480p, FPS, NVENC), Audio, & 2-pass GIF
│       ├── photo.py        # Pillow + pillow-heif engine (Quality %, Binary Search Target MB, PNG Quant)
│       ├── pdf_doc.py      # PyMuPDF internal image downsampler & stream deflater
│       └── office_doc.py   # OpenXML (.docx/.pptx/.xlsx) internal media compressor
├── ui/
│   ├── theme.py            # Design system, static Google Fonts loader, FontAwesome helper & QSS
│   ├── main_window.py      # Main window, Unified Drag & Drop, Header Checkbox Table & Context Menu
│   ├── preview_dialog.py   # Lazy on-demand Photo/Video/PDF preview dialog with Prev/Next navigation
│   ├── settings_panel.py   # Symmetrical 3-column settings panel with (?) tooltip badges
│   ├── confirm_dialog.py   # Strict localized 2-factor overwrite confirmation dialog
│   └── summary_support.py  # Batch completion summary card, category breakdown & support links
└── tests/
    └── test_sawit_e2e.py   # End-to-end automated test suite across all engines & GUI components
```

### Running the Automated Test Suite
The repository includes an end-to-end test script that generates synthetic bloated samples in an isolated sandbox (`tests/sandbox/`) and verifies every compression engine, hardware detection, target-range precision, and GUI / PreviewDialog initialization without polluting your local queue database:

```bash
python tests/test_sawit_e2e.py
```

### Building a Standalone Executable (`SawIt.exe`)
Package SawIt into a standalone Windows executable (bundling fonts, icons, `qtawesome`, and `pillow-heif`) using PyInstaller:

```bash
python build_exe.py
```
The compiled executable will be generated in `dist/SawIt/SawIt.exe`.

### Contributing
1. Fork the repository and create your feature branch (`git checkout -b feat/amazing-feature`).
2. Run `python tests/test_sawit_e2e.py` to make sure all compression engines and UI smoke tests pass.
3. Commit your changes with clear messages and open a Pull Request.

---

## ☕ Support & Donation

**SawIt is 100% free, open-source, and has zero paywalls or ads.**  
If SawIt has saved you gigabytes of disk space and hours of upload/transfer time, please consider supporting its ongoing development:

- 🌍 **Global (Ko-fi / Buy Me a Coffee)**: [https://ko-fi.com/sawit](https://ko-fi.com/sawit)
- 💖 **GitHub Sponsors**: [https://github.com/sponsors/sawit](https://github.com/sponsors/sawit)
- 🇮🇩 **Indonesia (Saweria)**: [https://saweria.co/sawit](https://saweria.co/sawit)
- 🇮🇩 **Indonesia (Trakteer)**: [https://trakteer.id/sawit](https://trakteer.id/sawit)

*(You can also customize these support URLs inside [`core/config.py`](core/config.py) under `SUPPORT_LINKS`.)*
