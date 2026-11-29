"""
SawIt (Saw it) — Batch Processor, File Scanner, Atomic Overwrite & Smart Size Guard
Implements:
1. Recursive folder & file scanner with category and minimum size filters
2. Safe Copy output mode (subfolder `SawIt_Compressed/` or suffix)
3. Atomic Replacement (In-Place Overwrite):
   - Writes to `<namafile>.sawit_tmp.<ext>`
   - Verifies integrity via engine verifier
   - Smart Size Guard: cancels replacement and deletes `.sawit_tmp` if compressed size >= original size
     (unless photo_mode == 'target_range' and result landed in [min_mb, max_mb] or forced format conversion)
   - Replaces original atomically with `os.replace(tmp_path, orig_path)`
"""
import os
import shutil
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from core.config import detect_category, format_bytes
from core.database import DatabaseManager
from core.engines.office_doc import compress_office_doc
from core.engines.pdf_doc import compress_pdf
from core.engines.photo import compress_photo
from core.engines.video_audio import compress_audio_or_gif, compress_video
from core.hardware import detect_hardware
from core.logger import get_logger

logger = get_logger()


@dataclass
class BatchSummary:
    total_files: int = 0
    done_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    total_orig_bytes: int = 0
    total_new_bytes: int = 0
    total_saved_bytes: int = 0
    elapsed_seconds: float = 0.0

    @property
    def saved_percent(self) -> float:
        if self.total_orig_bytes <= 0:
            return 0.0
        return max(0.0, (self.total_saved_bytes / self.total_orig_bytes) * 100.0)


def scan_inputs_to_queue(
    paths: List[str | Path],
    settings: Dict[str, Any],
    db: DatabaseManager,
) -> int:
    """
    Scan single files, multiple files, or folders recursively and enqueue matching files.
    Ignores temporary `.sawit_tmp` files and `SawIt_Compressed` output folders.
    """
    active_cats: Dict[str, bool] = settings.get(
        "categories",
        {"video": True, "photo": True, "pdf": True, "office": True, "audio_gif": True},
    )
    min_size_bytes = int(float(settings.get("min_file_size_kb", 0)) * 1024)
    out_subfolder = str(settings.get("output_subfolder", "SawIt_Compressed"))

    discovered: List[Path] = []
    seen: set[str] = set()

    for raw_p in paths:
        p = Path(raw_p).resolve()
        if not p.exists():
            continue
        if p.is_file():
            discovered.append(p)
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                # Exclude output subfolder from recursive scan
                dirs[:] = [d for d in dirs if d != out_subfolder and not d.startswith(".sawit")]
                for fname in files:
                    discovered.append(Path(root) / fname)

    to_enqueue: List[Dict[str, Any]] = []
    for fpath in discovered:
        norm = str(fpath)
        if norm in seen or ".sawit_tmp" in fpath.name:
            continue
        seen.add(norm)

        cat = detect_category(fpath)
        if not cat or not active_cats.get(cat, True):
            continue

        try:
            fsize = fpath.stat().st_size
        except OSError:
            continue

        if fsize <= 0 or fsize < min_size_bytes:
            continue

        to_enqueue.append(
            {
                "file_path": norm,
                "file_name": fpath.name,
                "category": cat,
                "orig_size": fsize,
            }
        )

    if not to_enqueue:
        return 0
    added = db.enqueue_files(to_enqueue)
    logger.info(f"Queued {added} file(s) for compression.")
    return added


class BatchWorker:
    """
    Executes batch compression queue synchronously (for CLI) or on a background thread (for GUI)
    with Pause, Resume, Cancel, Atomic Overwrite, and Smart Size Guard.
    """

    def __init__(
        self,
        db: DatabaseManager,
        settings: Dict[str, Any],
        on_item_updated: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_progress: Optional[Callable[[int, int], None]] = None,
        on_finished: Optional[Callable[[BatchSummary], None]] = None,
        only_item_ids: Optional[List[int]] = None,
    ) -> None:
        self.db = db
        self.settings = settings
        self.on_item_updated = on_item_updated
        self.on_progress = on_progress
        self.on_finished = on_finished
        self.only_item_ids = set(only_item_ids) if only_item_ids else None

        self._pause_event = threading.Event()
        self._pause_event.set()  # Not paused by default
        self._cancelled = False
        self._thread: Optional[threading.Thread] = None

    def start_async(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._cancelled = False
        self._pause_event.set()
        self._thread = threading.Thread(target=self.run_sync, daemon=True)
        self._thread.start()

    def pause(self) -> None:
        self._pause_event.clear()
        logger.info("Batch processing paused.")

    def resume(self) -> None:
        self._pause_event.set()
        logger.info("Batch processing resumed.")

    def cancel(self) -> None:
        self._cancelled = True
        self._pause_event.set()
        logger.warning("Batch processing cancellation requested.")

    def is_Cancelled(self) -> bool:
        return self._cancelled

    def _determine_target_extension(self, input_path: Path, category: str) -> str:
        ext = input_path.suffix.lower()
        if category == "photo":
            if ext in (".heic", ".heif") and self.settings.get("photo_convert_heic_to_jpg", True):
                return ".jpg"
            if self.settings.get("photo_mode") == "target_range":
                return ".jpg" if ext in (".jpg", ".jpeg", ".heic", ".heif", ".png", ".bmp") else ext
        if category == "video" and self.settings.get("video_force_mp4", False):
            return ".mp4"
        return ext

    def run_sync(self) -> BatchSummary:
        start_time = time.time()
        caps = detect_hardware()
        pending = self.db.get_pending_items()
        if self.only_item_ids is not None:
            pending = [it for it in pending if it["id"] in self.only_item_ids]
        summary = BatchSummary(total_files=len(pending))

        output_mode = str(self.settings.get("output_mode", "safe_copy")).lower()
        skip_compressed = bool(self.settings.get("skip_already_compressed", True))
        subfolder_name = str(self.settings.get("output_subfolder", "SawIt_Compressed")).strip()
        custom_out_str = str(self.settings.get("custom_output_dir", "")).strip()

        for idx, item in enumerate(pending, start=1):
            self._pause_event.wait()
            if self._cancelled:
                break

            item_id = item["id"]
            input_path = Path(item["file_path"])
            category = item["category"]
            orig_size = int(item["orig_size"])

            if not input_path.exists():
                self.db.update_item_status(
                    item_id, "FAILED", orig_size, 0, "Source file not found", "", category
                )
                summary.failed_count += 1
                self._notify_item(item_id)
                self._notify_progress(idx, len(pending))
                continue

            orig_size = input_path.stat().st_size

            # Skip already compressed check
            if skip_compressed and self.db.is_already_compressed(input_path):
                logger.info(f"[SKIPPED - History] {input_path.name} already compressed previously.")
                self.db.update_item_status(
                    item_id,
                    "SKIPPED",
                    orig_size,
                    0,
                    "Already compressed previously",
                    str(input_path),
                    category,
                )
                summary.skipped_count += 1
                summary.total_orig_bytes += orig_size
                summary.total_new_bytes += orig_size
                self._notify_item(item_id)
                self._notify_progress(idx, len(pending))
                continue

            # Mark PROCESSING
            self.db.update_item_status(item_id, "PROCESSING", 0, 0, "Compressing...", "", category)
            self._notify_item(item_id)

            target_ext = self._determine_target_extension(input_path, category)
            format_changed = target_ext != input_path.suffix.lower()

            # Build temporary atomic file path `<namafile>.sawit_tmp.<ext>`
            tmp_path = input_path.with_name(f"{input_path.stem}.sawit_tmp{target_ext}")

            # Build final destination path
            if output_mode == "overwrite":
                final_path = input_path.with_suffix(target_ext)
            elif output_mode == "custom_folder" and custom_out_str:
                out_dir = Path(custom_out_str)
                out_dir.mkdir(parents=True, exist_ok=True)
                final_path = out_dir / f"{input_path.stem}{target_ext}"
            else:
                out_dir = input_path.parent / (subfolder_name or "SawIt_Compressed")
                out_dir.mkdir(parents=True, exist_ok=True)
                final_path = out_dir / f"{input_path.stem}{target_ext}"

            try:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)

                ok, msg = self._dispatch_engine(input_path, tmp_path, category, caps)

                if not ok:
                    tmp_path.unlink(missing_ok=True)
                    if msg.startswith("SKIPPED:"):
                        clean_reason = msg.replace("SKIPPED:", "").strip()
                        logger.info(f"[SKIPPED] {input_path.name}: {clean_reason}")
                        if output_mode != "overwrite" and not final_path.exists():
                            shutil.copy2(input_path, final_path)
                        self.db.update_item_status(
                            item_id, "SKIPPED", orig_size, 0, clean_reason, str(input_path), category
                        )
                        summary.skipped_count += 1
                        summary.total_orig_bytes += orig_size
                        summary.total_new_bytes += orig_size
                    else:
                        logger.error(f"[FAILED] {input_path.name}: {msg}")
                        self.db.update_item_status(
                            item_id, "FAILED", orig_size, 0, msg, "", category
                        )
                        summary.failed_count += 1
                    self._notify_item(item_id)
                    self._notify_progress(idx, len(pending))
                    continue

                new_size = tmp_path.stat().st_size

                # Smart Size Guard: Never inflate file size unless format conversion was explicitly forced
                if new_size >= orig_size and not format_changed:
                    tmp_path.unlink(missing_ok=True)
                    reason = "Already Optimal (Smart Size Guard prevented size increase)"
                    logger.info(
                        f"[SKIPPED - Smart Size Guard] {input_path.name} "
                        f"({format_bytes(new_size)} >= {format_bytes(orig_size)})"
                    )
                    if output_mode != "overwrite" and not final_path.exists():
                        shutil.copy2(input_path, final_path)
                    self.db.mark_file_history(input_path)
                    self.db.update_item_status(
                        item_id, "SKIPPED", orig_size, 0, reason, str(input_path), category
                    )
                    summary.skipped_count += 1
                    summary.total_orig_bytes += orig_size
                    summary.total_new_bytes += orig_size
                    self._notify_item(item_id)
                    self._notify_progress(idx, len(pending))
                    continue

                # Atomic Replacement / Final Move
                os.replace(tmp_path, final_path)
                if output_mode == "overwrite" and final_path != input_path and input_path.exists():
                    # If HEIC was converted to JPG in overwrite mode, remove old HEIC after atomic write
                    input_path.unlink(missing_ok=True)

                saved_bytes = max(0, orig_size - new_size)
                ratio_pct = (saved_bytes / orig_size * 100.0) if orig_size > 0 else 0.0

                self.db.mark_file_history(final_path)
                self.db.update_item_status(
                    item_id,
                    "DONE",
                    new_size,
                    saved_bytes,
                    f"{msg} (-{ratio_pct:.1f}%)",
                    str(final_path),
                    category,
                )

                summary.done_count += 1
                summary.total_orig_bytes += orig_size
                summary.total_new_bytes += new_size
                summary.total_saved_bytes += saved_bytes

                logger.info(
                    f"[DONE] {input_path.name}: {format_bytes(orig_size)} -> "
                    f"{format_bytes(new_size)} (Saved {format_bytes(saved_bytes)} / {ratio_pct:.1f}%)"
                )

            except Exception as exc:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)
                logger.error(f"[ERROR] {input_path.name}: {exc}")
                self.db.update_item_status(
                    item_id, "FAILED", orig_size, 0, str(exc), "", category
                )
                summary.failed_count += 1

            self._notify_item(item_id)
            self._notify_progress(idx, len(pending))

        summary.elapsed_seconds = round(max(0.1, time.time() - start_time), 1)
        logger.info(
            f"Batch completed in {summary.elapsed_seconds}s: "
            f"{summary.done_count} done, {summary.skipped_count} skipped, "
            f"{summary.failed_count} failed. Saved {format_bytes(summary.total_saved_bytes)} "
            f"({summary.saved_percent:.1f}%)."
        )
        if self.on_finished:
            try:
                self.on_finished(summary)
            except Exception:
                pass
        return summary

    def _dispatch_engine(
        self,
        input_path: Path,
        tmp_path: Path,
        category: str,
        caps: Any,
    ) -> tuple[bool, str]:
        if category == "video":
            return compress_video(
                input_path, tmp_path, self.settings, caps=caps, cancel_check=self.is_Cancelled
            )
        if category == "photo":
            return compress_photo(input_path, tmp_path, self.settings)
        if category == "pdf":
            return compress_pdf(input_path, tmp_path, self.settings)
        if category == "office":
            return compress_office_doc(input_path, tmp_path, self.settings)
        if category == "audio_gif":
            return compress_audio_or_gif(input_path, tmp_path, self.settings)
        return False, f"Unsupported category: {category}"

    def _notify_item(self, item_id: int) -> None:
        if not self.on_item_updated:
            return
        try:
            items = self.db.get_all_queue_items()
            for it in items:
                if it["id"] == item_id:
                    self.on_item_updated(it)
                    break
        except Exception:
            pass

    def _notify_progress(self, current: int, total: int) -> None:
        if self.on_progress:
            try:
                self.on_progress(current, total)
            except Exception:
                pass
