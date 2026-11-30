"""
SawIt Studio (Saw it) v2.0 — Cross-Platform PyInstaller Standalone Builder
1. Builds the latest Next.js static frontend (`web/out/`) via `npm run build`.
2. Automatically locates `ffmpeg` & `ffprobe` (from `bin/` or system PATH) and bundles them into `bin/`.
3. Packages `sawit.py`, `core/`, `web/out/`, and `bin/` into `dist/SawIt/SawIt.exe` (or `SawIt.app`).
4. Optionally packages a portable ZIP (`dist/SawIt-Portable-v{version}-{platform}.zip`).

Usage:
    python build_exe.py
    python build_exe.py --skip-web
    python build_exe.py --no-zip
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from core.config import APP_VERSION

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
NEXT_OUT_DIR = WEB_DIR / "out"
BIN_DIR = BASE_DIR / "bin"


def build_nextjs_frontend() -> None:
    print("[1/4] Building Next.js static frontend (web/out)...")
    npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
    subprocess.run([npm_cmd, "run", "build"], cwd=str(WEB_DIR), check=True)


def resolve_ffmpeg_binaries() -> list[Path]:
    """Locate ffmpeg & ffprobe binaries from local bin/ or system PATH."""
    exe_ext = ".exe" if sys.platform == "win32" else ""
    found: list[Path] = []
    for name in (f"ffmpeg{exe_ext}", f"ffprobe{exe_ext}"):
        local_cand = BIN_DIR / name
        if local_cand.exists():
            found.append(local_cand)
            continue
        sys_cand = shutil.which(name.replace(exe_ext, ""))
        if sys_cand and Path(sys_cand).exists():
            found.append(Path(sys_cand))
        else:
            print(f"WARNING: Could not find {name} in bin/ or system PATH. Video features will require PATH FFmpeg.")
    return found


def build_executable(skip_web: bool = False, make_zip: bool = True) -> int:
    if not skip_web or not (NEXT_OUT_DIR / "index.html").exists():
        build_nextjs_frontend()

    ff_bins = resolve_ffmpeg_binaries()
    entry_script = BASE_DIR / "sawit.py"
    icon_file = WEB_DIR / "public" / "logo.ico"
    sep = os.pathsep  # ';' on Windows, ':' on macOS & Linux

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name", "SawIt",
        "--onedir",
        "--windowed",
        *(["--icon", str(icon_file)] if icon_file.exists() else []),
        "--add-data", f"{BASE_DIR / 'core'}{sep}core",
        "--add-data", f"{NEXT_OUT_DIR}{sep}web/out",
        "--collect-all", "pillow_heif",
        "--collect-all", "webview",
        "--exclude-module", "onnxruntime",
        "--exclude-module", "pytest",
        "--exclude-module", "matplotlib",
        "--exclude-module", "scipy",
        "--exclude-module", "pandas",
        "--exclude-module", "IPython",
        "--exclude-module", "PyQt5",
        "--exclude-module", "PyQt6",
        "--exclude-module", "PySide2",
        "--exclude-module", "PySide6",
        "--exclude-module", "pydoc",
        "--exclude-module", "doctest",
    ]

    for bin_path in ff_bins:
        cmd.extend(["--add-binary", f"{bin_path}{sep}bin"])

    cmd.append(str(entry_script))

    print(f"[2/4] Packaging SawIt v{APP_VERSION} for {sys.platform} with PyInstaller...")
    res = subprocess.run(cmd, cwd=str(BASE_DIR))
    if res.returncode != 0:
        print(f"\n❌ PyInstaller failed with exit code {res.returncode}")
        return res.returncode

    dist_dir = BASE_DIR / "dist" / "SawIt"
    # Prune redundant OpenCV FFmpeg video I/O DLL (~39 MB); pdf2docx only uses image/contour ops
    internal_cv2 = dist_dir / "_internal" / "cv2"
    if internal_cv2.exists():
        for dll in internal_cv2.glob("opencv_videoio_ffmpeg*.dll"):
            dll.unlink(missing_ok=True)
            print(f"[2.5/4] Pruned redundant DLL: {dll.name}")

    print(f"[3/4] Standalone build ready at: {dist_dir}")

    if make_zip and dist_dir.exists():
        plat_tag = "win64" if sys.platform == "win32" else sys.platform
        zip_base = BASE_DIR / "dist" / f"SawIt-Portable-v{APP_VERSION}-{plat_tag}"
        zip_file = shutil.make_archive(str(zip_base), "zip", root_dir=str(BASE_DIR / "dist"), base_dir="SawIt")
        print(f"[4/4] Portable archive created: {zip_file}")

    print("\n✅ Build complete! Ready for Inno Setup installer compilation (installer.iss).")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build SawIt standalone package")
    parser.add_argument("--skip-web", action="store_true", help="Skip npm run build if web/out is already up to date")
    parser.add_argument("--no-zip", action="store_true", help="Skip creating portable .zip archive")
    args = parser.parse_args()
    sys.exit(build_executable(skip_web=args.skip_web, make_zip=not args.no_zip))
