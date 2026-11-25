"""Builds a single-file Windows app: dist/Control Your PC.exe"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

sys.exit(subprocess.call([
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--noconsole",
    "--name", "Control Your PC",
    "--add-data", f"{ROOT / 'ui'};ui",
    "--distpath", str(ROOT / "dist"),
    "--workpath", str(ROOT / "build"),
    "--specpath", str(ROOT / "build"),
    str(ROOT / "control_your_pc.py"),
], cwd=ROOT))
