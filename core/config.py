"""
SawIt (Saw it) — Core Configuration & Monetization / Support Links
"""
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict

APP_NAME = "SawIt"
APP_TITLE = "SawIt — All-in-One Private Media & Document Compressor"
APP_VERSION = "2.0.1-beta.1"
APP_AUTHOR = "SawIt Community"

# Base paths (PyInstaller frozen-safe)
if getattr(sys, "frozen", False):
    BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    if sys.platform == "win32":
        DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / "SawIt"
    else:
        DATA_DIR = Path.home() / ".sawit"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR

SETTINGS_FILE = DATA_DIR / "settings.json"
DB_FILE = DATA_DIR / "sawit_queue.db"
LOG_FILE = DATA_DIR / "sawit.log"


def get_ffmpeg_bin() -> str:
    """Resolve bundled ffmpeg executable first, then fall back to system PATH."""
    exe_name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    candidates = [
        BASE_DIR / "bin" / exe_name,
        Path(sys.executable).resolve().parent / "bin" / exe_name,
        Path(sys.executable).resolve().parent / exe_name,
    ]
    for cand in candidates:
        if cand.exists() and cand.is_file():
            return str(cand)
    return shutil.which("ffmpeg") or "ffmpeg"


def get_ffprobe_bin() -> str:
    """Resolve bundled ffprobe executable first, then fall back to system PATH."""
    exe_name = "ffprobe.exe" if sys.platform == "win32" else "ffprobe"
    candidates = [
        BASE_DIR / "bin" / exe_name,
        Path(sys.executable).resolve().parent / "bin" / exe_name,
        Path(sys.executable).resolve().parent / exe_name,
    ]
    for cand in candidates:
        if cand.exists() and cand.is_file():
            return str(cand)
    return shutil.which("ffprobe") or "ffprobe"

# Supported file categories & extensions (lowercase with leading dot)
CATEGORY_EXTENSIONS: Dict[str, tuple[str, ...]] = {
    "video": (
        ".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv",
        ".flv", ".ts", ".mts", ".m2ts", ".3gp",
    ),
    "photo": (
        ".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif",
        ".avif", ".bmp", ".tiff", ".tif", ".ico",
    ),
    "pdf": (".pdf",),
    "office": (".docx", ".pptx", ".xlsx"),
    "audio_gif": (
        ".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg",
        ".opus", ".gif",
    ),
}

ALL_EXTENSIONS: Dict[str, str] = {
    ext: cat
    for cat, exts in CATEGORY_EXTENSIONS.items()
    for ext in exts
}

# Community Monetization / Support URLs (Configurable)
SUPPORT_LINKS: Dict[str, Dict[str, str]] = {
    "id": {
        "primary_name": "Saweria / Trakteer",
        "primary_url": "https://saweria.co/gfrnvibes",
        "secondary_name": "Trakteer.id",
        "secondary_url": "https://trakteer.id/gupron_nurjalil/gift",
        "github_url": "https://github.com/gfrnvibes/sawit-compressor.git",
    },
    "ms": {
        "primary_name": "Ko-fi / Saweria",
        "primary_url": "https://ko-fi.com/sawit",
        "secondary_name": "Saweria",
        "secondary_url": "https://saweria.co/gfrnvibes",
        "github_url": "https://github.com/gfrnvibes/sawit-compressor.git",
    },
    "global": {
        "primary_name": "Ko-fi / Buy Me a Coffee",
        "primary_url": "https://ko-fi.com/sawit",
        "secondary_name": "GitHub Sponsors",
        "secondary_url": "https://github.com/sponsors/sawit",
        "github_url": "https://github.com/gfrnvibes/sawit-compressor.git",
    },
}

PARTNER_RECOMMENDATIONS = [
    {
        "title": "NVMe SSD Storage Upgrade",
        "desc": "Speed up batch 4K video & RAW photo processing up to 5x faster.",
        "url": "https://github.com/gfrnvibes/sawit-compressor.git#recommended-hardware",
    },
    {
        "title": "FFmpeg Full Build (Gyan.dev)",
        "desc": "Official static FFmpeg build with NVIDIA NVENC, Intel QSV & AMD AMF.",
        "url": "https://www.gyan.dev/ffmpeg/builds/",
    },
]

DEFAULT_SETTINGS: Dict[str, Any] = {
    "language": "auto",
    "theme": "dark",
    "active_profile": "default_public",
    "output_mode": "safe_copy",  # "safe_copy" | "custom_folder" | "overwrite"
    "output_subfolder": "SawIt_Compressed",
    "custom_output_dir": "",
    "output_suffix": "_sawit",
    "skip_already_compressed": True,
    "min_file_size_kb": 0,
    "categories": {
        "video": True,
        "photo": True,
        "pdf": True,
        "office": True,
        "audio_gif": True,
    },
    # Video settings
    "video_codec": "hevc",         # "hevc" | "h264"
    "video_cq": 24,                # 18 - 35
    "video_preset": "balanced",    # "fast" | "balanced" | "high_efficiency"
    "video_max_res": "original",   # "original" | "8k" | "4k" | "2k" | "1080p" | "720p" | "480p"
    "video_max_fps": "original",   # "original" | "60" | "30" | "24"
    "video_audio_mode": "aac_128k",  # "aac_128k" | "aac_192k" | "copy" | "mute"
    "video_force_mp4": False,
    "eco_cpu_mode": False,         # Low-Spec / Eco Thermal Mode (limits CPU threads & priority)
    # Photo settings
    "photo_mode": "quality",     # "quality" | "target_range"
    "photo_quality": 80,         # 1 - 100
    "photo_min_mb": 1.0,
    "photo_max_mb": 2.0,
    "photo_convert_heic_to_jpg": True,
    "photo_smart_png_quant": True,
    # PDF settings
    "pdf_preset": "balanced",    # "high" (150 DPI) | "balanced" (120 DPI) | "extreme" (72 DPI)
    # Office settings
    "office_image_quality": 78,
    "office_max_image_dim": 1920,
    # Audio & GIF settings
    "audio_bitrate_kbps": 128,
    "gif_max_fps": 15,
    "gif_max_width": 800,
}


def detect_category(file_path: str | Path) -> str | None:
    """Return category key ('video', 'photo', 'pdf', 'office', 'audio_gif') or None."""
    ext = Path(file_path).suffix.lower()
    return ALL_EXTENSIONS.get(ext)


def format_bytes(num_bytes: int | float) -> str:
    """Format byte count into human-readable string (KB, MB, GB, TB)."""
    val = float(max(0, num_bytes))
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if val < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(val)} B"
            return f"{val:.2f} {unit}"
        val /= 1024.0
    return f"{val:.2f} TB"


def get_support_info(lang_code: str) -> Dict[str, str]:
    """Return locale-aware support URLs based on active language code."""
    if lang_code == "id":
        return SUPPORT_LINKS["id"]
    if lang_code == "ms":
        return SUPPORT_LINKS["ms"]
    return SUPPORT_LINKS["global"]


class ConfigManager:
    """Manages persistent application settings in settings.json."""

    def __init__(self, settings_path: Path = SETTINGS_FILE) -> None:
        self.settings_path = settings_path
        self.data: Dict[str, Any] = json.loads(json.dumps(DEFAULT_SETTINGS))
        self.load()

    def load(self) -> Dict[str, Any]:
        if self.settings_path.exists():
            try:
                with open(self.settings_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    for k, v in loaded.items():
                        if k == "categories" and isinstance(v, dict):
                            self.data["categories"].update(v)
                        else:
                            self.data[k] = v
            except Exception:
                pass
        return self.data

    def save(self) -> None:
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self.settings_path.with_suffix(".json.tmp")
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            os.replace(tmp_path, self.settings_path)
        except Exception:
            pass

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any, auto_save: bool = True) -> None:
        self.data[key] = value
        if auto_save:
            self.save()
