"""
SawIt Studio (Saw it) v2.0 — All-in-One Private Media & Document Compressor + Universal Converter
Dual-Mode Entry Point:
1. Desktop App Mode (Next.js ArtCraft UI inside a native PyWebView window):
   python sawit.py
   (Or open in external browser with: python sawit.py --browser)
2. Headless CLI Mode (for AI Agent & Power User automation):
   python sawit.py --headless --profile production --input "D:\\Path\\Folder" --overwrite-confirm
"""
import argparse
import os
import socket
import sys
import threading
import time
import webbrowser

# PyInstaller --windowed mode sets sys.stdout / sys.stderr to None on Windows,
# which crashes libraries like Uvicorn that call .isatty() during logging setup.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

from core.config import (
    APP_NAME,
    APP_TITLE,
    APP_VERSION,
    ConfigManager,
    format_bytes,
    get_support_info,
)
from core.database import DatabaseManager
from core.hardware import detect_hardware
from core.i18n import I18nManager
from core.logger import get_logger
from core.profiles import PROFILES, apply_profile_to_settings
from core.worker import BatchWorker, scan_inputs_to_queue

logger = get_logger()


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sawit",
        description=f"{APP_TITLE} (v{APP_VERSION})",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run in headless CLI mode without opening the desktop UI.",
    )
    parser.add_argument(
        "--browser",
        action="store_true",
        help="Open the Next.js Studio UI in your default web browser instead of a standalone desktop window.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=18765,
        help="Localhost port for the SawIt Studio backend server (default: 18765).",
    )
    parser.add_argument(
        "--input", "-i",
        nargs="+",
        help="One or more input file or folder paths to compress.",
    )
    parser.add_argument(
        "--profile", "-p",
        choices=list(PROFILES.keys()),
        help="Apply a compression profile (default_public, high_quality, balanced, extreme, production).",
    )
    parser.add_argument(
        "--types",
        help="Comma-separated active categories: video,photo,pdf,office,audio_gif",
    )
    parser.add_argument(
        "--video-codec",
        choices=["hevc", "h264"],
        help="Video codec preference (hevc or h264).",
    )
    parser.add_argument(
        "--video-cq",
        type=int,
        help="Video CQ/CRF quality (18-35, e.g. 24).",
    )
    parser.add_argument(
        "--photo-quality",
        type=int,
        help="Photo compression quality percentage (1-100).",
    )
    parser.add_argument(
        "--photo-min-mb",
        type=float,
        help="Activate target size range mode for photos with minimum MB (e.g. 1.0).",
    )
    parser.add_argument(
        "--photo-max-mb",
        type=float,
        help="Activate target size range mode for photos with maximum MB (e.g. 2.0).",
    )
    parser.add_argument(
        "--pdf-preset",
        choices=["high", "balanced", "extreme"],
        help="PDF compression preset (high=150DPI, balanced=120DPI, extreme=72DPI).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Enable In-Place Atomic Overwrite mode (replaces original files).",
    )
    parser.add_argument(
        "--overwrite-confirm",
        action="store_true",
        help="Explicitly confirm In-Place Overwrite in headless CLI mode.",
    )
    parser.add_argument(
        "--no-skip-history",
        action="store_true",
        help="Re-process files even if they were already compressed in a previous session.",
    )
    parser.add_argument(
        "--eco-cpu",
        action="store_true",
        help="Enable Eco CPU Mode (limits CPU threads to 50%% for older PCs & cooler thermal operation).",
    )
    parser.add_argument(
        "--lang",
        choices=["id", "ms", "en", "es", "ru", "zh"],
        help="Override interface/CLI language.",
    )
    return parser


def run_headless_cli(args: argparse.Namespace) -> int:
    config = ConfigManager()
    i18n = I18nManager(initial_lang=args.lang or config.get("language", "auto"))
    db = DatabaseManager()
    caps = detect_hardware()

    settings = dict(config.data)
    settings["categories"] = dict(config.data.get("categories", {}))

    if args.profile:
        apply_profile_to_settings(args.profile, settings)

    if args.types:
        requested = {t.strip().lower() for t in args.types.split(",") if t.strip()}
        for cat_key in ("video", "photo", "pdf", "office", "audio_gif"):
            settings["categories"][cat_key] = (cat_key in requested)

    if args.video_codec:
        settings["video_codec"] = args.video_codec
    if args.video_cq is not None:
        settings["video_cq"] = max(18, min(35, args.video_cq))
    if args.photo_quality is not None:
        settings["photo_mode"] = "quality"
        settings["photo_quality"] = max(1, min(100, args.photo_quality))
    if args.photo_min_mb is not None or args.photo_max_mb is not None:
        settings["photo_mode"] = "target_range"
        if args.photo_min_mb is not None:
            settings["photo_min_mb"] = args.photo_min_mb
        if args.photo_max_mb is not None:
            settings["photo_max_mb"] = args.photo_max_mb
    if args.pdf_preset:
        settings["pdf_preset"] = args.pdf_preset
    if args.overwrite:
        settings["output_mode"] = "overwrite"
    if args.no_skip_history:
        settings["skip_already_compressed"] = False
    if args.eco_cpu:
        settings["eco_cpu_mode"] = True

    print("=" * 72)
    print(f"🌴 {APP_TITLE} v{APP_VERSION} [HEADLESS CLI]")
    print(f"   {i18n.t('app_tagline')}")
    print(f"   {i18n.t('hw_badge', hw=caps.badge_text)}")
    print("=" * 72)

    if not args.input:
        logger.error("No input path specified. Use --input <path> in --headless mode.")
        return 1

    if settings.get("output_mode") == "overwrite" and not args.overwrite_confirm:
        kw = i18n.get_overwrite_keyword()
        logger.error(
            f"SAFETY BLOCK: In-Place Overwrite mode is active, but --overwrite-confirm was not passed! "
            f"(Keyword: {kw}). Aborting to protect original files."
        )
        return 2

    db.clear_queue()
    added = scan_inputs_to_queue(args.input, settings, db)
    if added == 0:
        logger.warning("No matching files found to compress.")
        return 0

    worker = BatchWorker(db=db, settings=settings)
    summary = worker.run_sync()

    stats = db.get_lifetime_stats()
    support = get_support_info(i18n.current_lang)

    print("-" * 72)
    print(
        i18n.t(
            "summary_headline",
            saved=format_bytes(summary.total_saved_bytes),
            percent=f"{summary.saved_percent:.1f}",
            seconds=f"{summary.elapsed_seconds:.1f}",
        )
    )
    print(
        i18n.t(
            "summary_details",
            total=summary.total_files,
            done=summary.done_count,
            skipped=summary.skipped_count,
            failed=summary.failed_count,
            orig_size=format_bytes(summary.total_orig_bytes),
            new_size=format_bytes(summary.total_new_bytes),
        )
    )
    print(
        i18n.t(
            "footer_lifetime",
            saved=format_bytes(stats.get("lifetime_bytes_saved", 0)),
            count=f"{stats.get('total_files_compressed', 0):,}",
        )
    )
    print(f"☕ {i18n.t('btn_support')}: {support['primary_url']}")
    print("=" * 72)

    return 0 if summary.failed_count == 0 else 3


def _find_available_port(preferred: int = 18765) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_nextjs_desktop(
    initial_inputs: list[str] | None = None,
    lang_override: str | None = None,
    open_in_browser: bool = False,
    preferred_port: int = 18765,
) -> int:
    import uvicorn
    from core.api_server import app, mount_nextjs_static, state

    if lang_override:
        state.config.set("language", lang_override)
        state.i18n.set_language(lang_override)

    if initial_inputs:
        scan_inputs_to_queue(initial_inputs, state.config.data, state.db)

    mount_nextjs_static()
    port = _find_available_port(preferred_port)
    url = f"http://127.0.0.1:{port}"

    server_cfg = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        log_config=None,
    )
    server = uvicorn.Server(server_cfg)
    srv_thread = threading.Thread(target=server.run, daemon=True)
    srv_thread.start()

    # Wait briefly for local server socket readiness
    for _ in range(30):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(0.05)

    logger.info(f"SawIt Next.js Studio UI running locally at {url}")

    if not open_in_browser:
        try:
            import webview
            win = webview.create_window(
                title=f"{APP_NAME} Studio v{APP_VERSION}",
                url=url,
                width=1280,
                height=820,
                min_size=(960, 640),
                background_color="#0b0c10",
            )
            state.webview_window = win
            webview.start(debug=False)
            return 0
        except Exception as exc:
            logger.warning(f"PyWebView window fallback to system browser ({exc})")

    webbrowser.open(url)
    print(f"🌴 {APP_NAME} Studio is open in your browser at: {url}")
    print("Press Ctrl+C to stop.")
    try:
        while srv_thread.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    return 0


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.headless:
        return run_headless_cli(args)
    return run_nextjs_desktop(
        initial_inputs=args.input,
        lang_override=args.lang,
        open_in_browser=args.browser,
        preferred_port=args.port,
    )


if __name__ == "__main__":
    sys.exit(main())
