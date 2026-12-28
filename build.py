#!/usr/bin/env python3
"""Standalone PyInstaller builder for setup_manager."""
import subprocess, sys
from pathlib import Path

def main() -> int:
    root = Path(__file__).resolve().parent
    cmd = [sys.executable, "-m", "PyInstaller", "--onefile", "--clean", "--name", "setup_manager", str(root / "src/setup_manager/__main__.py")]
    return subprocess.call(cmd, cwd=str(root))

if __name__ == "__main__":
    raise SystemExit(main())
