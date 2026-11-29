"""
SawIt (Saw it) — Cross-Platform PyInstaller Standalone Builder
Builds standalone desktop executables on Windows (SawIt.exe), macOS (SawIt.app), and Linux (SawIt).
Usage:
    python build_exe.py
"""
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def build_executable() -> int:
    entry_script = BASE_DIR / "sawit.py"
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
        "--add-data", f"{BASE_DIR / 'core'}{sep}core",
        "--add-data", f"{BASE_DIR / 'ui'}{sep}ui",
        "--add-data", f"{BASE_DIR / 'assets'}{sep}assets",
        "--collect-all", "pillow_heif",
        "--collect-all", "qtawesome",
        "--exclude-module", "PySide6.QtWebEngineCore",
        "--exclude-module", "PySide6.QtWebEngineWidgets",
        "--exclude-module", "PySide6.Qt3DCore",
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
