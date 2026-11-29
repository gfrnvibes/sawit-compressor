"""
SawIt (Saw it) — PDF Document Compression Engine (PyMuPDF / fitz + Pillow)
Downsamples & re-compresses embedded raster images inside PDF pages while preserving
all vector graphics, selectable text, fonts, annotations, and bookmarks.
Also runs stream deflate and level-4 garbage collection.
"""
import io
from pathlib import Path
from typing import Any, Dict, Tuple

try:
    import pymupdf as fitz
except ImportError:
    import fitz
from PIL import Image


PDF_PRESETS = {
    "high": {"max_dim": 1800, "jpeg_quality": 82},      # ~150 DPI equivalent
    "balanced": {"max_dim": 1400, "jpeg_quality": 72},  # ~120 DPI equivalent
    "extreme": {"max_dim": 960, "jpeg_quality": 55},    # ~72 DPI equivalent
}


def verify_pdf_file(file_path: Path) -> bool:
    """Verify PDF integrity using PyMuPDF (must open and have >= 1 page)."""
    if not file_path.exists() or file_path.stat().st_size == 0:
        return False
    try:
        with fitz.open(file_path) as doc:
            return doc.page_count >= 1
    except Exception:
        return False


def compress_pdf(
    input_path: Path,
    output_path: Path,
    settings: Dict[str, Any],
) -> Tuple[bool, str]:
    """Compress embedded images and streams in a PDF file."""
    preset_key = str(settings.get("pdf_preset", "balanced")).lower()
    cfg = PDF_PRESETS.get(preset_key, PDF_PRESETS["balanced"])
    max_dim = cfg["max_dim"]
    jpeg_q = cfg["jpeg_quality"]

    try:
        doc = fitz.open(input_path)
        if doc.is_encrypted:
            doc.close()
            return False, "Encrypted/Password-protected PDF cannot be modified"

        processed_xrefs: set[int] = set()
        images_compressed = 0

        for page_index in range(doc.page_count):
            page = doc[page_index]
            img_list = page.get_images(full=True)
            for img_info in img_list:
                xref = img_info[0]
                if xref in processed_xrefs:
                    continue
                processed_xrefs.add(xref)

                try:
                    base_img = doc.extract_image(xref)
                    if not base_img or "image" not in base_img:
                        continue
                    raw_bytes: bytes = base_img["image"]
                    # Skip tiny icons < 12 KB
                    if len(raw_bytes) < 12 * 1024:
                        continue

                    with Image.open(io.BytesIO(raw_bytes)) as pil_img:
                        # Skip images with alpha mask/smask to avoid black backgrounds
                        if img_info[1] != 0 or pil_img.mode in ("RGBA", "LA", "P"):
                            continue
                        w, h = pil_img.size
                        if max(w, h) > max_dim:
                            scale = max_dim / float(max(w, h))
                            nw = max(64, int(w * scale))
                            nh = max(64, int(h * scale))
                            pil_img = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)

                        if pil_img.mode != "RGB":
                            pil_img = pil_img.convert("RGB")

                        buf = io.BytesIO()
                        pil_img.save(buf, format="JPEG", quality=jpeg_q, optimize=True)
                        new_bytes = buf.getvalue()

                        if len(new_bytes) < len(raw_bytes) * 0.92:
                            page.replace_image(xref, stream=new_bytes)
                            images_compressed += 1
                except Exception:
                    continue

        doc.save(
            str(output_path),
            garbage=4,
            deflate=True,
            deflate_images=True,
            deflate_fonts=True,
            clean=True,
        )
        doc.close()

        if verify_pdf_file(output_path):
            return True, f"PDF {preset_key.title()} ({images_compressed} images optimized)"
        return False, "Output PDF verification failed"
    except Exception as exc:
        return False, str(exc)
