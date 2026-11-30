"""
SawIt Studio (Saw it) v2.0 — Cross-Platform PyInstaller Standalone Builder
1. Compiles the Next.js static frontend (`web/out/`) if not already built.
2. Packages `sawit.py`, `core/`, and `web/out/` into a standalone desktop executable (`SawIt.exe` / `SawIt.app`).
Usage:
    python build_exe.py
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
NEXT_OUT_DIR = WEB_DIR / "out"


def ensure_nextjs_build() -> None:
    if not (NEXT_OUT_DIR / "index.html").exists():
        print("Building Next.js static frontend (web/out)...")
        npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
        subprocess.run([npm_cmd, "run", "build"], cwd=str(WEB_DIR), check=True)


def build_executable() -> int:
    ensure_nextjs_build()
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
        str(entry_script),
    ]
    print(f"Building SawIt standalone package for {sys.platform} with PyInstaller...")
    print("Command:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(BASE_DIR))
    if res.returncode == 0:
        print("\n✅ Build complete! Standalone package is located inside: dist/SawIt/")
    else:
        print(f"\n❌ PyInstaller failed with exit code {res.returncode}")
    return res.returncode


if __name__ == "__main__":
    sys.exit(build_executable())
