"""Entry point compatible with the historical tools/ path."""

from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parents[1] / "flash_esp32.py"), run_name="__main__")
