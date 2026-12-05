"""
SawIt Studio v2.0 — Local FastAPI + PyWebView Desktop Backend Bridge
Connects the Next.js ArtCraft Studio Frontend to SawIt's 100% local Python Core Engine.
Provides:
- State, i18n (6 languages), Hardware Acceleration Badge, & Lifetime Space Saved API
- Native OS File & Folder Dialogs (via PyWebView / Tkinter fallback) & Drag-Drop File Upload Staging
- Batch Compression Queue management (Add, Remove Selected, Reset, Compress Selected Only, Pause/Resume/Cancel)
- Instant On-Demand File Preview API (Photo, FFmpeg Video Keyframe + Metadata, PyMuPDF Page 1)
- Universal Converter & PDF Toolkit Studio API (Video/Audio/GIF, Image/ICO, PDF Merge/Split/Img<->PDF, Office<->PDF)
- Static serving of the compiled Next.js frontend (web/out/) for standalone SawIt.exe execution
"""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel

from core.config import (
    APP_NAME,
    APP_TITLE,
    APP_VERSION,
    BASE_DIR,
    PARTNER_RECOMMENDATIONS,
    ConfigManager,
    format_bytes,
    get_ffmpeg_bin,
    get_ffprobe_bin,
    get_support_info,
)
from core.database import DatabaseManager
from core.engines.converter import (
    convert_image_format,
    convert_video_or_audio,
    images_to_pdf,
    merge_pdfs,
    office_to_pdf,
    pdf_to_images,
    pdf_to_word_docx,
    split_pdf,
)
from core.hardware import detect_hardware
from core.i18n import OVERWRITE_KEYWORDS, SUPPORTED_LANGUAGES, TRANSLATIONS, I18nManager
from core.logger import get_logger, register_log_listener
from core.profiles import PROFILES, apply_profile_to_settings
from core.updater import check_for_updates, updater_manager
from core.worker import BatchSummary, BatchWorker, scan_inputs_to_queue

logger = get_logger()


def _creation_flags() -> int:
    if sys.platform == "win32":
        return subprocess.CREATE_NO_WINDOW
    return 0


class SawItBackendState:
    """Singleton state holder for the running desktop session."""

    def __init__(self) -> None:
        self.config = ConfigManager()
        self.i18n = I18nManager(initial_lang=self.config.get("language", "auto"))
        self.db = DatabaseManager()
        self.db.clear_queue()
        self.caps = detect_hardware()

        self.worker: Optional[BatchWorker] = None
        self.is_running: bool = False
        self.is_paused: bool = False
        self.progress_current: int = 0
        self.progress_total: int = 0
        self.batch_start_time: Optional[float] = None
        self.last_summary: Optional[Dict[str, Any]] = None
        self.session_saved_bytes: int = 0
        self.session_saved_pct: float = 0.0
        self.logs: List[str] = []
        self.webview_window: Any = None
        self.staging_dir = Path(tempfile.gettempdir()) / "SawIt_Staging"
        self.staging_dir.mkdir(parents=True, exist_ok=True)

        register_log_listener(self._on_log)

    def _on_log(self, line: str) -> None:
        self.logs.append(line)
        if len(self.logs) > 400:
            self.logs = self.logs[-400:]


state = SawItBackendState()

app = FastAPI(title=APP_TITLE, version=APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# PYDANTIC REQUEST SCHEMAS
# ==============================================================================

class SettingsUpdateReq(BaseModel):
    updates: Dict[str, Any]
    profile: Optional[str] = None
    language: Optional[str] = None


class PathsReq(BaseModel):
    paths: List[str]


class QueueActionReq(BaseModel):
    action: str  # "remove_selected" | "reset_pending" | "clear_all"
    ids: Optional[List[int]] = None


class QueueReorderReq(BaseModel):
    ordered_ids: List[int]


class BatchStartReq(BaseModel):
    only_ids: Optional[List[int]] = None
    overwrite_keyword: Optional[str] = None


class BatchControlReq(BaseModel):
    action: str  # "pause" | "resume" | "cancel"


class ExplorerReq(BaseModel):
    path: str
    select_file: bool = True
    play_file: bool = False


class DialogReq(BaseModel):
    mode: str  # "files" | "folder" | "output_dir"
    enqueue_to_compressor: bool = True
    allowed_exts: Optional[List[str]] = None


class ConverterRunReq(BaseModel):
    studio_mode: str       # "video_audio" | "image_icon" | "pdf_toolkit" | "office_pdf"
    target_code: str       # e.g. "mp4", "mkv", "mp3", "webp", "ico", "merge_pdf", "pdf_to_docx", etc.
    file_paths: List[str]
    also_compress: bool = True
    page_range: str = "all"
    dpi_layout: str = "fit_150"
    merge_page_layout: str = "fit_width"
    merged_filename: str = "SawIt_Merged_Output.pdf"


# ==============================================================================
# NATIVE OS FILE / FOLDER DIALOG HELPER
# ==============================================================================

# Strict per-target allowed input extensions for Converter Studio (anti-ambiguity)
_VIDEO_INPUT_EXTS = {
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv", ".flv", ".ts", ".mts", ".m2ts", ".3gp",
}
_AUDIO_INPUT_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus"}
_IMAGE_INPUT_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif", ".bmp", ".tiff", ".tif", ".gif",
}
_OFFICE_INPUT_EXTS = {".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls", ".odt", ".ods", ".odp"}

STUDIO_TARGET_EXTENSIONS: Dict[str, set[str]] = {
    # Video & Audio Converter
    "mp4": _VIDEO_INPUT_EXTS,
    "mkv": _VIDEO_INPUT_EXTS,
    "mov": _VIDEO_INPUT_EXTS,
    "webm": _VIDEO_INPUT_EXTS,
    "avi": _VIDEO_INPUT_EXTS,
    "gif": _VIDEO_INPUT_EXTS,
    "mp3": _VIDEO_INPUT_EXTS | _AUDIO_INPUT_EXTS,
    "wav": _VIDEO_INPUT_EXTS | _AUDIO_INPUT_EXTS,
    "flac": _VIDEO_INPUT_EXTS | _AUDIO_INPUT_EXTS,
    "m4a": _VIDEO_INPUT_EXTS | _AUDIO_INPUT_EXTS,
    "ogg": _VIDEO_INPUT_EXTS | _AUDIO_INPUT_EXTS,
    # Image & Icon Converter
    "webp": _IMAGE_INPUT_EXTS,
    "jpg": _IMAGE_INPUT_EXTS,
    "png": _IMAGE_INPUT_EXTS,
    "avif": _IMAGE_INPUT_EXTS,
    "tiff": _IMAGE_INPUT_EXTS,
    "bmp": _IMAGE_INPUT_EXTS,
    "ico": _IMAGE_INPUT_EXTS,
    # PDF Toolkit
    "merge_pdf": {".pdf"},
    "images_to_single_pdf": _IMAGE_INPUT_EXTS - {".gif"},
    "images_to_separate_pdfs": _IMAGE_INPUT_EXTS - {".gif"},
    "pdf_to_jpg": {".pdf"},
    "pdf_to_png": {".pdf"},
    "split_extract": {".pdf"},
    "split_all": {".pdf"},
    # Office <-> PDF
    "pdf_to_docx": {".pdf"},
    "office_to_pdf": _OFFICE_INPUT_EXTS,
}


def _normalize_exts(exts: Optional[List[str]]) -> Optional[set[str]]:
    if not exts:
        return None
    return {
        e.lower() if e.startswith(".") else f".{e.lower()}"
        for e in exts
        if e and e.strip()
    }


def _open_native_dialog(
    mode: str, allowed_exts: Optional[List[str]] = None
) -> List[str]:
    """Open native Windows/macOS/Linux file or folder dialog via PyWebView or Tkinter fallback."""
    norm_exts = _normalize_exts(allowed_exts)
    if state.webview_window is not None:
        try:
            import webview
            if mode == "files":
                kwargs: Dict[str, Any] = {"allow_multiple": True}
                if norm_exts:
                    pat = ";".join(f"*{ext}" for ext in sorted(norm_exts))
                    kwargs["file_types"] = (f"Supported Files ({pat})", "All Files (*.*)")
                res = state.webview_window.create_file_dialog(
                    webview.OPEN_DIALOG, **kwargs
                )
                return list(res) if res else []
            else:
                res = state.webview_window.create_file_dialog(
                    webview.FOLDER_DIALOG, allow_multiple=False
                )
                return list(res) if res else []
        except Exception:
            pass

    # Fallback to Tkinter root hidden dialog (works even when opened in external browser)
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        if mode == "files":
            ftypes = [("All Files", "*.*")]
            if norm_exts:
                pat = " ".join(f"*{ext}" for ext in sorted(norm_exts))
                ftypes = [("Supported Files", pat), ("All Files", "*.*")]
            selected = filedialog.askopenfilenames(
                title=f"{APP_NAME} — Select Files", filetypes=ftypes
            )
            root.destroy()
            return list(selected) if selected else []
        else:
            folder = filedialog.askdirectory(title=f"{APP_NAME} — Select Folder")
            root.destroy()
            return [folder] if folder else []
    except Exception as exc:
        logger.warning(f"Native dialog fallback error: {exc}")
        return []


# ==============================================================================
# REST API ENDPOINTS
# ==============================================================================

@app.get("/api/state")
def get_app_state() -> Dict[str, Any]:
    lang = state.i18n.current_lang
    l_stats = state.db.get_lifetime_stats()
    q_items = state.db.get_all_queue_items()
    for it in q_items:
        it["orig_size_fmt"] = format_bytes(it.get("orig_size", 0))
        new_sz = int(it.get("new_size", 0))
        saved_sz = int(it.get("saved_bytes", 0))
        orig_sz = int(it.get("orig_size", 0))
        it["new_size_fmt"] = format_bytes(new_sz) if new_sz > 0 else "—"
        if saved_sz > 0 and orig_sz > 0:
            pct = (saved_sz / orig_sz) * 100.0
            it["saved_fmt"] = f"{format_bytes(saved_sz)} (-{pct:.1f}%)"
            it["saved_pct"] = round(pct, 1)
        else:
            it["saved_fmt"] = "—"
            it["saved_pct"] = 0.0

    total_saved = l_stats.get("lifetime_bytes_saved", 0)
    return {
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "language": lang,
        "supported_languages": SUPPORTED_LANGUAGES,
        "overwrite_keyword": OVERWRITE_KEYWORDS.get(lang, "OVERWRITE"),
        "translations": TRANSLATIONS.get(lang, TRANSLATIONS["en"]),
        "hardware": {
            "vendor": state.caps.vendor,
            "gpu_name": state.caps.gpu_name,
            "hevc_encoder": state.caps.hevc_encoder,
            "h264_encoder": state.caps.h264_encoder,
            "badge_text": state.caps.badge_text,
        },
        "settings": state.config.data,
        "profiles": list(PROFILES.keys()),
        "lifetime_stats": {
            **l_stats,
            "lifetime_saved_fmt": format_bytes(total_saved),
            "video_saved_fmt": format_bytes(l_stats.get("video_saved_bytes", 0)),
            "photo_saved_fmt": format_bytes(l_stats.get("photo_saved_bytes", 0)),
            "pdf_saved_fmt": format_bytes(l_stats.get("pdf_saved_bytes", 0)),
            "office_saved_fmt": format_bytes(l_stats.get("office_saved_bytes", 0)),
            "audio_gif_saved_fmt": format_bytes(l_stats.get("audio_gif_saved_bytes", 0)),
        },
        "support_info": get_support_info(lang),
        "partner_recommendations": PARTNER_RECOMMENDATIONS,
        "queue": q_items,
        "batch": {
            "is_running": state.is_running,
            "is_paused": state.is_paused,
            "progress_current": state.progress_current,
            "progress_total": state.progress_total,
            "progress_pct": (
                int((state.progress_current / state.progress_total) * 100)
                if state.progress_total > 0
                else 0
            ),
            "eta_seconds": (
                max(
                    1,
                    int(
                        round(
                            (state.progress_total - state.progress_current)
                            / (state.progress_current / max(0.1, time.time() - state.batch_start_time))
                        )
                    ),
                )
                if state.is_running
                and state.batch_start_time is not None
                and state.progress_current > 0
                and state.progress_total > state.progress_current
                else None
            ),
            "session_saved_fmt": format_bytes(state.session_saved_bytes),
            "session_saved_pct": round(state.session_saved_pct, 1),
            "last_summary": state.last_summary,
        },
        "logs": state.logs[-150:],
    }


@app.post("/api/settings")
def update_settings(req: SettingsUpdateReq) -> Dict[str, Any]:
    if req.language:
        state.config.set("language", req.language, auto_save=False)
        state.i18n.set_language(req.language)

    if req.profile:
        apply_profile_to_settings(req.profile, state.config.data)

    for k, v in req.updates.items():
        if k == "categories" and isinstance(v, dict):
            state.config.data["categories"].update(v)
        else:
            state.config.data[k] = v

    state.config.save()
    return get_app_state()


@app.post("/api/dialog/browse")
def browse_native_dialog(req: DialogReq) -> Dict[str, Any]:
    paths = _open_native_dialog(
        "files" if req.mode == "files" else "folder",
        allowed_exts=req.allowed_exts,
    )
    if not paths:
        return {"selected": [], "files": [], "added": 0, "skipped_invalid": 0, "state": get_app_state()}

    if req.mode == "output_dir":
        state.config.set("custom_output_dir", paths[0])
        state.config.set("output_mode", "custom_folder")
        return {"selected": paths, "added": 0, "state": get_app_state()}

    added = 0
    if req.enqueue_to_compressor:
        added = scan_inputs_to_queue(paths, state.config.data, state.db)

    norm_allowed = _normalize_exts(req.allowed_exts)
    skipped_invalid = 0
    file_infos = []

    def _maybe_append_file(fp: Path) -> None:
        nonlocal skipped_invalid
        if ".sawit_" in fp.name:
            return
        ext_dot = fp.suffix.lower()
        if norm_allowed and ext_dot not in norm_allowed:
            skipped_invalid += 1
            return
        st = fp.stat()
        file_infos.append(
            {
                "path": str(fp),
                "name": fp.name,
                "ext": ext_dot.lstrip("."),
                "size": st.st_size,
                "size_fmt": format_bytes(st.st_size),
            }
        )

    for rp in paths:
        p = Path(rp)
        if p.is_file():
            _maybe_append_file(p.resolve())
        elif p.is_dir():
            for root, _dirs, fnames in os.walk(p):
                for fn in sorted(fnames):
                    _maybe_append_file((Path(root) / fn).resolve())

    return {
        "selected": paths,
        "files": file_infos,
        "added": added,
        "skipped_invalid": skipped_invalid,
        "state": get_app_state(),
    }


@app.post("/api/queue/add-paths")
def add_paths_to_queue(req: PathsReq) -> Dict[str, Any]:
    added = scan_inputs_to_queue(req.paths, state.config.data, state.db)
    return {"added": added, "state": get_app_state()}


@app.post("/api/upload-stage")
async def upload_dropped_files(
    enqueue_to_compressor: bool = Form(True),
    files: List[UploadFile] = File(...),
) -> Dict[str, Any]:
    """
    When files are dragged & dropped from the OS into the browser/webview canvas,
    if the browser provides File objects without full OS paths, stage them locally
    in SawIt_Staging so 100% of drag & drop works seamlessly in both WebView and Chrome/Edge!
    """
    staged_paths: List[str] = []
    file_infos: List[Dict[str, Any]] = []

    for uf in files:
        safe_name = Path(uf.filename or "dropped_file").name
        dest = state.staging_dir / safe_name
        content = await uf.read()
        dest.write_bytes(content)
        staged_paths.append(str(dest))
        file_infos.append(
            {
                "path": str(dest),
                "name": dest.name,
                "ext": dest.suffix.lower().lstrip("."),
                "size": len(content),
                "size_fmt": format_bytes(len(content)),
            }
        )

    added = 0
    if enqueue_to_compressor and staged_paths:
        added = scan_inputs_to_queue(staged_paths, state.config.data, state.db)

    return {"paths": staged_paths, "files": file_infos, "added": added, "state": get_app_state()}


@app.post("/api/queue/action")
def queue_action(req: QueueActionReq) -> Dict[str, Any]:
    if req.action == "remove_selected" and req.ids:
        state.db.remove_items_by_ids(req.ids)
    elif req.action == "reset_pending" and req.ids:
        state.db.reset_items_to_pending(req.ids)
    elif req.action == "clear_all":
        state.db.clear_queue()
        state.progress_current = 0
        state.progress_total = 0
        state.last_summary = None
    return get_app_state()


@app.post("/api/queue/reorder")
def reorder_queue_items(req: QueueReorderReq) -> Dict[str, Any]:
    state.db.reorder_queue(req.ordered_ids)
    return get_app_state()


@app.post("/api/batch/start")
def start_batch_compression(req: BatchStartReq) -> Dict[str, Any]:
    if state.is_running:
        return get_app_state()

    if state.config.get("output_mode") == "overwrite":
        if not req.overwrite_keyword or not state.i18n.is_valid_overwrite_confirmation(
            req.overwrite_keyword
        ):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid overwrite confirmation keyword. Expected: {state.i18n.get_overwrite_keyword()}",
            )

    if req.only_ids:
        state.db.reset_items_to_pending(req.only_ids)

    pending = state.db.get_pending_items()
    if req.only_ids:
        id_set = set(req.only_ids)
        pending = [it for it in pending if it["id"] in id_set]

    if not pending:
        return get_app_state()

    state.is_running = True
    state.is_paused = False
    state.progress_current = 0
    state.progress_total = len(pending)
    state.batch_start_time = time.time()
    state.last_summary = None

    def _on_progress(cur: int, tot: int) -> None:
        state.progress_current = cur
        state.progress_total = tot

    def _on_finished(summary: BatchSummary) -> None:
        state.is_running = False
        state.is_paused = False
        state.batch_start_time = None
        state.session_saved_bytes = summary.total_saved_bytes
        state.session_saved_pct = summary.saved_percent
        state.last_summary = {
            "total_files": summary.total_files,
            "done_count": summary.done_count,
            "skipped_count": summary.skipped_count,
            "failed_count": summary.failed_count,
            "orig_fmt": format_bytes(summary.total_orig_bytes),
            "new_fmt": format_bytes(summary.total_new_bytes),
            "saved_fmt": format_bytes(summary.total_saved_bytes),
            "saved_percent": round(summary.saved_percent, 1),
            "elapsed_seconds": summary.elapsed_seconds,
        }

    state.worker = BatchWorker(
        db=state.db,
        settings=state.config.data,
        on_progress=_on_progress,
        on_finished=_on_finished,
        only_item_ids=req.only_ids,
    )
    state.worker.start_async()
    return get_app_state()


@app.post("/api/batch/control")
def control_batch(req: BatchControlReq) -> Dict[str, Any]:
    if not state.worker:
        return get_app_state()
    if req.action == "pause":
        state.worker.pause()
        state.is_paused = True
    elif req.action == "resume":
        state.worker.resume()
        state.is_paused = False
    elif req.action == "cancel":
        state.worker.cancel()
        state.is_running = False
        state.is_paused = False
    return get_app_state()


@app.post("/api/batch/dismiss-summary")
def dismiss_summary() -> Dict[str, Any]:
    state.last_summary = None
    return get_app_state()


@app.get("/api/preview")
def preview_file(path: str = Query(...)) -> Dict[str, Any]:
    """
    Zero-overhead on-demand file preview generator.
    Returns base64 data URL image + metadata for Photo, Video (FFmpeg 1-frame pipe), and PDF (page 1).
    """
    fpath = Path(path)
    if not fpath.exists():
        raise HTTPException(status_code=404, detail="File not found")

    ext = fpath.suffix.lower()
    size_fmt = format_bytes(fpath.stat().st_size)
    meta_info = f"{ext.upper().lstrip('.')} • {size_fmt}"
    data_url: Optional[str] = None
    can_play = ext in (".mp4", ".mov", ".mkv", ".avi", ".webm", ".mp3", ".wav", ".flac", ".pdf", ".docx", ".pptx", ".xlsx")

    def _pil_to_base64(im: Image.Image) -> str:
        transposed = ImageOps.exif_transpose(im) or im
        transposed.thumbnail((960, 580), Image.Resampling.LANCZOS)
        if transposed.mode not in ("RGB", "RGBA"):
            transposed = transposed.convert("RGBA")
        buf = io.BytesIO()
        transposed.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{b64}"

    if ext in (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif", ".bmp", ".tiff", ".tif", ".ico", ".gif"):
        try:
            with Image.open(fpath) as im:
                w, h = im.size
                meta_info = f"{w}×{h} px • {im.format or ext.upper()} • {size_fmt}"
                data_url = _pil_to_base64(im)
        except Exception as exc:
            meta_info = f"Image preview error: {exc}"

    elif ext in (".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv", ".flv", ".ts", ".mts", ".m2ts", ".3gp"):
        try:
            probe_cmd = [
                get_ffprobe_bin(), "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=codec_name,width,height:format=duration",
                "-of", "json", str(fpath),
            ]
            res_p = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=4, creationflags=_creation_flags())
            if res_p.returncode == 0:
                info = json.loads(res_p.stdout or "{}")
                st = (info.get("streams") or [{}])[0]
                dur = float((info.get("format") or {}).get("duration", 0.0) or 0.0)
                meta_info = f"{st.get('width', '?')}×{st.get('height', '?')} px • {str(st.get('codec_name', '?')).upper()} • {dur:.1f}s • {size_fmt}"
        except Exception:
            pass

        try:
            frame_cmd = [
                get_ffmpeg_bin(), "-hide_banner", "-loglevel", "error",
                "-ss", "00:00:00.500", "-i", str(fpath),
                "-frames:v", "1", "-vf", "scale='min(960,iw)':-2",
                "-f", "image2pipe", "-vcodec", "png", "-",
            ]
            res_f = subprocess.run(frame_cmd, capture_output=True, timeout=5, creationflags=_creation_flags())
            if res_f.returncode == 0 and res_f.stdout:
                b64 = base64.b64encode(res_f.stdout).decode("ascii")
                data_url = f"data:image/png;base64,{b64}"
        except Exception:
            pass

    elif ext == ".pdf":
        try:
            try:
                import pymupdf as fitz
            except ImportError:
                import fitz
            with fitz.open(fpath) as doc:
                meta_info = f"PDF Document • {doc.page_count} Page(s) • {size_fmt}"
                if doc.page_count > 0:
                    pix = doc[0].get_pixmap(dpi=120, alpha=False)
                    b64 = base64.b64encode(pix.tobytes("png")).decode("ascii")
                    data_url = f"data:image/png;base64,{b64}"
        except Exception:
            pass

    return {
        "name": fpath.name,
        "path": str(fpath),
        "meta": meta_info,
        "data_url": data_url,
        "can_play": can_play,
    }


@app.post("/api/explorer/open")
def open_in_explorer(req: ExplorerReq) -> Dict[str, bool]:
    target = Path(req.path)
    if not target.exists():
        return {"ok": False}
    try:
        if req.play_file:
            if sys.platform == "win32":
                os.startfile(str(target))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(target)])
            else:
                subprocess.Popen(["xdg-open", str(target)])
            return {"ok": True}

        if sys.platform == "win32":
            if req.select_file and target.is_file():
                subprocess.Popen(["explorer", f"/select,{os.path.normpath(str(target))}"])
            else:
                os.startfile(str(target if target.is_dir() else target.parent))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target.parent)])
        return {"ok": True}
    except Exception:
        return {"ok": False}


@app.post("/api/converter/run")
def run_universal_converter(req: ConverterRunReq) -> Dict[str, Any]:
    """Execute Universal Converter & PDF Toolkit Studio tasks synchronously and return detailed results."""
    if not req.file_paths:
        raise HTTPException(status_code=400, detail="No input files provided")

    mode = str(state.config.get("output_mode", "safe_copy")).lower()
    custom_dir = str(state.config.get("custom_output_dir", "")).strip()
    sub = str(state.config.get("output_subfolder", "SawIt_Compressed")).strip() or "SawIt_Compressed"

    def _resolve_out_dir(src: Path) -> Path:
        if mode == "custom_folder" and custom_dir:
            d = Path(custom_dir)
        else:
            d = src.parent / sub
        d.mkdir(parents=True, exist_ok=True)
        return d

    video_cq = int(state.config.get("video_cq", 24))
    photo_q = int(state.config.get("photo_quality", 85)) if req.also_compress else 95
    eco_cpu = bool(state.config.get("eco_cpu_mode", False))
    results: List[Dict[str, Any]] = []

    allowed_set = STUDIO_TARGET_EXTENSIONS.get(req.target_code)

    # Multi-file combined PDF operations
    if req.target_code in ("merge_pdf", "images_to_single_pdf"):
        valid_srcs: List[Path] = []
        invalid_inputs: set[str] = set()
        for p_str in req.file_paths:
            p = Path(p_str)
            if not p.exists():
                invalid_inputs.add(p_str)
                continue
            if allowed_set and p.suffix.lower() not in allowed_set:
                invalid_inputs.add(p_str)
                continue
            valid_srcs.append(p)

        if not valid_srcs:
            for p_str in req.file_paths:
                results.append(
                    {
                        "input": p_str,
                        "ok": False,
                        "output": "—",
                        "message": f"Unsupported file format for {req.target_code}",
                    }
                )
            return {"results": results, "state": get_app_state()}

        first_src = valid_srcs[0]
        out_dir = _resolve_out_dir(first_src)
        m_name = req.merged_filename.strip() or "SawIt_Merged_Output.pdf"
        if not m_name.lower().endswith(".pdf"):
            m_name += ".pdf"
        out_pdf = out_dir / m_name

        if req.target_code == "merge_pdf":
            ok, msg = merge_pdfs(valid_srcs, out_pdf, page_layout=req.merge_page_layout)
            actual_out = msg.rsplit(" (", 1)[0] if ok else "—"
        else:
            layout_map = {"fit_150": "fit", "a4_p_300": "a4_portrait", "a4_l": "a4_landscape"}
            ok, msg = images_to_pdf(
                valid_srcs, out_pdf, page_layout=layout_map.get(req.dpi_layout, "fit"), quality=photo_q
            )
            actual_out = msg if ok else "—"

        for p_str in req.file_paths:
            if p_str in invalid_inputs:
                results.append(
                    {
                        "input": p_str,
                        "ok": False,
                        "output": "—",
                        "message": f"Unsupported file format for {req.target_code}",
                    }
                )
            else:
                results.append(
                    {
                        "input": p_str,
                        "ok": ok,
                        "output": actual_out,
                        "message": msg,
                    }
                )
        return {"results": results, "state": get_app_state()}

    # Per-file conversion
    for p_str in req.file_paths:
        src = Path(p_str)
        if not src.exists():
            results.append({"input": p_str, "ok": False, "output": "—", "message": "File not found"})
            continue
        if allowed_set and src.suffix.lower() not in allowed_set:
            results.append(
                {
                    "input": p_str,
                    "ok": False,
                    "output": "—",
                    "message": f"Unsupported format ({src.suffix.lower() or 'unknown'}) for {req.target_code}",
                }
            )
            continue

        out_dir = _resolve_out_dir(src)
        ok = False
        msg = ""

        if req.studio_mode == "video_audio":
            dst = out_dir / f"{src.stem}.{req.target_code}"
            ok, msg = convert_video_or_audio(
                src,
                dst,
                target_format=req.target_code,
                also_compress=req.also_compress,
                video_cq=video_cq,
                eco_cpu_mode=eco_cpu,
            )
        elif req.studio_mode == "image_icon":
            dst = out_dir / f"{src.stem}.{req.target_code}"
            ok, msg = convert_image_format(src, dst, target_format=req.target_code, quality=photo_q)
        elif req.studio_mode == "pdf_toolkit":
            dpi_val = 300 if "300" in req.dpi_layout else 150
            if req.target_code == "images_to_separate_pdfs":
                layout_map = {"fit_150": "fit", "a4_p_300": "a4_portrait", "a4_l": "a4_landscape"}
                dst = out_dir / f"{src.stem}.pdf"
                ok, msg = images_to_pdf(
                    [src], dst, page_layout=layout_map.get(req.dpi_layout, "fit"), quality=photo_q
                )
            elif req.target_code == "pdf_to_jpg":
                ok, msg = pdf_to_images(
                    src, out_dir, image_format="jpg", dpi=dpi_val, page_range_str=req.page_range, quality=photo_q
                )
            elif req.target_code == "pdf_to_png":
                ok, msg = pdf_to_images(
                    src, out_dir, image_format="png", dpi=dpi_val, page_range_str=req.page_range
                )
            elif req.target_code == "split_extract":
                ok, msg = split_pdf(src, out_dir, page_range_str=req.page_range, single_file_extract=True)
            elif req.target_code == "split_all":
                ok, msg = split_pdf(src, out_dir, page_range_str="all", single_file_extract=False)
        elif req.studio_mode == "office_pdf":
            if req.target_code == "pdf_to_docx":
                dst = out_dir / f"{src.stem}.docx"
                ok, msg = pdf_to_word_docx(src, dst, page_range_str=req.page_range)
            else:
                dst = out_dir / f"{src.stem}.pdf"
                ok, msg = office_to_pdf(src, dst)

        results.append(
            {
                "input": p_str,
                "ok": ok,
                "output": msg if ok else "—",
                "message": "OK" if ok else msg,
            }
        )

    return {"results": results, "state": get_app_state()}


class UpdateApplyReq(BaseModel):
    download_url: str
    asset_name: str = ""


@app.get("/api/update/check")
def api_check_updates() -> Dict[str, Any]:
    return check_for_updates()


@app.get("/api/update/status")
def api_update_status() -> Dict[str, Any]:
    return updater_manager.get_status()


@app.post("/api/update/apply")
def api_apply_update(req: UpdateApplyReq) -> Dict[str, Any]:
    started = updater_manager.start_download_and_apply(req.download_url, req.asset_name)
    return {"started": started, "status": updater_manager.get_status()}


# Mount compiled Next.js static export (`web/out`) if built
NEXT_OUT_DIR = BASE_DIR / "web" / "out"


def mount_nextjs_static() -> None:
    if NEXT_OUT_DIR.exists():
        app.mount("/", StaticFiles(directory=str(NEXT_OUT_DIR), html=True), name="nextjs")
