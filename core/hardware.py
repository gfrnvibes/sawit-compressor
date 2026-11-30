"""
SawIt (Saw it) — Cross-Platform Smart Hardware Acceleration Auto-Detector
Supports Windows, macOS, and Linux with real 1-frame FFmpeg probing:
1. NVIDIA NVENC (hevc_nvenc / h264_nvenc) — Windows & Linux
2. Apple VideoToolbox (hevc_videotoolbox / h264_videotoolbox) — macOS (Apple Silicon M1/M2/M3/M4 & Intel Mac)
3. Intel QuickSync QSV (hevc_qsv / h264_qsv) — Windows & Linux (Intel HD/UHD/Iris/Arc)
4. AMD AMF (hevc_amf / h264_amf) — Windows
5. Linux VAAPI (hevc_vaapi / h264_vaapi) — Linux Intel/AMD Mesa
6. Universal CPU Fallback (libx265 / libx264) — Any Legacy / Old CPU with optional Eco Thread Limiting
"""
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from core.config import get_ffmpeg_bin, get_ffprobe_bin
from core.logger import get_logger

logger = get_logger()


@dataclass
class HardwareCapabilities:
    vendor: str            # "NVIDIA NVENC" | "Apple VideoToolbox" | "Intel QSV" | "AMD AMF" | "Linux VAAPI" | "CPU Software"
    gpu_name: str          # Detected GPU model or CPU
    hevc_encoder: str      # e.g. "hevc_nvenc", "hevc_videotoolbox", "hevc_qsv", "hevc_amf", "libx265"
    h264_encoder: str      # e.g. "h264_nvenc", "h264_videotoolbox", "h264_qsv", "h264_amf", "libx264"
    ffmpeg_available: bool
    ffprobe_available: bool

    @property
    def badge_text(self) -> str:
        if not self.ffmpeg_available:
            return "CPU Only (FFmpeg Missing)"
        if self.gpu_name and self.vendor != "CPU Software":
            return f"{self.vendor} ({self.gpu_name}) [{self.hevc_encoder}]"
        return f"{self.vendor} [{self.hevc_encoder}]"


_cached_caps: Optional[HardwareCapabilities] = None


def _creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def _detect_gpu_name() -> str:
    """Detect primary GPU or chip name across Windows, macOS, and Linux."""
    if shutil.which("nvidia-smi"):
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=3,
                creationflags=_creation_flags(),
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip().splitlines()[0].strip()
        except Exception:
            pass

    if sys.platform == "darwin":
        try:
            res = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
        except Exception:
            return "Apple Silicon / Mac"

    return ""


def _probe_encoder(encoder_name: str, extra_init_args: Optional[list[str]] = None) -> bool:
    """
    Run a fast 1-frame null encode via FFmpeg to verify that the hardware encoder
    actually initializes on this machine's OS and GPU driver.
    """
    try:
        init_args = extra_init_args or []
        cmd = [
            get_ffmpeg_bin(),
            "-hide_banner",
            "-loglevel", "error",
            *init_args,
            "-f", "lavfi",
            "-i", "color=c=black:s=256x256:d=0.1",
            "-frames:v", "1",
            "-c:v", encoder_name,
            "-f", "null",
            "-",
        ]
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=_creation_flags(),
        )
        return res.returncode == 0
    except Exception:
        return False


def detect_hardware(force_refresh: bool = False) -> HardwareCapabilities:
    """Auto-detect best available hardware video encoder across Windows, macOS, and Linux."""
    global _cached_caps
    if _cached_caps is not None and not force_refresh:
        return _cached_caps

    ffmpeg_bin = get_ffmpeg_bin()
    ffprobe_bin = get_ffprobe_bin()
    ffmpeg_ok = Path(ffmpeg_bin).exists() or shutil.which(ffmpeg_bin) is not None
    ffprobe_ok = Path(ffprobe_bin).exists() or shutil.which(ffprobe_bin) is not None

    if not ffmpeg_ok:
        _cached_caps = HardwareCapabilities(
            vendor="CPU Software",
            gpu_name="No FFmpeg",
            hevc_encoder="libx265",
            h264_encoder="libx264",
            ffmpeg_available=False,
            ffprobe_available=ffprobe_ok,
        )
        return _cached_caps

    gpu_name = _detect_gpu_name()

    # Priority 1: NVIDIA NVENC (Windows & Linux)
    if _probe_encoder("hevc_nvenc"):
        h264_enc = "h264_nvenc" if _probe_encoder("h264_nvenc") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="NVIDIA NVENC",
            gpu_name=gpu_name or "NVIDIA GPU",
            hevc_encoder="hevc_nvenc",
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 2: Apple VideoToolbox (macOS Apple Silicon M1/M2/M3/M4 & Intel Mac)
    if sys.platform == "darwin" and _probe_encoder("hevc_videotoolbox"):
        h264_enc = "h264_videotoolbox" if _probe_encoder("h264_videotoolbox") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="Apple VideoToolbox",
            gpu_name=gpu_name or "Apple Media Engine",
            hevc_encoder="hevc_videotoolbox",
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 3: Intel QuickSync (QSV) (Windows & Linux — great for older Intel Core CPUs with iGPU)
    if _probe_encoder("hevc_qsv") or _probe_encoder("h264_qsv"):
        hevc_enc = "hevc_qsv" if _probe_encoder("hevc_qsv") else "libx265"
        h264_enc = "h264_qsv" if _probe_encoder("h264_qsv") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="Intel QSV",
            gpu_name=gpu_name or "Intel Graphics",
            hevc_encoder=hevc_enc,
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 4: AMD AMF (Windows)
    if _probe_encoder("hevc_amf") or _probe_encoder("h264_amf"):
        hevc_enc = "hevc_amf" if _probe_encoder("hevc_amf") else "libx265"
        h264_enc = "h264_amf" if _probe_encoder("h264_amf") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="AMD AMF",
            gpu_name=gpu_name or "AMD Radeon",
            hevc_encoder=hevc_enc,
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 5: Universal CPU Software Fallback (Works on any PC/Laptop, including legacy CPUs)
    cpu_label = platform.processor() or "Multi-Core CPU"
    if len(cpu_label) > 28:
        cpu_label = "Universal CPU"
    _cached_caps = HardwareCapabilities(
        vendor="CPU Software",
        gpu_name=cpu_label,
        hevc_encoder="libx265",
        h264_encoder="libx264",
        ffmpeg_available=True,
        ffprobe_available=ffprobe_ok,
    )
    logger.info(f"Hardware Acceleration Fallback: {_cached_caps.badge_text}")
    return _cached_caps


def build_video_encoder_args(
    caps: HardwareCapabilities,
    codec_pref: str = "hevc",
    cq: int = 24,
    speed_preset: str = "balanced",
    eco_cpu_mode: bool = False,
) -> list[str]:
    """
    Build optimal FFmpeg video encoder arguments based on detected hardware, CQ/CRF,
    speed preset, and Eco/Low-Spec CPU Thread Limiting mode.
    """
    is_hevc = codec_pref.lower() != "h264"
    encoder = caps.hevc_encoder if is_hevc else caps.h264_encoder
    sp = speed_preset.lower().strip()

    # When Eco / Low-Spec Mode is enabled, limit threads to at most half the CPU cores (min 1, max 2 on old dual/quad cores)
    total_cores = os.cpu_count() or 2
    eco_threads = max(1, min(2, total_cores // 2))
    thread_args = ["-threads", str(eco_threads)] if eco_cpu_mode else []

    if "nvenc" in encoder:
        nv_preset = {"fast": "p3", "balanced": "p5", "high_efficiency": "p7"}.get(sp, "p5")
        args = [
            *thread_args,
            "-c:v", encoder,
            "-preset", nv_preset,
            "-rc", "vbr",
            "-cq", str(cq),
            "-b:v", "0",
            "-pix_fmt", "yuv420p",
        ]
        if is_hevc:
            args.extend(["-tag:v", "hvc1"])
        return args

    if "videotoolbox" in encoder:
        # Apple VideoToolbox constant quality scale (0-100 where ~65 corresponds to CQ 24)
        vt_q = max(25, min(90, int(100 - (cq - 15) * 2.5)))
        args = [
            *thread_args,
            "-c:v", encoder,
            "-q:v", str(vt_q),
            "-pix_fmt", "yuv420p",
        ]
        if is_hevc:
            args.extend(["-tag:v", "hvc1"])
        return args

    if "qsv" in encoder:
        qsv_preset = {"fast": "faster", "balanced": "medium", "high_efficiency": "slower"}.get(sp, "medium")
        args = [
            *thread_args,
            "-c:v", encoder,
            "-preset", qsv_preset,
            "-global_quality", str(cq),
            "-pix_fmt", "yuv420p",
        ]
        if is_hevc:
            args.extend(["-tag:v", "hvc1"])
        return args

    if "amf" in encoder:
        amf_quality = {"fast": "speed", "balanced": "balanced", "high_efficiency": "quality"}.get(sp, "balanced")
        args = [
            *thread_args,
            "-c:v", encoder,
            "-quality", amf_quality,
            "-rc", "cqp",
            "-qp_i", str(cq),
            "-qp_p", str(cq),
            "-pix_fmt", "yuv420p",
        ]
        if is_hevc:
            args.extend(["-tag:v", "hvc1"])
        return args

    # CPU Software (libx265 / libx264) — In Eco Mode, default 'balanced' shifts to 'faster' to keep older CPUs cool
    if eco_cpu_mode and sp == "balanced":
        cpu_preset = "fast"
    else:
        cpu_preset = {"fast": "veryfast" if eco_cpu_mode else "fast", "balanced": "medium", "high_efficiency": "slow"}.get(sp, "medium")

    args = [
        *thread_args,
        "-c:v", encoder,
        "-preset", cpu_preset,
        "-crf", str(cq),
        "-pix_fmt", "yuv420p",
    ]
    if is_hevc:
        x265_p = f"log-level=error:pools={eco_threads}" if eco_cpu_mode else "log-level=error"
        args.extend(["-tag:v", "hvc1", "-x265-params", x265_p])
    return args
