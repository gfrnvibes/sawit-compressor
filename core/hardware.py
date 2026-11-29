"""
SawIt (Saw it) — Smart Hardware Acceleration Auto-Detector
Priority:
1. NVIDIA NVENC (hevc_nvenc / h264_nvenc)
2. Intel QSV (hevc_qsv / h264_qsv)
3. AMD AMF (hevc_amf / h264_amf)
4. CPU Fallback (libx265 / libx264)
"""
import shutil
import subprocess
from dataclasses import dataclass
from typing import Dict, Optional

from core.logger import get_logger

logger = get_logger()


@dataclass
class HardwareCapabilities:
    vendor: str            # "NVIDIA NVENC" | "Intel QSV" | "AMD AMF" | "CPU Software"
    gpu_name: str          # Detected GPU model or CPU
    hevc_encoder: str      # e.g. "hevc_nvenc", "hevc_qsv", "hevc_amf", "libx265"
    h264_encoder: str      # e.g. "h264_nvenc", "h264_qsv", "h264_amf", "libx264"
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
    import sys
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def _detect_gpu_name() -> str:
    """Detect primary GPU name via nvidia-smi or Windows WMIC/PowerShell."""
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
    return ""


def _probe_encoder(encoder_name: str) -> bool:
    """
    Run a fast 1-frame null encode via FFmpeg to verify that the hardware encoder
    actually initializes on this machine's GPU driver.
    """
    try:
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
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
    """Auto-detect best available hardware video encoder with real 1-frame probe."""
    global _cached_caps
    if _cached_caps is not None and not force_refresh:
        return _cached_caps

    ffmpeg_ok = shutil.which("ffmpeg") is not None
    ffprobe_ok = shutil.which("ffprobe") is not None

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

    # Priority 1: NVIDIA NVENC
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

    # Priority 2: Intel QuickSync (QSV)
    if _probe_encoder("hevc_qsv"):
        h264_enc = "h264_qsv" if _probe_encoder("h264_qsv") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="Intel QSV",
            gpu_name=gpu_name or "Intel Graphics",
            hevc_encoder="hevc_qsv",
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 3: AMD AMF
    if _probe_encoder("hevc_amf"):
        h264_enc = "h264_amf" if _probe_encoder("h264_amf") else "libx264"
        _cached_caps = HardwareCapabilities(
            vendor="AMD AMF",
            gpu_name=gpu_name or "AMD Radeon",
            hevc_encoder="hevc_amf",
            h264_encoder=h264_enc,
            ffmpeg_available=True,
            ffprobe_available=ffprobe_ok,
        )
        logger.info(f"Hardware Acceleration Detected: {_cached_caps.badge_text}")
        return _cached_caps

    # Priority 4: CPU Fallback (libx265 / libx264)
    _cached_caps = HardwareCapabilities(
        vendor="CPU Software",
        gpu_name="Multi-Core CPU",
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
) -> list[str]:
    """
    Build optimal FFmpeg video encoder arguments based on detected hardware, CQ/CRF, and speed preset.
    speed_preset: 'fast' | 'balanced' | 'high_efficiency'
    """
    is_hevc = codec_pref.lower() != "h264"
    encoder = caps.hevc_encoder if is_hevc else caps.h264_encoder
    sp = speed_preset.lower().strip()

    if "nvenc" in encoder:
        nv_preset = {"fast": "p3", "balanced": "p5", "high_efficiency": "p7"}.get(sp, "p5")
        args = [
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

    if "qsv" in encoder:
        qsv_preset = {"fast": "faster", "balanced": "medium", "high_efficiency": "slower"}.get(sp, "medium")
        args = [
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

    # CPU Software (libx265 / libx264)
    cpu_preset = {"fast": "fast", "balanced": "medium", "high_efficiency": "slow"}.get(sp, "medium")
    args = [
        "-c:v", encoder,
        "-preset", cpu_preset,
        "-crf", str(cq),
        "-pix_fmt", "yuv420p",
    ]
    if is_hevc:
        args.extend(["-tag:v", "hvc1", "-x265-params", "log-level=error"])
    return args
