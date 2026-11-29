# 🌴 SawIt (Saw it) — All-in-One Private Media & Document Compressor

> **"See bloated files? Saw It. Squeeze media & documents locally."**  
> *"Peras Ukuran File, Jaga Kualitasnya — 100% Lokal & Privat di PC Anda."*

**SawIt** (*Saw it* / *Sawit*) is a fast, 100% offline, privacy-first batch media and document compressor for desktop (**PySide6 GUI**) and automation workflows (**Headless CLI**). It squeezes bloated videos, photos, PDFs, Office documents, audio files, and animated GIFs down to a fraction of their size while preserving visual clarity.

---

## ✨ Key Advantages & Features

- 🔒 **100% Local & Private (Zero Cloud Upload)**  
  Every single byte is processed directly on your machine. Sensitive company documents, personal photos, and client videos never leave your disk.
- ⚡ **Smart Hardware GPU Acceleration with Auto-Fallback**  
  Automatically probes and selects the fastest hardware encoder available on your system:
  1. **NVIDIA NVENC** (`hevc_nvenc` / `h264_nvenc`)
  2. **Intel QuickSync (QSV)** (`hevc_qsv` / `h264_qsv`)
  3. **AMD AMF** (`hevc_amf` / `h264_amf`)
  4. **Multi-Core CPU Fallback** (`libx265` / `libx264`)
- 🗂️ **5-in-1 Multi-Format Compression Engines**
  - **Video**: `.MP4`, `.MOV`, `.MKV`, `.AVI`, `.WEBM`, `.WMV`, `.FLV`, `.TS`, `.MTS`, `.M2TS`, `.3GP` (HEVC / H.264, CQ/CRF control, resolution limiter).
  - **Photo / Image**: `.JPG`, `.JPEG`, `.PNG`, `.WEBP`, `.HEIC`, `.HEIF`, `.AVIF`, `.BMP`, `.TIFF`, `.ICO` — features **Percentage Quality Mode**, **Exact Target Size Range Mode (Min–Max MB via Binary Search + Adaptive Lanczos Scaling)**, **Smart PNG Quantization** (up to 70% smaller with full alpha transparency), EXIF rotation preservation, and automatic `.HEIC` to `.JPG` conversion.
  - **PDF Documents**: `.PDF` — downsamples and re-compresses internal raster images (`150 DPI High`, `120 DPI Balanced`, `72 DPI Extreme`) + stream deflate & level-4 garbage collection without harming vector text or bookmarks.
  - **Office Documents**: `.DOCX`, `.PPTX`, `.XLSX` — inspects internal OpenXML media (`word/media/`, `ppt/media/`, `xl/media/`) and compresses embedded images in-memory without altering document layout, formulas, or animations.
  - **Audio & Animated GIF**: `.WAV`, `.FLAC`, `.MP3`, `.M4A`, `.AAC`, `.OGG`, `.OPUS`, and `.GIF` (2-pass palette optimization).
- 🛡️ **Atomic Replacement & Smart Size Guard (Zero Corruption)**
  - Supports both **Safe Copy Mode** (`SawIt_Compressed/` subfolder) and **In-Place Atomic Overwrite Mode**.
  - Writes to a temporary `<filename>.sawit_tmp.<ext>` file first, verifies header/stream integrity via `ffprobe` / `Pillow` / `PyMuPDF` / `zipfile`, checks **Smart Size Guard** (automatically skips if the compressed result is not smaller than the original), and performs an atomic `os.replace()`.
  - Protected by a **Strict 2-Factor Localized Confirmation Modal** in the GUI (`OVERWRITE` / `TIMPA` / `SOBRESCRIBIR` / `ПЕРЕЗАПИСАТЬ` / `覆盖`).
- 🌍 **6-Language Auto-Locale Detection & Live Switcher**  
  Automatically detects your OS locale on startup and lets you switch languages in real time without restarting:
  - 🇺🇸 **English (US)** (`en`)
  - 🇮🇩 **Bahasa Indonesia** (`id`)
  - 🇲🇾 **Bahasa Melayu** (`ms`)
  - 🇪🇸 **Español** (`es`)
  - 🇷🇺 **Русский** (`ru`)
  - 🇨🇳 **中文 (简体)** (`zh`)
- 💾 **SQLite Queue Persistence & Lifetime Space Saved Tracker**  
  Tracks queue items (`PENDING`, `PROCESSING`, `DONE`, `SKIPPED`, `FAILED`), remembers previously compressed files so you don't compress them twice, and displays your cumulative **Lifetime Space Saved** in the footer and summary card.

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
Launch the modern Dark/Light Emerald & Amber PySide6 desktop interface:
```bash
python sawit.py
```
- **Drag & Drop** individual files, multiple files, or entire folder trees into the drop zone.
- Select a profile (**Default Public**, **High Quality**, **Balanced**, **Extreme Squeeze**, or **Production Overwrite**).
- Click **▶️ Start Squeezing (Saw It!)** and watch real-time progress and savings.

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
├── requirements.txt        # Project dependencies
├── build_exe.py            # PyInstaller standalone SawIt.exe builder
├── core/
│   ├── config.py           # Settings manager, file categories, & community support URLs
│   ├── i18n.py             # Auto-detect OS locale & 6-language translation catalog
│   ├── hardware.py         # GPU encoder auto-detector (NVENC -> QSV -> AMF -> CPU)
│   ├── database.py         # SQLite queue manager, resume history, & lifetime stats
│   ├── logger.py           # Rotating file logger (sawit.log) & live GUI callback handler
│   ├── profiles.py         # Built-in presets & Production Overwrite profile
│   ├── worker.py           # Recursive scanner, batch worker, Atomic Overwrite & Smart Size Guard
│   └── engines/
│       ├── video_audio.py  # FFmpeg engine for Video, Audio, & 2-pass GIF palette optimization
│       ├── photo.py        # Pillow + pillow-heif engine (Quality %, Binary Search Target MB, PNG Quant)
│       ├── pdf_doc.py      # PyMuPDF internal image downsampler & stream deflater
│       └── office_doc.py   # OpenXML (.docx/.pptx/.xlsx) internal media compressor
├── ui/
│   ├── main_window.py      # Main PySide6 GUI window, Drag & Drop, Live Language Switcher
│   ├── settings_panel.py   # Granular per-engine settings tab
│   ├── confirm_dialog.py   # Strict localized 2-factor overwrite confirmation dialog
│   └── summary_support.py  # Batch completion summary card, category breakdown & support links
└── tests/
    └── test_sawit_e2e.py   # End-to-end automated test suite across all 5 file categories
```

### Running the Automated Test Suite
The repository includes an end-to-end test script that generates synthetic bloated samples (a 26 MB raw photo, a small size chart, an alpha PNG, a PDF with raster graphics, a `.docx` with embedded media, and an `.mp4` clip) in `tests/sandbox/` and verifies every engine, hardware detection, target-range precision, and GUI initialization:

```bash
python tests/test_sawit_e2e.py
```

### Building a Standalone Executable (`SawIt.exe`)
Package SawIt into a standalone Windows executable using PyInstaller:

```bash
python build_exe.py
```
The compiled executable will be generated in `dist/SawIt/SawIt.exe`.

### Contributing
1. Fork the repository and create your feature branch (`git checkout -b feat/amazing-feature`).
2. Run `python tests/test_sawit_e2e.py` to make sure all compression engines and safety guards pass.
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
