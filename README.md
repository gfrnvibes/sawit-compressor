<div align="center">

# 🌴 SawIt Studio (Saw it) v2.0
### All-in-One Private Media & Document Compressor + Universal Converter Suite

**"See bloated files? Saw It. Squeeze, convert & craft media and documents 100% locally."**  
*"Pusat Kompresi & Konversi Segala Format File — 100% Lokal, Super Cepat & Privat di PC Anda."*

[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-10b981?style=for-the-badge)](#%EF%B8%8F-cross-platform--legacy-pc-compatibility)
[![Frontend](https://img.shields.io/badge/UI-Next.js_15_%2B_Tailwind_CSS-a855f7?style=for-the-badge)](#%EF%B8%8F-desktop-app--web-studio-mode)
[![Backend](https://img.shields.io/badge/Core-Python_3.11_%2B_FastAPI_%2B_PyWebView-38bdf8?style=for-the-badge)](#-project-structure--development)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Offline_%26_Hardened-059669?style=for-the-badge)](#-why-sawit-studio)

</div>

---

## 🌟 Why SawIt Studio?

**SawIt Studio** (*Saw it* / *Sawit*) unifies **high-ratio batch file compression** and a **universal format converter & PDF toolkit** into one sleek desktop application (**Next.js 15 + Tailwind CSS + PyWebView Native Window**) and automation engine (**Headless CLI**).

| Core Pillar | What It Means for You |
| :--- | :--- |
| 🗜️ **Batch Compressor + Universal Converter** | Compress Videos, Photos, PDFs, Office Docs, Audio & GIFs by **60%–90%**, OR convert across formats, merge/split PDFs, compile images to PDF, and convert **PDF ↔ Word (`.docx`)** in one place. |
| 🎨 **Next.js ArtCraft-Inspired Obsidian UI** | Built with **Next.js 15 & Tailwind CSS** featuring subtle ambient mesh gradients, high-contrast typography, smooth hover lift & shimmer micro-animations, a **Left Vertical Sidebar**, and a **3×2 Bento Grid Home Dashboard**. |
| 🪶 **Ultra-Lightweight Desktop Executable** | Uses **FastAPI + PyWebView** (powered by OS-native WebView2 / WebKit) instead of bulky 250 MB Qt bundles—delivering a native desktop window (`SawIt.exe`) that can also open in any browser (`--browser`). |
| 🔒 **100% Offline & Hardened Security** | Zero cloud uploads, zero watermarks. Protected by **Anti-Command Injection** (`shell=False`), **Decompression Bomb Guard**, **ZIP Slip Traversal Guard**, and **Atomic File Replacement**. |
| 🖥️ **All Major OS & Legacy PC Safe** | Runs on **Windows 10/11**, **macOS (Apple Silicon & Intel)**, and **Linux**. Includes **Eco CPU Mode (`--eco-cpu`)** and in-memory RAM processing to protect SSD lifespan and keep older laptops cool. |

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
1. **Python 3.11+** and **Node.js 18+** (only needed when rebuilding the Next.js frontend; pre-built static files are in `web/out/`).
2. **FFmpeg & `ffprobe`** installed in your system `PATH`:
   - **Windows**: `winget install Gyan.FFmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Linux (Ubuntu/Debian)**: `sudo apt install ffmpeg`

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 2. 🖥️ Desktop App & Web Studio Mode
```bash
# Open SawIt Studio as a standalone native desktop window (PyWebView)
python sawit.py

# Or open SawIt Studio directly in your web browser (Chrome / Edge / Brave)
python sawit.py --browser
```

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
├── sawit.py                # Dual-mode entry point (PyWebView Desktop App, Browser Mode & Headless CLI)
├── requirements.txt        # Lightweight Python dependencies (FastAPI, Uvicorn, PyWebView, Pillow, PyMuPDF, pdf2docx)
├── build_exe.py            # Cross-platform PyInstaller builder bundling Next.js static export into SawIt.exe
├── core/
│   ├── api_server.py       # Local FastAPI REST bridge, native OS file dialogs, & Next.js static file server
│   ├── config.py           # Settings manager, file categories, & community support URLs
│   ├── i18n.py             # Auto-detect OS locale & 6-language translation catalog + tooltips
│   ├── hardware.py         # Cross-OS GPU detector (NVENC -> VideoToolbox -> QSV -> AMF -> CPU + Eco Mode)
│   ├── database.py         # SQLite queue manager, resume history, & lifetime space saved stats
│   ├── logger.py           # Rotating file logger (sawit.log) & live log buffer
│   ├── profiles.py         # Built-in presets & Production Overwrite profile
│   ├── worker.py           # Recursive scanner, batch worker, Atomic Overwrite & Smart Size Guard
│   └── engines/
│       ├── video_audio.py  # FFmpeg engine for Video (8K..480p, FPS, GPU/Eco), Audio, & 2-pass GIF
│       ├── photo.py        # Pillow + pillow-heif engine (Quality %, Binary Search Target MB, PNG Quant)
│       ├── pdf_doc.py      # PyMuPDF internal image downsampler & stream deflater
│       ├── office_doc.py   # OpenXML (.docx/.pptx/.xlsx) internal media compressor
│       └── converter.py    # Universal Converter & PDF Studio Engine (Video/Audio, Image/ICO, PDF, Office<->PDF)
├── web/                    # Next.js 15 + Tailwind CSS ArtCraft Studio Frontend
│   ├── app/
│   │   ├── globals.css     # Ambient mesh gradients, hover glow lifts, shimmer progress bar & scrollbars
│   │   ├── layout.tsx      # Root layout with Next.js default system/Geist typography
│   │   └── page.tsx        # Complete ArtCraft Sidebar, Bento Home Dashboard, Queue, Converter & Modals
│   ├── out/                # Compiled static HTML/CSS/JS bundle served offline by SawIt
│   ├── next.config.mjs     # Static export configuration (`output: "export"`)
│   └── package.json        # Next.js, React 19, Tailwind CSS, & Lucide Icons
└── tests/
    └── test_sawit_e2e.py   # End-to-end automated test suite across all engines & FastAPI/Next.js bridge
```

### Rebuilding the Next.js Frontend & Standalone Executable (`SawIt.exe`)
```bash
# 1. Rebuild the Next.js static frontend (if you modify web/app/page.tsx)
cd web && npm run build && cd ..

# 2. Run the end-to-end verification test suite
python tests/test_sawit_e2e.py

# 3. Build standalone SawIt.exe with PyInstaller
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
