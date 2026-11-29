<div align="center">

# 🌴 SawIt (Saw it)
### All-in-One Private Media & Document Compressor

**"See bloated files? Saw It. Squeeze media & documents locally."**  
*"Peras Ukuran File, Jaga Kualitasnya — 100% Lokal & Privat di PC Anda."*

[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-10b981?style=for-the-badge)](#%EF%B8%8F-cross-platform--legacy-pc-compatibility)
[![Python](https://img.shields.io/badge/Python-3.11%2B-38bdf8?style=for-the-badge)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PySide6%20%2B%20FontAwesome-f59e0b?style=for-the-badge)](#%EF%B8%8F-desktop-gui-mode)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Offline-059669?style=for-the-badge)](#-why-sawit)

</div>

---

## 🌟 Why SawIt?

**SawIt** (*Saw it* / *Sawit*) is a fast, 100% offline batch compressor for **Videos, Photos, PDFs, Office Documents (`.docx`/`.pptx`/`.xlsx`), Audio, and Animated GIFs**. Designed with both a modern **PySide6 Desktop GUI** and an automation-ready **Headless CLI**, SawIt cuts file sizes by **60%–90%** while keeping visual quality sharp.

| Core Pillar | What It Means for You |
| :--- | :--- |
| 🔒 **100% Local & Private** | Zero cloud uploads, zero file size limits, zero watermarks. Sensitive company documents and personal media never leave your disk. |
| 🖥️ **Runs on All Major OS** | Native support for **Windows 10/11**, **macOS (Apple Silicon & Intel)**, and **Linux** with automatic OS hardware detection. |
| 🍃 **Legacy PC & Hardware Safe** | Works smoothly on older laptops & dual-core CPUs without dedicated GPUs. Includes **Eco CPU Mode** and in-memory processing to protect SSD lifespan and keep thermals cool. |
| 🛡️ **Zero Corruption Guarantee** | Uses **Atomic File Replacement** (`<file>.sawit_tmp` ➔ integrity check ➔ `os.replace`) and **Smart Size Guard** (never inflates an already-optimal file). |
| 🎨 **Modern UI & 6 Languages** | Crisp **Space Grotesk** & **Bricolage Grotesque** typography, **FontAwesome 6** vector icons, Dark/Light themes, and live switching across **EN, ID, MS, ES, RU, ZH**. |

---

## 🖥️ Cross-Platform & Legacy PC Compatibility

SawIt automatically tests a 1-frame encode on startup to select the best encoder available on your operating system, and seamlessly falls back to universal CPU encoding on older machines:

| Tier | Hardware Acceleration | Operating System | Encoder Used | Ideal Device |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **NVIDIA NVENC** | Windows, Linux | `hevc_nvenc` / `h264_nvenc` | NVIDIA GTX / RTX GPUs (e.g. RTX 3050+) |
| **2** | **Apple VideoToolbox** | macOS | `hevc_videotoolbox` / `h264_videotoolbox` | Apple Silicon (`M1 / M2 / M3 / M4`) & Intel Mac |
| **3** | **Intel QuickSync (QSV)** | Windows, Linux | `hevc_qsv` / `h264_qsv` | Older & Modern Intel Core CPUs with integrated HD/UHD/Iris Graphics |
| **4** | **AMD AMF** | Windows | `hevc_amf` / `h264_amf` | AMD Radeon RX / Ryzen APU Graphics |
| **5** | **Universal CPU + Eco Mode** | Windows, macOS, Linux | `libx265` / `libx264` | **Any Legacy PC / Older Laptop** without a dedicated GPU |

### 🛡️ Hardware Safety & Eco Mode for Older Laptops
- **Dedicated Media Chip**: On modern GPUs, SawIt uses the dedicated media encoder engine (NVENC/VideoToolbox/QSV) rather than maxing out 3D shader cores.
- **Eco CPU Mode (`--eco-cpu`)**: On older CPUs or thin laptops, enabling **Eco CPU Mode** caps encoding threads to 50% of CPU cores—keeping temperatures cool, fan noise low, and your computer responsive for everyday multitasking.
- **SSD Lifespan Friendly**: Photo target-size binary searches and Office/PDF image optimizations happen **100% in RAM (`io.BytesIO`)** and only write to disk once.

---

## 🗂️ 5-in-1 Supported File Categories

### 1. 🎬 Video (`.MP4`, `.MOV`, `.MKV`, `.AVI`, `.WEBM`, `.WMV`, `.FLV`, `.TS`, `.MTS`, `.M2TS`, `.3GP`)
- **Codec & Quality**: `H.265 (HEVC)` or `H.264 (AVC)` with `CQ / CRF` control (`18` = Visually Lossless, `24` = Ideal Sweet Spot, `30` = Extreme Squeeze).
- **Resolution Limiter**: Cap video resolution to **`8K UHD`**, **`4K UHD`**, **`2K QHD`**, **`1080p Full HD`**, **`720p HD`**, or **`480p SD`** (smaller videos are never upscaled).
- **Frame Rate & Speed Presets**: Limit high-FPS videos (`60 / 30 / 24 FPS`), choose encoder speed (`Fast`, `Balanced`, `High Efficiency`), convert to `.MP4`, or `Mute` audio tracks.

### 2. 🖼️ Photo & Images (`.JPG`, `.JPEG`, `.PNG`, `.WEBP`, `.HEIC`, `.HEIF`, `.AVIF`, `.BMP`, `.TIFF`, `.ICO`)
- **Quality Percentage Mode (`1–100%`)** or **Exact Target Size Range Mode (`Min MB – Max MB`)** powered by Binary Search quality + Adaptive Lanczos Scaling.
- **Smart PNG Quantization**: Cuts 32-bit RGBA `.PNG` sizes by up to **70%** while preserving full alpha transparency.
- **iPhone `.HEIC` Auto-Conversion**: Automatically converts `.HEIC`/`.HEIF` photos to universal `.JPG` while preserving EXIF orientation.

### 3. 📄 PDF Documents (`.PDF`)
- Downsamples and re-compresses embedded raster images (`150 DPI High`, `120 DPI Balanced`, `72 DPI Extreme`) + runs stream deflate and level-4 garbage collection without touching selectable vector text, fonts, or bookmarks.

### 4. 📊 Office Documents (`.DOCX`, `.PPTX`, `.XLSX`)
- Inspects OpenXML media archives (`word/media/`, `ppt/media/`, `xl/media/`) and compresses bloated embedded pictures in-memory without altering document text, formulas, or slide animations.

### 5. 🎵 Audio & Animated GIF (`.WAV`, `.FLAC`, `.MP3`, `.M4A`, `.AAC`, `.OGG`, `.OPUS`, `.GIF`)
- Compresses audio streams to clean `AAC / MP3 / Opus / FLAC` bitrates and optimizes animated `.GIF` files using 2-pass `palettegen` / `paletteuse` filters.

---

## 🚀 Getting Started & How to Use

### 1. Prerequisites
1. **Python 3.11+**
2. **FFmpeg & `ffprobe`** installed in your system `PATH`:
   - **Windows**: `winget install Gyan.FFmpeg` (or download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/))
   - **macOS**: `brew install ffmpeg`
   - **Linux (Ubuntu/Debian)**: `sudo apt install ffmpeg`

Install Python dependencies:
```bash
pip install -r requirements.txt
```

---

### 2. 🖥️ Desktop GUI Mode
Launch the desktop application:
```bash
python sawit.py
```

- **Unified Smart Drag & Drop**: Located directly inside the **Compression Queue** tab. Drag & drop files/folders anywhere, or **left-click the drop zone** to open File Explorer.
- **Header & Per-Row Checkboxes**: Click the checkbox in the top-left table header to Select/Unselect All, or check individual files.
- **Instant On-Demand Preview (`Space` / `Double-Click`)**: Preview photos, video keyframes + stream metadata, and PDF pages with **◀ Previous / Next ▶** navigation without slowing down batch compression.
- **Rich Right-Click Context Menu**:
  - 👁️ *Preview File (`Space` / `Double-Click`)*
  - ⚡ *Compress Selected Only*
  - 🔄 *Reset Status to Pending*
  - 📂 *Show Original File / Compressed Output in File Explorer*
  - 🗑️ *Remove Selected (`Delete`)*
- **Flexible Output Location**: Save to an automatic subfolder (`SawIt_Compressed/`), pick a **Custom Output Folder**, or use **In-Place Atomic Overwrite** (protected by a strict localized 2-factor confirmation modal).

---

### 3. ⌨️ Headless CLI Mode (Automation & AI Agents)
Run batch jobs directly from the terminal or automated scripts:

```bash
# 1. Production Overwrite Profile (Video HEVC CQ24 + Photos strictly 1.0–2.0 MB)
python sawit.py --headless --profile production --input "D:\Media\ProductShoot" --overwrite-confirm

# 2. Safe Copy Compression with Custom Quality & Resolution
python sawit.py --headless --input "./MyFolder" --types video,photo,pdf,office --video-cq 24 --photo-quality 80

# 3. Legacy PC / Cool Laptop Mode (Eco CPU Thread Limiting + Fast H.264)
python sawit.py --headless --input "./Videos" --video-codec h264 --video-cq 24 --eco-cpu
```

---

## 🛠️ Project Structure & Development

```text
sawit-compressor/
├── sawit.py                # Dual-mode entry point (PySide6 GUI & Headless CLI router)
├── requirements.txt        # Dependencies (PySide6, qtawesome, Pillow, pillow-heif, PyMuPDF, pyinstaller)
├── build_exe.py            # Cross-platform PyInstaller builder (Windows, macOS, Linux)
├── assets/
│   ├── fonts/              # Crisp static TTF weights for Space Grotesk & Bricolage Grotesque
│   └── icons/              # Custom SVG indicators for dropdown chevrons & checkboxes
├── core/
│   ├── config.py           # Settings manager, file categories, & community support URLs
│   ├── i18n.py             # Auto-detect OS locale & 6-language translation catalog + tooltips
│   ├── hardware.py         # Cross-OS GPU detector (NVENC -> VideoToolbox -> QSV -> AMF -> CPU + Eco Mode)
│   ├── database.py         # SQLite queue manager, resume history, & lifetime space saved stats
│   ├── logger.py           # Rotating file logger (sawit.log) & live GUI callback handler
│   ├── profiles.py         # Built-in presets & Production Overwrite profile
│   ├── worker.py           # Recursive scanner, batch worker, Atomic Overwrite & Smart Size Guard
│   └── engines/
│       ├── video_audio.py  # FFmpeg engine for Video (8K..480p, FPS, GPU/Eco), Audio, & 2-pass GIF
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
Verify all 5 compression engines, hardware detection, target-size accuracy (`1.0–2.0 MB`), and GUI dialogs in an isolated sandbox (`tests/sandbox/`):

```bash
python tests/test_sawit_e2e.py
```

### Building a Standalone Executable (`SawIt.exe` / `SawIt.app`)
Package SawIt into a standalone desktop bundle for your current operating system:

```bash
python build_exe.py
```
The compiled package will be available inside `dist/SawIt/`.

---

## ☕ Support & Donation

**SawIt is 100% free, open-source, and has zero paywalls or ads.**  
If SawIt has saved you gigabytes of storage and hours of transfer time, please consider supporting its ongoing development:

| Region | Platform | Link |
| :--- | :--- | :--- |
| 🌍 **Global** | **Ko-fi / Buy Me a Coffee** | [https://ko-fi.com/sawit](https://ko-fi.com/sawit) |
| 💖 **Global** | **GitHub Sponsors** | [https://github.com/sponsors/sawit](https://github.com/sponsors/sawit) |
| 🇮🇩 **Indonesia** | **Saweria** | [https://saweria.co/sawit](https://saweria.co/sawit) |
| 🇮🇩 **Indonesia** | **Trakteer** | [https://trakteer.id/sawit](https://trakteer.id/sawit) |

*(Support URLs can be customized in [`core/config.py`](core/config.py) under `SUPPORT_LINKS`.)*
