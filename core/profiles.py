"""
SawIt (Saw it) — Preset & Production Profiles Manager
Includes:
- default_public: Safe Copy, Balanced Preset
- high_quality: Sharp Visuals (~40-60% savings)
- balanced: Recommended (~70-80% savings)
- extreme: Smallest Size
- production: In-Place Atomic Overwrite, Video HEVC CQ 24 + AAC 128k,
              Photo Target Size Range 1.0 MB – 2.0 MB (skips small charts < 1.0 MB)
"""
from typing import Any, Dict

PROFILES: Dict[str, Dict[str, Any]] = {
    "default_public": {
        "name_key": "profile_default_public",
        "settings": {
            "output_mode": "safe_copy",
            "video_codec": "hevc",
            "video_cq": 24,
            "video_max_res": "original",
            "video_audio_mode": "aac_128k",
            "photo_mode": "quality",
            "photo_quality": 80,
            "photo_convert_heic_to_jpg": True,
            "photo_smart_png_quant": True,
            "pdf_preset": "balanced",
            "office_image_quality": 78,
            "audio_bitrate_kbps": 128,
            "gif_max_fps": 15,
            "gif_max_width": 800,
        },
    },
    "high_quality": {
        "name_key": "profile_high_quality",
        "settings": {
            "video_codec": "hevc",
            "video_cq": 20,
            "video_max_res": "original",
            "video_audio_mode": "aac_192k",
            "photo_mode": "quality",
            "photo_quality": 88,
            "photo_smart_png_quant": True,
            "pdf_preset": "high",
            "office_image_quality": 85,
            "audio_bitrate_kbps": 192,
            "gif_max_fps": 20,
            "gif_max_width": 1080,
        },
    },
    "balanced": {
        "name_key": "profile_balanced",
        "settings": {
            "video_codec": "hevc",
            "video_cq": 24,
            "video_max_res": "original",
            "video_audio_mode": "aac_128k",
            "photo_mode": "quality",
            "photo_quality": 80,
            "photo_smart_png_quant": True,
            "pdf_preset": "balanced",
            "office_image_quality": 75,
            "audio_bitrate_kbps": 128,
            "gif_max_fps": 15,
            "gif_max_width": 800,
        },
    },
    "extreme": {
        "name_key": "profile_extreme",
        "settings": {
            "video_codec": "hevc",
            "video_cq": 30,
            "video_max_res": "1080p",
            "video_audio_mode": "aac_128k",
            "photo_mode": "quality",
            "photo_quality": 65,
            "photo_smart_png_quant": True,
            "pdf_preset": "extreme",
            "office_image_quality": 60,
            "audio_bitrate_kbps": 96,
            "gif_max_fps": 12,
            "gif_max_width": 640,
        },
    },
    "production": {
        "name_key": "profile_production",
        "settings": {
            "output_mode": "overwrite",
            "video_codec": "hevc",
            "video_cq": 24,
            "video_max_res": "original",
            "video_audio_mode": "aac_128k",
            "photo_mode": "target_range",
            "photo_min_mb": 1.0,
            "photo_max_mb": 2.0,
            "photo_quality": 85,
            "photo_convert_heic_to_jpg": True,
            "photo_smart_png_quant": True,
            "pdf_preset": "balanced",
            "office_image_quality": 78,
            "audio_bitrate_kbps": 128,
            "gif_max_fps": 15,
            "gif_max_width": 800,
        },
    },
}


def apply_profile_to_settings(profile_key: str, current_settings: Dict[str, Any]) -> Dict[str, Any]:
    """Update settings dictionary with values from the chosen profile."""
    key = profile_key.lower().strip()
    if key in PROFILES:
        current_settings["active_profile"] = key
        for k, v in PROFILES[key]["settings"].items():
            current_settings[k] = v
    return current_settings
