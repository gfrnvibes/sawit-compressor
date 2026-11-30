<div align="center">

# 🌴 SawIt Studio (Saw it)
### All-in-One Private Media & Document Compressor + Universal Converter Suite

**"See bloated files? Saw It. Squeeze, convert & craft media and documents 100% locally."**  
*"Pusat Kompresi & Konversi Segala Format File — 100% Lokal, Super Cepat & Privat di PC Anda."*

[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-10b981?style=for-the-badge)](#%EF%B8%8F-cross-platform--legacy-pc-compatibility)
[![Python](https://img.shields.io/badge/Python-3.11%2B-38bdf8?style=for-the-badge)](https://www.python.org/)
[![UI](https://img.shields.io/badge/Studio_UI-ArtCraft_Obsidian_%2B_PySide6-a855f7?style=for-the-badge)](#%EF%B8%8F-artcraft-inspired-desktop-studio-ui)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Offline_%26_Hardened-059669?style=for-the-badge)](#-why-sawit-studio)

</div>

---

## 🌟 Why SawIt Studio?

**SawIt Studio** (*Saw it* / *Sawit*) unifies **high-ratio batch file compression** and a **universal format converter & PDF toolkit** into one sleek desktop application (**PySide6 GUI**) and automation engine (**Headless CLI**).

| Core Pillar | What It Means for You |
| :--- | :--- |
| 🗜️ **Batch Compressor + Universal Converter** | Compress Videos, Photos, PDFs, Office Docs, Audio & GIFs by **60%–90%**, OR convert across formats, merge/split PDFs, compile images to PDF, and convert **PDF ↔ Word (`.docx`)** in one place. |
| 🎨 **ArtCraft-Inspired Obsidian UI** | Features a modern **Left Vertical Sidebar**, a **3×2 Bento Grid Home Dashboard** (*"What will you squeeze or convert today?"*), crisp static **Space Grotesk** & **Bricolage Grotesque** fonts, and **FontAwesome 6** icons. |
| 🔒 **100% Offline & Hardened Security** | Zero cloud uploads, zero watermarks. Protected by **Anti-Command Injection** (`shell=False`), **Decompression Bomb Guard**, **ZIP Slip Traversal Guard**, and **Atomic File Replacement**. |
| 🖥️ **Runs on All Major OS** | Native support for **Windows 10/11**, **macOS (Apple Silicon & Intel)**, and **Linux** with automatic GPU hardware detection. |
| 🍃 **Legacy PC & Hardware Safe** | Works smoothly on older laptops & dual-core CPUs without dedicated GPUs. Includes **Eco CPU Mode (`--eco-cpu`)** and in-memory RAM processing to protect SSD lifespan and keep thermals cool. |

---

## 🧰 Complete Feature Matrix (Compress + Convert + PDF Studio)

### 1. ⚡ Batch Media & Document Compressor
- **Video**: `.MP4`, `.MOV`, `.MKV`, `.AVI`, `.WEBM`, `.WMV`, `.FLV`, `.TS`, `.MTS`, `.M2TS`, `.3GP` — `H.265 (HEVC)` / `H.264 (AVC)`, `CQ/CRF 18–35`, Resolution Limiter (**`8K / 4K / 2K / 1080p / 720p / 480p`**), FPS Limiter (`60 / 30 / 24 FPS`), Encoder Speed Preset, and Audio Mute/AAC.
- **Photo / Image**: `.JPG`, `.JPEG`, `.PNG`, `.WEBP`, `.HEIC`, `.HEIF`, `.AVIF`, `.BMP`, `.TIFF`, `.ICO` — **Quality % Mode**, **Exact Target Size Range Mode (`Min–Max MB` via Binary Search + Lanczos Scaling)**, **Smart PNG Quantization** (70% smaller with alpha), and auto `.HEIC` ➔ `.JPG`.
- **PDF & Office**: Downsamples internal PDF raster images (`150 / 120 / 72 DPI`) and compresses embedded media inside `.DOCX`, `.PPTX`, and `.XLSX` archives in-memory without touching text or layout.
- **Audio & GIF**: Compresses `.WAV`, `.FLAC`, `.MP3`, `.M4A`, `.AAC`, `.OGG`, `.OPUS` and optimizes animated `.GIF` files via 2-pass palette generation.

### 2. 🔄 Universal Converter & PDF Toolkit Studio
- **🎬 Video, Audio & GIF Converter**:
  - Convert freely between `.MP4`, `.MKV`, `.MOV`, `.WEBM`, `.AVI`, and animated `.GIF`.
  - **Extract Audio from Video**: Turn any video clip into `.MP3`, `.WAV`, `.FLAC`, `.M4A`, or `.OGG` audio tracks.
- **🖼️ Image Format & App Icon (`.ICO`) Converter**:
  - Batch convert photos across `.WEBP`, `.JPG`, `.PNG`, `.AVIF`, `.TIFF`, `.BMP`.
  - **Multi-Size `.ICO` Generator**: Create standard Windows application icons (`16x16` up to `256x256` embedded sizes) in one click.
- **📄 PDF Studio Toolkit**:
  - **Merge PDFs**: Combine multiple PDF files in custom order (with **▲ Move Up / ▼ Move Down** ordering) into a single optimized PDF.
  - **Split / Extract PDF Pages**: Extract custom page ranges (e.g. `1-3, 5, 8-10`) or burst a PDF into individual 1-page files.
  - **Images ➔ PDF**: Compile multiple photos into **1 combined PDF** (with `Fit to Image`, `A4 Portrait`, or `A4 Landscape` layout) or separate PDFs.
  - **PDF ➔ Images**: Export PDF pages into high-resolution `.JPG` or `.PNG` images (`150 DPI` / `300 DPI`).
- **📊 Office ↔ PDF Converter**:
  - **PDF ➔ Word (`.DOCX`)**: Convert PDF documents into editable Microsoft Word `.docx` files (powered by lazy-loaded `pdf2docx` + `python-docx` with 0 MB idle memory overhead).
  - **Office (`.DOCX` / `.PPTX` / `.XLSX`) ➔ PDF**: Convert Word, PowerPoint, and Excel documents into standalone PDFs offline.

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

### 2. 🖥️ ArtCraft-Inspired Desktop Studio UI
Launch the desktop application:
```bash
python sawit.py
```
- **Home Bento Dashboard**: Pick from 6 interactive studio cards (**Batch Compressor**, **Video & Audio Converter**, **Image & Icon Converter**, **Merge & Split PDF**, **Images ↔ PDF Studio**, **Office ↔ PDF Converter**).
- **Left Sidebar Navigation**: Jump between *Home*, *Batch Compressor*, *Advanced Settings*, *Video & Audio*, *Image & Icon*, *PDF Toolkit*, *Office ↔ PDF*, and *Activity Logs* at any time.
- **Interactive Queue & Preview**: Drag & drop files/folders (or left-click the drop zone to browse), check the top-left **Header Checkbox** to Select All, press `Space` or double-click to **Preview** with **◀ Prev / Next ▶**, or right-click to **Compress Selected Only**.

### 3. ⌨️ Headless CLI Mode (Automation & AI Agents)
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
├── requirements.txt        # Dependencies (PySide6, qtawesome, Pillow, pillow-heif, PyMuPDF, pdf2docx, python-docx)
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
│       ├── office_doc.py   # OpenXML (.docx/.pptx/.xlsx) internal media compressor
│       └── converter.py    # Universal Converter & PDF Studio Engine (Video/Audio, Image/ICO, PDF, Office<->PDF)
├── ui/
│   ├── theme.py            # ArtCraft Obsidian design system, static Google Fonts loader, & QSS
│   ├── main_window.py      # Left Sidebar Navigation, Bento Home Dashboard, & Batch Compressor Queue
│   ├── converter_panel.py  # Universal Converter & PDF Studio Workspace Panel
│   ├── preview_dialog.py   # Lazy on-demand Photo/Video/PDF preview dialog with Prev/Next navigation
│   ├── settings_panel.py   # Symmetrical 3-column settings panel with (?) tooltip badges
│   ├── confirm_dialog.py   # Strict localized 2-factor overwrite confirmation dialog
│   └── summary_support.py  # Batch completion summary card, category breakdown & support links
└── tests/
    └── test_sawit_e2e.py   # End-to-end automated test suite across all compression & conversion engines
```

### Running the Automated Test Suite
```bash
python tests/test_sawit_e2e.py
```

### Building a Standalone Executable (`SawIt.exe` / `SawIt.app`)
```bash
python build_exe.py
```

---

## ☕ Support & Donation

**SawIt is 100% free, open-source, and has zero paywalls or ads.**  
If SawIt has saved you gigabytes of storage and hours of work, please consider supporting its ongoing development:

| Region | Platform | Link |
| :--- | :--- | :--- |
| 🌍 **Global** | **Ko-fi / Buy Me a Coffee** | [https://ko-fi.com/sawit](https://ko-fi.com/sawit) |
| 💖 **Global** | **GitHub Sponsors** | [https://github.com/sponsors/sawit](https://github.com/sponsors/sawit) |
| 🇮🇩 **Indonesia** | **Saweria** | [https://saweria.co/sawit](https://saweria.co/sawit) |
| 🇮🇩 **Indonesia** | **Trakteer** | [https://trakteer.id/sawit](https://trakteer.id/sawit) |
