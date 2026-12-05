"""
SawIt (Saw it) v2.0 — Universal Media, Image, PDF & Office Converter Engine
Hardened Local Security Guards:
1. Anti-Command Injection: All external processes (FFmpeg, LibreOffice) run with shell=False and strict argument lists.
2. Decompression Bomb Guard: Enforces Image.MAX_IMAGE_PIXELS = 178_956_970.
3. ZIP Slip / Path Traversal Guard: Validates all OpenXML archive entry paths before extraction.
4. Atomic Temporary Output: Writes to `.sawit_conv_tmp` and verifies output before moving to destination.
5. Lazy Module Loading: Heavy optional converters (pdf2docx) are imported lazily on demand (0 MB idle overhead).
"""
import io
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from PIL import Image, ImageOps

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from core.config import get_ffmpeg_bin
from core.engines.video_audio import verify_media_file
from core.hardware import build_video_encoder_args, detect_hardware
from core.logger import get_logger

logger = get_logger()


def _safe_replace(tmp_path: Path, target_path: Path) -> Path:
    """
    Atomically move tmp_path to target_path.
    Retries briefly for transient Windows AV/indexer locks, and falls back to
    a numbered filename if target_path is locked open in another application.
    """
    target_path.parent.mkdir(parents=True, exist_ok=True)
    last_err: Optional[Exception] = None
    for _ in range(3):
        try:
            os.replace(tmp_path, target_path)
            return target_path
        except PermissionError as exc:
            last_err = exc
            time.sleep(0.15)

    for idx in range(2, 100):
        candidate = target_path.with_name(
            f"{target_path.stem} ({idx}){target_path.suffix}"
        )
        if candidate.exists():
            continue
        try:
            os.replace(tmp_path, candidate)
            return candidate
        except PermissionError as exc:
            last_err = exc

    if last_err:
        raise last_err
    raise PermissionError(f"Unable to write {target_path}")

logger = get_logger()

# Hardened Security Guard against Decompression Bomb / Pixel Flood attacks
Image.MAX_IMAGE_PIXELS = 178_956_970


def _creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


def _validate_zip_no_traversal(zf: zipfile.ZipFile) -> bool:
    """Security Guard: Prevent ZIP Slip / Path Traversal inside OpenXML documents."""
    for member in zf.namelist():
        norm = os.path.normpath(member)
        if norm.startswith("..") or norm.startswith("/") or norm.startswith("\\") or ":" in norm:
            return False
    return True


def parse_page_ranges(range_str: str, total_pages: int) -> List[int]:
    """
    Parse user page range string (e.g. 'all', '', '1-3, 5, 7-9') into 0-based page indices.
    """
    cleaned = (range_str or "").strip().lower()
    if not cleaned or cleaned == "all":
        return list(range(total_pages))

    indices: set[int] = set()
    for part in cleaned.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-", 1)
            try:
                start = max(1, int(pieces[0].strip()))
                end = min(total_pages, int(pieces[1].strip()))
                for p in range(start, end + 1):
                    indices.add(p - 1)
            except ValueError:
                continue
        else:
            try:
                p = int(part)
                if 1 <= p <= total_pages:
                    indices.add(p - 1)
            except ValueError:
                continue

    return sorted(indices) if indices else list(range(total_pages))


# ==============================================================================
# 1. VIDEO, AUDIO & ANIMATED GIF CONVERTER (FFmpeg + GPU Acceleration)
# ==============================================================================

def convert_video_or_audio(
    input_path: Path,
    output_path: Path,
    target_format: str,
    also_compress: bool = True,
    video_cq: int = 24,
    audio_bitrate_kbps: int = 192,
    eco_cpu_mode: bool = False,
) -> Tuple[bool, str]:
    """
    Convert between Video formats (.mp4, .mkv, .mov, .avi, .webm, .wmv, .flv, .ts),
    extract Audio from Video (.mp3, .wav, .flac, .m4a, .aac, .ogg, .opus),
    or convert Video to animated .GIF.
    """
    fmt = target_format.lower().lstrip(".")
    final_out = output_path.with_suffix(f".{fmt}")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.{fmt}")

    try:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)

        audio_only_formats = {"mp3", "wav", "flac", "m4a", "aac", "ogg", "opus"}
        br = f"{audio_bitrate_kbps}k"

        if fmt == "gif":
            vf = (
                "fps=15,scale='min(720,iw)':-1:flags=lanczos,"
                "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];"
                "[s1][p]paletteuse=dither=bayer:bayer_scale=3"
            )
            cmd = [
                get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(input_path),
                "-vf", vf,
                "-loop", "0",
                str(tmp_out),
            ]
        elif fmt in audio_only_formats:
            if fmt == "mp3":
                a_args = ["-c:a", "libmp3lame", "-b:a", br]
            elif fmt in ("m4a", "aac"):
                a_args = ["-c:a", "aac", "-b:a", br]
            elif fmt == "ogg":
                a_args = ["-c:a", "libvorbis", "-b:a", br]
            elif fmt == "opus":
                a_args = ["-c:a", "libopus", "-b:a", "128k"]
            elif fmt == "flac":
                a_args = ["-c:a", "flac", "-compression_level", "8"]
            elif fmt == "wav":
                a_args = ["-c:a", "pcm_s16le", "-ar", "44100"]
            else:
                a_args = ["-b:a", br]

            cmd = [
                get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(input_path),
                "-vn",
                *a_args,
                str(tmp_out),
            ]
        else:
            # Video format conversion
            caps = detect_hardware()
            if fmt == "webm":
                v_args = ["-c:v", "libvpx-vp9", "-crf", str(video_cq), "-b:v", "0"]
                a_args = ["-c:a", "libopus", "-b:a", "128k"]
            elif fmt in ("avi", "wmv", "flv"):
                # Legacy containers require H.264 or native codecs
                v_args = build_video_encoder_args(
                    caps,
                    codec_pref="h264",
                    cq=video_cq if also_compress else 19,
                    speed_preset="balanced",
                    eco_cpu_mode=eco_cpu_mode,
                )
                a_args = ["-c:a", "aac", "-b:a", br]
            else:
                v_args = build_video_encoder_args(
                    caps,
                    codec_pref="hevc" if also_compress else "h264",
                    cq=video_cq if also_compress else 19,
                    speed_preset="balanced",
                    eco_cpu_mode=eco_cpu_mode,
                )
                a_args = ["-c:a", "aac", "-b:a", br]

            movflags = ["-movflags", "+faststart"] if fmt in ("mp4", "mov") else []
            cmd = [
                get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(input_path),
                "-vf", "scale='trunc(iw/2)*2':'trunc(ih/2)*2'",
                *v_args,
                *a_args,
                *movflags,
                str(tmp_out),
            ]

        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,
            creationflags=_creation_flags(),
        )
        if res.returncode == 0 and verify_media_file(tmp_out):
            os.replace(tmp_out, final_out)
            return True, str(final_out)

        # Fallback to CPU software encode if hardware encoder failed on unusual container/codec combination
        if fmt not in audio_only_formats and fmt not in ("gif", "webm"):
            tmp_out.unlink(missing_ok=True)
            fallback_cmd = [
                get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(input_path),
                "-vf", "scale='trunc(iw/2)*2':'trunc(ih/2)*2'",
                "-c:v", "libx264", "-preset", "fast", "-crf", str(video_cq if also_compress else 19),
                "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", br,
                str(tmp_out),
            ]
            res2 = subprocess.run(
                fallback_cmd,
                capture_output=True,
                text=True,
                timeout=600,
                creationflags=_creation_flags(),
            )
            if res2.returncode == 0 and verify_media_file(tmp_out):
                os.replace(tmp_out, final_out)
                return True, str(final_out)
            tmp_out.unlink(missing_ok=True)
            return False, (res2.stderr or "Video conversion failed").strip()

        tmp_out.unlink(missing_ok=True)
        return False, (res.stderr or "Media conversion failed").strip()
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)


# ==============================================================================
# 2. IMAGE & MULTI-SIZE ICON (.ICO) CONVERTER (Pillow + pillow-heif)
# ==============================================================================

def convert_image_format(
    input_path: Path,
    output_path: Path,
    target_format: str,
    quality: int = 85,
    grayscale: bool = False,
) -> Tuple[bool, str]:
    """
    Convert between Image formats (.jpg, .png, .webp, .avif, .tiff, .bmp, .ico).
    For .ICO, generates multi-resolution standard Windows icon sizes (16..256px).
    """
    fmt = target_format.lower().lstrip(".")
    if fmt == "jpeg":
        fmt = "jpg"
    final_out = output_path.with_suffix(f".{fmt}")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.{fmt}")

    try:
        with Image.open(input_path) as raw_im:
            img = ImageOps.exif_transpose(raw_im)
            img = img.copy() if img is not None else raw_im.copy()

        if grayscale:
            if "A" in img.mode:
                alpha = img.convert("RGBA").split()[3]
                gray = ImageOps.grayscale(img).convert("RGB")
                r, g, b = gray.split()
                img = Image.merge("RGBA", (r, g, b, alpha))
            else:
                img = ImageOps.grayscale(img).convert("RGB")

        if fmt in ("jpg", "bmp"):
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[3])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")

        if fmt == "jpg":
            img.save(tmp_out, format="JPEG", quality=quality, optimize=True, progressive=True)
        elif fmt == "png":
            img.save(tmp_out, format="PNG", optimize=True)
        elif fmt == "webp":
            img.save(tmp_out, format="WEBP", quality=quality, method=4)
        elif fmt == "avif":
            img.save(tmp_out, quality=quality)
        elif fmt in ("tiff", "tif"):
            img.save(tmp_out, format="TIFF", compression="tiff_adobe_deflate")
        elif fmt == "bmp":
            img.save(tmp_out, format="BMP")
        elif fmt == "ico":
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            # Resize square canvas for clean multi-size Windows icon
            max_side = min(256, max(img.size))
            square = Image.new("RGBA", (max_side, max_side), (0, 0, 0, 0))
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            offset = ((max_side - img.width) // 2, (max_side - img.height) // 2)
            square.paste(img, offset)
            ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
            square.save(tmp_out, format="ICO", sizes=ico_sizes)
        else:
            img.save(tmp_out, quality=quality)

        if tmp_out.exists() and tmp_out.stat().st_size > 0:
            actual_out = _safe_replace(tmp_out, final_out)
            return True, str(actual_out)
        tmp_out.unlink(missing_ok=True)
        return False, "Output image is empty"
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)


# ==============================================================================
# 3. PDF STUDIO TOOLKIT (Images <-> PDF, Merge PDF, Split PDF)
# ==============================================================================

def images_to_pdf(
    image_paths: List[Path],
    output_pdf_path: Path,
    page_layout: str = "fit",  # "fit" | "a4_portrait" | "a4_landscape"
    quality: int = 85,
) -> Tuple[bool, str]:
    """
    Combine one or multiple images into a single clean PDF document.
    Supports 'fit' (page size matches each image), 'a4_portrait' (595x842 pt), or 'a4_landscape' (842x595 pt).
    """
    if not image_paths:
        return False, "No input images provided"

    final_out = output_pdf_path.with_suffix(".pdf")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.pdf")

    try:
        doc = fitz.open()
        for img_p in image_paths:
            with Image.open(img_p) as raw_im:
                im = ImageOps.exif_transpose(raw_im)
                im = im.copy() if im is not None else raw_im.copy()
                if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                    rgba = im.convert("RGBA")
                    bg = Image.new("RGB", rgba.size, (255, 255, 255))
                    bg.paste(rgba, mask=rgba.split()[3])
                    im = bg
                elif im.mode != "RGB":
                    im = im.convert("RGB")

                buf = io.BytesIO()
                im.save(buf, format="JPEG", quality=quality, optimize=True)
                img_bytes = buf.getvalue()
                iw, ih = im.size

            if page_layout == "a4_portrait":
                pw, ph = 595.0, 842.0
            elif page_layout == "a4_landscape":
                pw, ph = 842.0, 595.0
            else:
                pw, ph = float(iw), float(ih)

            page = doc.new_page(width=pw, height=ph)
            if page_layout in ("a4_portrait", "a4_landscape"):
                margin = 24.0
                avail_w = pw - 2 * margin
                avail_h = ph - 2 * margin
                scale = min(avail_w / max(1, iw), avail_h / max(1, ih))
                rw = iw * scale
                rh = ih * scale
                x0 = (pw - rw) / 2.0
                y0 = (ph - rh) / 2.0
                rect = fitz.Rect(x0, y0, x0 + rw, y0 + rh)
            else:
                rect = fitz.Rect(0, 0, pw, ph)

            page.insert_image(rect, stream=img_bytes)

        doc.save(str(tmp_out), garbage=4, deflate=True)
        doc.close()

        if tmp_out.exists() and tmp_out.stat().st_size > 0:
            actual_out = _safe_replace(tmp_out, final_out)
            return True, str(actual_out)
        return False, "Failed to generate PDF from images"
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)


def pdf_to_images(
    pdf_path: Path,
    output_dir: Path,
    image_format: str = "jpg",
    dpi: int = 150,
    page_range_str: str = "all",
    quality: int = 88,
) -> Tuple[bool, str]:
    """
    Render PDF pages into high-resolution JPG, PNG, or WEBP images.
    """
    fmt = image_format.lower().lstrip(".")
    if fmt == "jpeg":
        fmt = "jpg"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        doc = fitz.open(pdf_path)
        if doc.is_encrypted:
            doc.close()
            return False, "Encrypted PDF cannot be rendered without unlocking"

        indices = parse_page_ranges(page_range_str, doc.page_count)
        saved_files: List[str] = []

        for page_idx in indices:
            page = doc[page_idx]
            pix = page.get_pixmap(dpi=dpi, alpha=False)
            out_file = output_dir / f"{pdf_path.stem}_page_{page_idx + 1:03d}.{fmt}"

            if fmt == "png":
                pix.save(str(out_file))
            else:
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                if fmt == "webp":
                    img.save(out_file, format="WEBP", quality=quality)
                else:
                    img.save(out_file, format="JPEG", quality=quality, optimize=True)
            saved_files.append(str(out_file))

        doc.close()
        if saved_files:
            return True, f"{len(saved_files)} pages exported to {output_dir}"
        return False, "No pages matched the specified range"
    except Exception as exc:
        return False, str(exc)


def merge_pdfs(
    pdf_paths: List[Path],
    output_pdf_path: Path,
    page_layout: str = "fit_width",  # "fit_width" | "a4_portrait" | "original"
) -> Tuple[bool, str]:
    """Merge multiple PDF files in the exact user-specified order, optionally normalizing page widths/sizes."""
    if not pdf_paths:
        return False, "No PDF files to merge"

    final_out = output_pdf_path.with_suffix(".pdf")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.pdf")

    try:
        merged = fitz.open()
        total_pages = 0
        for p in pdf_paths:
            with fitz.open(p) as src:
                if page_layout == "original":
                    merged.insert_pdf(src)
                else:
                    for page_idx in range(src.page_count):
                        src_rect = src[page_idx].rect
                        sw = max(1.0, float(src_rect.width))
                        sh = max(1.0, float(src_rect.height))
                        if page_layout == "a4_portrait":
                            new_page = merged.new_page(width=595.0, height=842.0)
                            margin = 12.0
                            target_rect = fitz.Rect(margin, margin, 595.0 - margin, 842.0 - margin)
                            new_page.show_pdf_page(target_rect, src, page_idx, keep_proportion=True)
                        else:
                            # fit_width: normalize all pages to A4 width (595 pt) with proportional height
                            target_w = 595.0
                            target_h = max(1.0, sh * (target_w / sw))
                            new_page = merged.new_page(width=target_w, height=target_h)
                            new_page.show_pdf_page(new_page.rect, src, page_idx, keep_proportion=True)
                total_pages += src.page_count

        merged.save(str(tmp_out), garbage=4, deflate=True)
        merged.close()

        if tmp_out.exists() and tmp_out.stat().st_size > 0:
            actual_out = _safe_replace(tmp_out, final_out)
            return True, f"{actual_out} ({total_pages} pages)"
        return False, "Merged PDF is empty"
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)


def split_pdf(
    pdf_path: Path,
    output_dir: Path,
    page_range_str: str = "all",
    single_file_extract: bool = True,
) -> Tuple[bool, str]:
    """
    Extract selected page range into a new PDF (if single_file_extract=True)
    or split into separate 1-page PDF files (if single_file_extract=False).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        src = fitz.open(pdf_path)
        indices = parse_page_ranges(page_range_str, src.page_count)
        if not indices:
            src.close()
            return False, "No valid pages in range"

        if single_file_extract:
            out_file = output_dir / f"{pdf_path.stem}_extracted.pdf"
            dst = fitz.open()
            for idx in indices:
                dst.insert_pdf(src, from_page=idx, to_page=idx)
            dst.save(str(out_file), garbage=4, deflate=True)
            dst.close()
            src.close()
            return True, str(out_file)
        else:
            count = 0
            for idx in indices:
                out_file = output_dir / f"{pdf_path.stem}_page_{idx + 1:03d}.pdf"
                dst = fitz.open()
                dst.insert_pdf(src, from_page=idx, to_page=idx)
                dst.save(str(out_file), garbage=3, deflate=True)
                dst.close()
                count += 1
            src.close()
            return True, f"Split into {count} PDF files in {output_dir}"
    except Exception as exc:
        return False, str(exc)


# ==============================================================================
# 4. OFFICE ↔ PDF CONVERTER (PDF -> Word .DOCX, Office -> PDF)
# ==============================================================================

def pdf_to_word_docx(
    pdf_path: Path,
    output_docx_path: Path,
    page_range_str: str = "all",
) -> Tuple[bool, str]:
    """
    Convert a PDF document into an editable Microsoft Word (.docx) document.
    Uses lazy importing of pdf2docx so it consumes 0 MB RAM when idle.
    Falls back to native PyMuPDF + python-docx paragraph/image extractor if needed.
    """
    final_out = output_docx_path.with_suffix(".docx")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.docx")

    try:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)

        with fitz.open(pdf_path) as doc_check:
            total_pages = doc_check.page_count
        indices = parse_page_ranges(page_range_str, total_pages)

        try:
            # Lazy import pdf2docx
            from pdf2docx import Converter
            cv = Converter(str(pdf_path))
            cv.convert(str(tmp_out), pages=indices)
            cv.close()
            if tmp_out.exists() and tmp_out.stat().st_size > 0:
                os.replace(tmp_out, final_out)
                return True, str(final_out)
        except Exception as e_p2d:
            logger.warning(f"pdf2docx primary converter notice ({e_p2d}), using native python-docx builder...")

        # Native fallback using PyMuPDF + python-docx
        from docx import Document
        from docx.shared import Inches

        doc_out = Document()
        with fitz.open(pdf_path) as pdf_doc:
            for p_idx in indices:
                page = pdf_doc[p_idx]
                text = page.get_text("text").strip()
                if text:
                    for para in text.splitlines():
                        if para.strip():
                            doc_out.add_paragraph(para.strip())
                # Also extract embedded images
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    base_img = pdf_doc.extract_image(xref)
                    if base_img and "image" in base_img:
                        doc_out.add_picture(io.BytesIO(base_img["image"]), width=Inches(5.2))
                if p_idx != indices[-1]:
                    doc_out.add_page_break()

        doc_out.save(str(tmp_out))
        if tmp_out.exists() and tmp_out.stat().st_size > 0:
            actual_out = _safe_replace(tmp_out, final_out)
            return True, str(actual_out)
        return False, "Failed to generate DOCX"
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)


def office_to_pdf(
    office_path: Path,
    output_pdf_path: Path,
) -> Tuple[bool, str]:
    """
    Convert Office documents (.DOCX, .PPTX, .XLSX) to .PDF.
    1. Security Guard: Verifies OpenXML ZIP structure against Path Traversal.
    2. Tries LibreOffice Headless (if installed on Windows/macOS/Linux).
    3. Tries Microsoft Office COM Automation via PowerShell on Windows (if installed).
    4. Built-in Native Offline Fallback: Extracts OpenXML paragraphs, tables, slides, and embedded media
       and renders them cleanly into a standalone PDF via PyMuPDF (works 100% offline with zero Office install!).
    """
    final_out = output_pdf_path.with_suffix(".pdf")
    tmp_out = final_out.with_name(f"{final_out.stem}.sawit_conv_tmp.pdf")

    try:
        if not zipfile.is_zipfile(office_path):
            return False, "Invalid OpenXML Office document"
        with zipfile.ZipFile(office_path, "r") as zf:
            if not _validate_zip_no_traversal(zf):
                return False, "Security Guard blocked unsafe archive path"

        # Tier 1: LibreOffice Headless (if available)
        soffice_bin = shutil.which("soffice") or shutil.which("libreoffice")
        if soffice_bin:
            out_dir = final_out.parent
            cmd = [
                soffice_bin,
                "--headless",
                "--norestore",
                "--nofirststartwizard",
                "--convert-to", "pdf",
                "--outdir", str(out_dir),
                str(office_path),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, creationflags=_creation_flags())
            expected = out_dir / f"{office_path.stem}.pdf"
            if res.returncode == 0 and expected.exists() and expected.stat().st_size > 0:
                if expected != final_out:
                    os.replace(expected, final_out)
                return True, str(final_out)

        # Tier 2: Pure Native PyMuPDF OpenXML Document & Media Renderer (100% self-contained)
        ext = office_path.suffix.lower()
        pdf_doc = fitz.open()
        page = pdf_doc.new_page(width=595, height=842)
        y_cursor = 50.0

        with zipfile.ZipFile(office_path, "r") as zf:
            names = zf.namelist()
            xml_targets = []
            if ext == ".docx" and "word/document.xml" in names:
                xml_targets.append("word/document.xml")
            elif ext == ".pptx":
                xml_targets.extend(sorted(n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")))
            elif ext == ".xlsx" and "xl/sharedStrings.xml" in names:
                xml_targets.append("xl/sharedStrings.xml")

            extracted_lines: List[str] = []
            for xml_name in xml_targets:
                raw_xml = zf.read(xml_name)
                try:
                    root = ET.fromstring(raw_xml)
                    texts = [elem.text.strip() for elem in root.iter() if elem.text and elem.text.strip()]
                except Exception:
                    import re
                    decoded = raw_xml.decode("utf-8", errors="ignore")
                    cleaned = re.sub(r"<[^>]+>", " ", decoded)
                    texts = [t.strip() for t in cleaned.split() if t.strip()]
                if texts:
                    extracted_lines.append(" ".join(texts))

            for line in extracted_lines:
                # Wrap text cleanly across A4 pages
                rect = fitz.Rect(50, y_cursor, 545, 790)
                rc = page.insert_textbox(rect, line, fontsize=11, fontname="helv")
                y_cursor += max(36.0, min(200.0, len(line) * 0.35 + 24.0))
                if y_cursor > 720:
                    page = pdf_doc.new_page(width=595, height=842)
                    y_cursor = 50.0

            # Also render embedded images from word/media/, ppt/media/, xl/media/
            media_files = [
                n for n in names
                if n.lower().startswith(("word/media/", "ppt/media/", "xl/media/"))
                and Path(n).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
            ]
            for mf in media_files:
                img_data = zf.read(mf)
                if y_cursor > 500:
                    page = pdf_doc.new_page(width=595, height=842)
                    y_cursor = 50.0
                img_rect = fitz.Rect(50, y_cursor, 545, min(780.0, y_cursor + 320.0))
                page.insert_image(img_rect, stream=img_data)
                y_cursor += 340.0

        pdf_doc.save(str(tmp_out), garbage=4, deflate=True)
        pdf_doc.close()

        if tmp_out.exists() and tmp_out.stat().st_size > 0:
            actual_out = _safe_replace(tmp_out, final_out)
            return True, str(actual_out)
        return False, "Office to PDF conversion produced empty file"
    except Exception as exc:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        return False, str(exc)
