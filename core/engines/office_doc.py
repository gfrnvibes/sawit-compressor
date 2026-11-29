"""
SawIt (Saw it) — Office Document Engine (.DOCX, .PPTX, .XLSX)
Opens the internal OpenXML ZIP archive, locates embedded media inside
word/media/, ppt/media/, or xl/media/, compresses images in-memory
using the exact same entry filename & format so XML relationships remain 100% intact,
and writes a maximally deflated Office document.
"""
import io
import zipfile
from pathlib import Path
from typing import Any, Dict, Tuple

from PIL import Image


MEDIA_PREFIXES = ("word/media/", "ppt/media/", "xl/media/")
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}


def verify_office_file(file_path: Path) -> bool:
    """Verify that the Office OpenXML file is a valid ZIP containing [Content_Types].xml."""
    if not file_path.exists() or file_path.stat().st_size == 0:
        return False
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            if "[Content_Types].xml" not in zf.namelist():
                return False
            return zf.testzip() is None
    except Exception:
        return False


def _compress_embedded_image(
    raw_bytes: bytes,
    ext: str,
    quality: int,
    max_dim: int,
) -> bytes:
    """Compress an embedded image in-memory while keeping its exact format."""
    if len(raw_bytes) < 15 * 1024:
        return raw_bytes

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            w, h = img.size
            if max(w, h) > max_dim:
                scale = max_dim / float(max(w, h))
                nw = max(64, int(w * scale))
                nh = max(64, int(h * scale))
                img = img.resize((nw, nh), Image.Resampling.LANCZOS)

            buf = io.BytesIO()
            if ext in (".jpg", ".jpeg"):
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.save(buf, format="JPEG", quality=quality, optimize=True)
            elif ext == ".png":
                colors = max(48, min(256, int(256 * (quality / 100.0))))
                if img.mode not in ("RGBA", "RGB", "P"):
                    img = img.convert("RGBA")
                q_img = img.quantize(colors=colors, method=Image.Quantize.FASTOCTREE)
                q_img.save(buf, format="PNG", optimize=True)
            elif ext == ".webp":
                img.save(buf, format="WEBP", quality=quality)
            else:
                return raw_bytes

            new_bytes = buf.getvalue()
            if len(new_bytes) < len(raw_bytes):
                return new_bytes
    except Exception:
        pass
    return raw_bytes


def compress_office_doc(
    input_path: Path,
    output_path: Path,
    settings: Dict[str, Any],
) -> Tuple[bool, str]:
    """Compress embedded media inside .DOCX, .PPTX, .XLSX archives."""
    quality = int(settings.get("office_image_quality", 78))
    max_dim = int(settings.get("office_max_image_dim", 1920))
    optimized_count = 0

    try:
        with zipfile.ZipFile(input_path, "r") as zin:
            with zipfile.ZipFile(
                output_path,
                "w",
                compression=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            ) as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    lower_name = item.filename.lower()
                    ext = Path(lower_name).suffix

                    if lower_name.startswith(MEDIA_PREFIXES) and ext in IMAGE_EXTS:
                        new_data = _compress_embedded_image(data, ext, quality, max_dim)
                        if len(new_data) < len(data):
                            optimized_count += 1
                            data = new_data

                    zout.writestr(item, data)

        if verify_office_file(output_path):
            return True, f"Office Media Optimized ({optimized_count} images)"
        return False, "Output Office document verification failed"
    except Exception as exc:
        return False, str(exc)
