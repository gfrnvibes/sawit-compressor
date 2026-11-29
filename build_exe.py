"""
SawIt (Saw it) — PyInstaller Standalone Executable Builder (SawIt.exe)
Usage:
    python build_exe.py
"""
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def build_executable() -> int:
    entry_script = BASE_DIR / "sawit.py"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name", "SawIt",
        "--onedir",
        "--windowed",
        "--add-data", f"{BASE_DIR / 'core'};core",
        "--add-data", f"{BASE_DIR / 'ui'};ui",
        "--add-data", f"{BASE_DIR / 'assets'};assets",
        "--collect-all", "pillow_heif",
        "--collect-all", "qtawesome",
        "--exclude-module", "PySide6.QtWebEngineCore",
        "--exclude-module", "PySide6.QtWebEngineWidgets",
        "--exclude-module", "PySide6.Qt3DCore",
        "--exclude-module", "onnxruntime",
        str(entry_script),
    ]
    print("Building SawIt.exe with PyInstaller...")
    print("Command:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(BASE_DIR))
    if res.returncode == 0:
        print("\n✅ Build complete! Standalone executable is located at: dist/SawIt/SawIt.exe")
    else:
        print(f"\n❌ PyInstaller failed with exit code {res.returncode}")
    return res.returncode


if __name__ == "__main__":
    sys.exit(build_executable())
