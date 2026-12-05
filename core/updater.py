"""
SawIt Studio — GitHub Releases Update Checker & Auto-Updater
1. Checks GitHub Releases API (supporting both stable and -beta pre-release tags).
2. Compares semantic versions accurately (e.g. 1.0.0-beta.1 < 1.0.0-beta.2 < 1.0.0).
3. Downloads SawIt-Setup-*.exe (or Portable ZIP) with progress tracking and launches
   the Inno Setup updater with /SILENT /CLOSEAPPLICATIONS /RESTARTAPPLICATIONS.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from core.config import APP_VERSION, format_bytes
from core.logger import get_logger

logger = get_logger()

GITHUB_REPO = "gfrnvibes/sawit-compressor"
GITHUB_RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases?per_page=10"
_ALLOWED_DOWNLOAD_PREFIXES = (
    "https://github.com/",
    "https://objects.githubusercontent.com/",
    "https://release-assets.githubusercontent.com/",
)


def parse_semver(version_str: str) -> Tuple[int, int, int, int, int]:
    """
    Parse version string like 'v1.0.0-beta.2' or '1.0.0' into a comparable tuple:
    (major, minor, patch, is_stable, pre_number)
    where is_stable=1 for final releases and 0 for pre-releases.
    """
    cleaned = (version_str or "").strip().lstrip("vV")
    m = re.match(
        r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:[-.]?(alpha|beta|rc)[-.]?(\d+)?)?",
        cleaned,
        re.IGNORECASE,
    )
    if not m:
        return (0, 0, 0, 0, 0)

    major = int(m.group(1) or 0)
    minor = int(m.group(2) or 0)
    patch = int(m.group(3) or 0)
    pre_tag = (m.group(4) or "").lower()
    pre_num = int(m.group(5) or 0)

    if not pre_tag:
        return (major, minor, patch, 1, 0)
    tag_rank = {"alpha": 1, "beta": 2, "rc": 3}.get(pre_tag, 0)
    return (major, minor, patch, 0, tag_rank * 1000 + pre_num)


def check_for_updates(timeout: int = 10) -> Dict[str, Any]:
    """Query GitHub Releases and compare against APP_VERSION."""
    req = urllib.request.Request(
        GITHUB_RELEASES_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"SawIt-Updater/{APP_VERSION}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            releases = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {
            "ok": False,
            "current_version": APP_VERSION,
            "update_available": False,
            "error": f"GitHub API HTTP {exc.code}",
        }
    except Exception as exc:
        return {
            "ok": False,
            "current_version": APP_VERSION,
            "update_available": False,
            "error": str(exc),
        }

    if not isinstance(releases, list) or not releases:
        return {
            "ok": True,
            "current_version": APP_VERSION,
            "latest_version": APP_VERSION,
            "update_available": False,
            "html_url": f"https://github.com/{GITHUB_REPO}/releases",
        }

    valid_releases = [r for r in releases if not r.get("draft")]
    if not valid_releases:
        return {
            "ok": True,
            "current_version": APP_VERSION,
            "latest_version": APP_VERSION,
            "update_available": False,
            "html_url": f"https://github.com/{GITHUB_REPO}/releases",
        }

    best = max(valid_releases, key=lambda r: parse_semver(r.get("tag_name", "")))
    latest_tag = (best.get("tag_name") or "").strip()
    latest_ver = latest_tag.lstrip("vV") or APP_VERSION
    update_available = parse_semver(latest_ver) > parse_semver(APP_VERSION)

    assets = best.get("assets") or []
    chosen_asset: Optional[Dict[str, Any]] = None
    for a in assets:
        name = (a.get("name") or "").lower()
        if name.startswith("sawit-setup-") and name.endswith(".exe"):
            chosen_asset = a
            break
    if not chosen_asset:
        for a in assets:
            name = (a.get("name") or "").lower()
            if name.startswith("sawit-portable-") and name.endswith(".zip"):
                chosen_asset = a
                break

    asset_size = int(chosen_asset.get("size", 0)) if chosen_asset else 0
    return {
        "ok": True,
        "current_version": APP_VERSION,
        "latest_version": latest_ver,
        "latest_tag": latest_tag,
        "update_available": update_available,
        "prerelease": bool(best.get("prerelease", False)),
        "release_name": best.get("name") or latest_tag,
        "release_notes": (best.get("body") or "").strip(),
        "html_url": best.get("html_url") or f"https://github.com/{GITHUB_REPO}/releases",
        "download_url": chosen_asset.get("browser_download_url") if chosen_asset else None,
        "asset_name": chosen_asset.get("name") if chosen_asset else None,
        "asset_size": asset_size,
        "asset_size_fmt": format_bytes(asset_size) if asset_size > 0 else "",
    }


class AutoUpdaterState:
    """Thread-safe download & apply manager for SawIt updates."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.status: Dict[str, Any] = {
            "state": "idle",  # "idle" | "downloading" | "installing" | "error"
            "progress_pct": 0,
            "downloaded_fmt": "0 B",
            "total_fmt": "0 B",
            "message": "",
        }

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self.status)

    def _set_status(self, **kwargs: Any) -> None:
        with self._lock:
            self.status.update(kwargs)

    def start_download_and_apply(self, download_url: str, asset_name: str = "") -> bool:
        if not download_url or not download_url.startswith(_ALLOWED_DOWNLOAD_PREFIXES):
            self._set_status(state="error", message="Invalid update download URL.")
            return False

        with self._lock:
            if self.status.get("state") in ("downloading", "installing"):
                return False
            self.status = {
                "state": "downloading",
                "progress_pct": 0,
                "downloaded_fmt": "0 B",
                "total_fmt": "0 B",
                "message": "Downloading update...",
            }

        t = threading.Thread(
            target=self._worker,
            args=(download_url, asset_name),
            daemon=True,
        )
        t.start()
        return True

    def _worker(self, download_url: str, asset_name: str) -> None:
        safe_name = Path(asset_name or download_url.split("/")[-1] or "SawIt-Update.exe").name
        update_dir = Path(tempfile.gettempdir()) / "SawIt_Update"
        update_dir.mkdir(parents=True, exist_ok=True)
        dest_file = update_dir / safe_name

        try:
            req = urllib.request.Request(
                download_url,
                headers={"User-Agent": f"SawIt-Updater/{APP_VERSION}"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                downloaded = 0
                with open(dest_file, "wb") as f:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        pct = int((downloaded / total) * 100) if total > 0 else 0
                        self._set_status(
                            state="downloading",
                            progress_pct=min(99, pct),
                            downloaded_fmt=format_bytes(downloaded),
                            total_fmt=format_bytes(total) if total > 0 else "?",
                            message=f"Downloading {safe_name}...",
                        )

            self._set_status(
                state="installing",
                progress_pct=100,
                downloaded_fmt=format_bytes(dest_file.stat().st_size),
                total_fmt=format_bytes(dest_file.stat().st_size),
                message=f"Launching installer {safe_name}...",
            )

            self._launch_installer(dest_file)
        except Exception as exc:
            logger.error(f"Auto-update failed: {exc}")
            self._set_status(state="error", message=str(exc))

    def _launch_installer(self, dest_file: Path) -> None:
        creation_flags = 0
        if sys.platform == "win32":
            creation_flags = (
                getattr(subprocess, "DETACHED_PROCESS", 0)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            )

        if dest_file.suffix.lower() == ".exe":
            subprocess.Popen(
                [
                    str(dest_file),
                    "/SP-",
                    "/SILENT",
                    "/CLOSEAPPLICATIONS",
                    "/RESTARTAPPLICATIONS",
                ],
                creationflags=creation_flags,
                close_fds=True,
            )
            if getattr(sys, "frozen", False):
                time.sleep(0.6)
                os._exit(0)
        elif dest_file.suffix.lower() == ".zip" and getattr(sys, "frozen", False):
            app_dir = Path(sys.executable).resolve().parent
            ps_script = dest_file.with_suffix(".ps1")
            ps_script.write_text(
                f"Start-Sleep -Seconds 2\n"
                f"Expand-Archive -Path '{dest_file}' -DestinationPath '{app_dir.parent}' -Force\n"
                f"Start-Process '{sys.executable}'\n",
                encoding="utf-8",
            )
            subprocess.Popen(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)],
                creationflags=creation_flags,
                close_fds=True,
            )
            time.sleep(0.5)
            os._exit(0)
        else:
            # Dev mode or non-exe fallback: reveal downloaded update in Explorer
            if sys.platform == "win32":
                subprocess.Popen(["explorer", "/select,", str(dest_file)])


updater_manager = AutoUpdaterState()
