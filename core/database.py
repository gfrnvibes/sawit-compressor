"""
SawIt (Saw it) — SQLite Queue Manager & Lifetime Space Saved Tracker
Database: sawit_queue.db
Stores:
- compression_queue: PENDING, PROCESSING, DONE, SKIPPED, FAILED
- lifetime_stats: total_files_compressed, lifetime_bytes_saved, category breakdown
- processed_history: tracks file path + mtime + size to skip already compressed files
"""
import os
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.config import DB_FILE


class DatabaseManager:
    """Thread-safe SQLite manager for queue state, resume capability, and lifetime stats."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        env_db = os.environ.get("SAWIT_DB_PATH")
        if db_path is not None:
            self.db_path = db_path
        elif env_db:
            self.db_path = Path(env_db)
        else:
            self.db_path = DB_FILE
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._lock:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS queue (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_path TEXT NOT NULL UNIQUE,
                        file_name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        orig_size INTEGER NOT NULL,
                        new_size INTEGER DEFAULT 0,
                        saved_bytes INTEGER DEFAULT 0,
                        status TEXT NOT NULL DEFAULT 'PENDING',
                        message TEXT DEFAULT '',
                        output_path TEXT DEFAULT '',
                        sort_order INTEGER NOT NULL DEFAULT 0,
                        created_at REAL NOT NULL,
                        updated_at REAL NOT NULL
                    )
                    """
                )
                # Safe migration for existing databases lacking sort_order
                cols = {
                    r["name"]
                    for r in conn.execute("PRAGMA table_info(queue)").fetchall()
                }
                if "sort_order" not in cols:
                    conn.execute(
                        "ALTER TABLE queue ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0"
                    )
                    conn.execute("UPDATE queue SET sort_order = id WHERE sort_order = 0")
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS lifetime_stats (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        total_files_compressed INTEGER NOT NULL DEFAULT 0,
                        lifetime_bytes_saved INTEGER NOT NULL DEFAULT 0,
                        video_saved_bytes INTEGER NOT NULL DEFAULT 0,
                        photo_saved_bytes INTEGER NOT NULL DEFAULT 0,
                        pdf_saved_bytes INTEGER NOT NULL DEFAULT 0,
                        office_saved_bytes INTEGER NOT NULL DEFAULT 0,
                        audio_gif_saved_bytes INTEGER NOT NULL DEFAULT 0
                    )
                    """
                )
                conn.execute(
                    """
                    INSERT OR IGNORE INTO lifetime_stats (
                        id, total_files_compressed, lifetime_bytes_saved
                    ) VALUES (1, 0, 0)
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS processed_history (
                        file_path TEXT PRIMARY KEY,
                        final_size INTEGER NOT NULL,
                        mtime REAL NOT NULL,
                        compressed_at REAL NOT NULL
                    )
                    """
                )
                # Reset any crashed PROCESSING items back to PENDING for safe resume
                conn.execute(
                    "UPDATE queue SET status = 'PENDING' WHERE status = 'PROCESSING'"
                )
                conn.commit()

    def is_already_compressed(self, file_path: Path) -> bool:
        """Check if file at exact size and mtime was already compressed by SawIt."""
        try:
            stat = file_path.stat()
        except OSError:
            return False

        norm_path = str(file_path.resolve())
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT final_size, mtime FROM processed_history WHERE file_path = ?",
                (norm_path,),
            ).fetchone()
            if row:
                if row["final_size"] == stat.st_size and abs(row["mtime"] - stat.st_mtime) < 2.0:
                    return True
        return False

    def mark_file_history(self, file_path: Path) -> None:
        """Record compressed file's final size & mtime so future runs can skip it."""
        try:
            stat = file_path.stat()
            norm_path = str(file_path.resolve())
            with self._lock, self._connect() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO processed_history (file_path, final_size, mtime, compressed_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (norm_path, stat.st_size, stat.st_mtime, time.time()),
                )
                conn.commit()
        except Exception:
            pass

    def enqueue_files(self, items: List[Dict[str, Any]]) -> int:
        """
        Insert or reset files in the queue.
        Each item dict has: file_path, file_name, category, orig_size.
        Returns number of newly queued items.
        """
        now = time.time()
        added = 0
        with self._lock, self._connect() as conn:
            max_row = conn.execute(
                "SELECT COALESCE(MAX(sort_order), 0) AS m FROM queue"
            ).fetchone()
            next_order = int(max_row["m"]) + 1 if max_row else 1
            for item in items:
                conn.execute(
                    """
                    INSERT INTO queue (
                        file_path, file_name, category, orig_size, new_size,
                        saved_bytes, status, message, output_path, sort_order, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, 0, 0, 'PENDING', '', '', ?, ?, ?)
                    ON CONFLICT(file_path) DO UPDATE SET
                        orig_size = excluded.orig_size,
                        new_size = 0,
                        saved_bytes = 0,
                        status = 'PENDING',
                        message = '',
                        output_path = '',
                        updated_at = excluded.updated_at
                    """,
                    (
                        item["file_path"],
                        item["file_name"],
                        item["category"],
                        item["orig_size"],
                        next_order,
                        now,
                        now,
                    ),
                )
                next_order += 1
                added += 1
            conn.commit()
        return added

    def get_all_queue_items(self) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM queue ORDER BY sort_order ASC, id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_pending_items(self) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM queue WHERE status = 'PENDING' ORDER BY sort_order ASC, id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def reorder_queue(self, ordered_ids: List[int]) -> None:
        """Persist custom drag-and-drop queue ordering."""
        if not ordered_ids:
            return
        with self._lock, self._connect() as conn:
            for idx, item_id in enumerate(ordered_ids, start=1):
                conn.execute(
                    "UPDATE queue SET sort_order = ? WHERE id = ?",
                    (idx, int(item_id)),
                )
            conn.commit()

    def clear_queue(self) -> None:
        with self._lock, self._connect() as conn:
            conn.execute("DELETE FROM queue")
            conn.commit()

    def remove_items_by_ids(self, item_ids: List[int]) -> None:
        """Delete specific items from the queue by their primary key IDs."""
        if not item_ids:
            return
        placeholders = ",".join("?" for _ in item_ids)
        with self._lock, self._connect() as conn:
            conn.execute(f"DELETE FROM queue WHERE id IN ({placeholders})", tuple(item_ids))
            conn.commit()

    def reset_items_to_pending(self, item_ids: List[int]) -> None:
        """Reset selected items back to PENDING so they can be re-compressed."""
        if not item_ids:
            return
        now = time.time()
        placeholders = ",".join("?" for _ in item_ids)
        with self._lock, self._connect() as conn:
            conn.execute(
                f"""
                UPDATE queue
                SET status = 'PENDING', new_size = 0, saved_bytes = 0, message = '', updated_at = ?
                WHERE id IN ({placeholders})
                """,
                (now, *item_ids),
            )
            conn.commit()

    def update_item_status(
        self,
        item_id: int,
        status: str,
        new_size: int = 0,
        saved_bytes: int = 0,
        message: str = "",
        output_path: str = "",
        category: str = "",
    ) -> None:
        now = time.time()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                UPDATE queue
                SET status = ?, new_size = ?, saved_bytes = ?, message = ?, output_path = ?, updated_at = ?
                WHERE id = ?
                """,
                (status, new_size, saved_bytes, message, output_path, now, item_id),
            )
            if status == "DONE" and saved_bytes > 0:
                cat_col_map = {
                    "video": "video_saved_bytes",
                    "photo": "photo_saved_bytes",
                    "pdf": "pdf_saved_bytes",
                    "office": "office_saved_bytes",
                    "audio_gif": "audio_gif_saved_bytes",
                }
                cat_col = cat_col_map.get(category, "photo_saved_bytes")
                conn.execute(
                    f"""
                    UPDATE lifetime_stats
                    SET total_files_compressed = total_files_compressed + 1,
                        lifetime_bytes_saved = lifetime_bytes_saved + ?,
                        {cat_col} = {cat_col} + ?
                    WHERE id = 1
                    """,
                    (saved_bytes, saved_bytes),
                )
            conn.commit()

    def get_lifetime_stats(self) -> Dict[str, int]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM lifetime_stats WHERE id = 1").fetchone()
            if row:
                return dict(row)
            return {
                "total_files_compressed": 0,
                "lifetime_bytes_saved": 0,
                "video_saved_bytes": 0,
                "photo_saved_bytes": 0,
                "pdf_saved_bytes": 0,
                "office_saved_bytes": 0,
                "audio_gif_saved_bytes": 0,
            }
