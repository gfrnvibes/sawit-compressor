"""
SawIt (Saw it) — Video, Audio, & Animated GIF Engine (FFmpeg + ffprobe)
Supports:
- Video: .MP4, .MOV, .MKV, .AVI, .WEBM, .WMV, .FLV, .TS, .MTS, .M2TS, .3GP
  with hardware acceleration (NVENC / QSV / AMF / CPU fallback)
- Audio: .WAV, .FLAC, .MP3, .M4A, .AAC, .OGG, .OPUS
- Animated GIF: 2-pass palettegen/paletteuse optimization + FPS & width scaling
"""
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

from core.config import get_ffmpeg_bin, get_ffprobe_bin
from core.hardware import HardwareCapabilities, build_video_encoder_args, detect_hardware
from core.logger import get_logger

logger = get_logger()


def _creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def verify_media_file(file_path: Path) -> bool:
    """Verify media integrity using ffprobe (must exist, size > 0, valid streams)."""
    if not file_path.exists() or file_path.stat().st_size == 0:
        return False
    try:
        cmd = [
            get_ffprobe_bin(),
            "-v", "error",
            "-show_entries", "format=duration,size:stream=codec_type",
            "-of", "json",
            str(file_path),
        ]
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15,
            creationflags=_creation_flags(),
        )
        if res.returncode != 0:
            return False
        data = json.loads(res.stdout or "{}")
        streams = data.get("streams", [])
        return len(streams) > 0
    except Exception:
        return file_path.exists() and file_path.stat().st_size > 64


def compress_video(
    input_path: Path,
    output_path: Path,
    settings: Dict[str, Any],
    caps: Optional[HardwareCapabilities] = None,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> Tuple[bool, str]:
    """
    Compress video file using detected GPU/CPU encoder.
    Automatically retries with CPU fallback (libx265/libx264) if GPU encode fails on an unusual pixel format.
    """
    if caps is None:
        caps = detect_hardware()

    codec_pref = str(settings.get("video_codec", "hevc")).lower()
    cq = int(settings.get("video_cq", 24))
    speed_preset = str(settings.get("video_preset", "balanced")).lower()
    max_res = str(settings.get("video_max_res", "original")).lower()
    max_fps = str(settings.get("video_max_fps", "original")).lower()
    audio_mode = str(settings.get("video_audio_mode", "aac_128k")).lower()
    eco_mode = bool(settings.get("eco_cpu_mode", False))
    ext = output_path.suffix.lower()

    # WebM container requires VP9/Opus unless converted to MP4
    if ext == ".webm":
        v_args = ["-c:v", "libvpx-vp9", "-crf", str(cq), "-b:v", "0"]
        if eco_mode:
            v_args.extend(["-threads", "2", "-cpu-used", "4"])
        a_args = ["-an"] if audio_mode == "mute" else ["-c:a", "libopus", "-b:a", "128k"]
    else:
        v_args = build_video_encoder_args(
            caps,
            codec_pref=codec_pref,
            cq=cq,
            speed_preset=speed_preset,
            eco_cpu_mode=eco_mode,
        )
        if audio_mode == "mute":
            a_args = ["-an"]
        elif audio_mode == "copy":
            a_args = ["-c:a", "copy"]
        elif audio_mode == "aac_192k":
            a_args = ["-c:a", "aac", "-b:a", "192k"]
        else:
            a_args = ["-c:a", "aac", "-b:a", "128k"]

    vf_filters = []
    res_width_map = {
        "8k": 7680,
        "4k": 3840,
        "2k": 2560,
        "1080p": 1920,
        "720p": 1280,
        "480p": 854,
    }
    if max_res in res_width_map:
        w_lim = res_width_map[max_res]
        vf_filters.append(f"scale='min({w_lim},iw)':-2")
    else:
        # Ensure even dimensions for hardware encoders
        vf_filters.append("scale='trunc(iw/2)*2':'trunc(ih/2)*2'")

    if max_fps in ("60", "30", "24"):
        vf_filters.append(f"fps='min(source_fps,{max_fps})'")

    vf_arg = ["-vf", ",".join(vf_filters)] if vf_filters else []
    movflags = ["-movflags", "+faststart"] if ext in (".mp4", ".mov", ".m4v") else []

    def _run_ffmpeg(encoder_args: list[str]) -> Tuple[bool, str]:
        cmd = [
            get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(input_path),
            *vf_arg,
            *encoder_args,
            *a_args,
            *movflags,
            str(output_path),
        ]
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                creationflags=_creation_flags(),
            )
            while proc.poll() is None:
                if cancel_check and cancel_check():
                    proc.terminate()
                    return False, "Cancelled by user"
                try:
                    proc.wait(timeout=0.4)
                except subprocess.TimeoutExpired:
                    continue
            _, stderr = proc.communicate()
            if proc.returncode == 0 and verify_media_file(output_path):
                return True, "OK"
            return False, (stderr or "FFmpeg failed").strip()
        except Exception as exc:
            return False, str(exc)

    ok, msg = _run_ffmpeg(v_args)
    if not ok and caps.vendor != "CPU Software" and ext != ".webm":
        if cancel_check and cancel_check():
            return False, msg
        logger.warning(f"GPU encode failed for {input_path.name} ({msg}), falling back to CPU...")
        cpu_caps = HardwareCapabilities(
            vendor="CPU Software",
            gpu_name="CPU Fallback",
            hevc_encoder="libx265",
            h264_encoder="libx264",
            ffmpeg_available=True,
            ffprobe_available=True,
        )
        cpu_v_args = build_video_encoder_args(
            cpu_caps,
            codec_pref=codec_pref,
            cq=cq,
            speed_preset=speed_preset,
            eco_cpu_mode=eco_mode,
        )
        ok, msg = _run_ffmpeg(cpu_v_args)

    return ok, msg


def compress_audio_or_gif(
    input_path: Path,
    output_path: Path,
    settings: Dict[str, Any],
) -> Tuple[bool, str]:
    """Compress audio files or optimize animated GIFs via FFmpeg."""
    ext = output_path.suffix.lower()

    if ext == ".gif":
        fps = int(settings.get("gif_max_fps", 15))
        max_w = int(settings.get("gif_max_width", 800))
        vf = (
            f"fps={fps},scale='min({max_w},iw)':-1:flags=lanczos,"
            "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];"
            "[s1][p]paletteuse=dither=bayer:bayer_scale=3"
        )
        cmd = [
            get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(input_path),
            "-vf", vf,
            "-loop", "0",
            str(output_path),
        ]
    else:
        bitrate = f"{int(settings.get('audio_bitrate_kbps', 128))}k"
        if ext == ".mp3":
            codec_args = ["-c:a", "libmp3lame", "-b:a", bitrate]
        elif ext in (".m4a", ".aac"):
            codec_args = ["-c:a", "aac", "-b:a", bitrate]
        elif ext == ".ogg":
            codec_args = ["-c:a", "libvorbis", "-b:a", bitrate]
        elif ext == ".opus":
            codec_args = ["-c:a", "libopus", "-b:a", "96k"]
        elif ext == ".flac":
            codec_args = ["-c:a", "flac", "-compression_level", "12"]
        elif ext == ".wav":
            # Downsample high-res PCM WAV to 16-bit 44.1kHz stereo
            codec_args = ["-c:a", "pcm_s16le", "-ar", "44100"]
        else:
            codec_args = ["-b:a", bitrate]

        cmd = [
            get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(input_path),
            "-vn",
            *codec_args,
            str(output_path),
        ]

    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,
            creationflags=_creation_flags(),
        )
        if res.returncode == 0 and verify_media_file(output_path):
            return True, "OK"
        return False, (res.stderr or "FFmpeg audio/gif error").strip()
    except Exception as exc:
        return False, str(exc)
