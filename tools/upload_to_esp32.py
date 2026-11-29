"""Compatibility entry point for the root ESP32 flasher."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
subprocess.run(
    [sys.executable, str(ROOT / "flash_esp32.py"), *sys.argv[1:]],
    check=True,
)
